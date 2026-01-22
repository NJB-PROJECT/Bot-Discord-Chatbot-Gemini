import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
from dotenv import load_dotenv
from PIL import Image
import urllib.parse

# Local imports
from memory import MemoryManager
from ai_handler import AIHandler

# Load environment variables
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("Error: DISCORD_TOKEN or GOOGLE_API_KEY not found in environment variables.")
    # We don't exit here so Docker doesn't crash immediately loop,
    # but the bot won't work well without them.


# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Initialize AI only if key is present
        if GOOGLE_API_KEY:
            self.ai = AIHandler(api_key=GOOGLE_API_KEY)
        else:
            self.ai = None
            print("WARNING: AIHandler not initialized due to missing API Key.")

    async def setup_hook(self):
        await self.memory.init_db()
        await self.tree.sync()
        print("Commands synced and DB initialized.")

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    # Premium status
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat (Gemini 2.5)"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

# --- COMMANDS ---

@bot.tree.command(name="chat", description="Ngobrol dengan AI (Bisa kirim gambar juga)")
@app_commands.describe(message="Pesan kamu untuk AI", image="Lampirkan gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
         await interaction.followup.send("⚠️ Konfigurasi API Key Google belum diatur.")
         return

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Hanya file gambar yang didukung.")
            return

        # Download image
        async with aiohttp.ClientSession() as session:
            async with session.get(image.url) as resp:
                if resp.status != 200:
                    await interaction.followup.send("❌ Gagal mengunduh gambar.")
                    return
                image_data = await resp.read()

                # Convert to PIL Image for Gemini
                try:
                    pil_image = Image.open(io.BytesIO(image_data))
                    user_content.append(pil_image)
                    log_content += " [Gambar Terlampir]"
                except Exception as e:
                    await interaction.followup.send(f"❌ Error memproses gambar: {e}")
                    return

    # 2. Get History
    history = await bot.memory.get_history(session_id)

    # 3. Save User Message to DB
    await bot.memory.add_message(session_id, "user", log_content)

    # 4. Generate Response
    try:
        response_text = await bot.ai.generate_response(history, user_content)
    except Exception as e:
        await interaction.followup.send(f"⚠️ AI Error: {e}")
        return

    # 5. Save AI Response to DB
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response to Discord
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(0, 200, 255) # Premium Blue
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Direquest oleh {interaction.user.display_name} • /reset untuk hapus ingatan")

        await interaction.followup.send(embed=embed)


@bot.tree.command(name="imagine", description="Buat gambar AI (Premium & Gratis)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Pollinations.ai URL construction
    # We encode the prompt to be URL safe
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(title="🎨 Generating Image...", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
    embed.set_footer(text="Powered by Pollinations.ai (Free)")

    # We send a "Thinking" state first or just verify we can get the image
    # For Pollinations, we can just send the URL as an image, but it's better to download and re-upload
    # to ensure it stays in Discord and loads correctly.

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(image_url) as resp:
                if resp.status == 200:
                    data = await resp.read()
                    file = discord.File(io.BytesIO(data), filename="generation.png")

                    final_embed = discord.Embed(title="🎨 Hasil Generasi Gambar", color=discord.Color.purple())
                    final_embed.add_field(name="Prompt", value=prompt)
                    final_embed.set_image(url="attachment://generation.png")
                    final_embed.set_footer(text="Gemini 2.5 Image Gen • 100% Free")

                    await interaction.followup.send(embed=final_embed, file=file)
                else:
                    await interaction.followup.send("❌ Gagal membuat gambar. Layanan mungkin sedang sibuk.")
        except Exception as e:
            await interaction.followup.send(f"❌ Error: {str(e)}")


@bot.tree.command(name="reset", description="Hapus ingatan percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Ingatan percakapan telah dihapus untuk channel ini!", ephemeral=True)


@bot.tree.command(name="model", description="Ganti Model AI (Flash Lite vs Premium Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat & Ringan)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Premium Pro (Cerdas & Kuat)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("⚠️ AI belum diinisialisasi.", ephemeral=True)
         return

    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Model diganti ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)


@bot.tree.command(name="info", description="Cek status bot dan model saat ini")
async def info(interaction: discord.Interaction):
    model_name = bot.ai.get_current_model_name() if bot.ai else "Tidak Aktif"

    embed = discord.Embed(title="🤖 Bot Info", color=discord.Color.green())
    embed.add_field(name="Model Aktif", value=model_name, inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite (Persisten)", inline=False)
    embed.add_field(name="Fitur", value="Chat, Vision, Image Generation", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Pollinations")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env or environment variables.")
