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
    exit(1)

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        self.ai = AIHandler(api_key=GOOGLE_API_KEY)

    async def setup_hook(self):
        await self.memory.init_db()
        await self.tree.sync()
        print("Commands synced and DB initialized.")

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

@bot.tree.command(name="chat", description="Mengobrol dengan AI (mendukung memori & gambar)")
@app_commands.describe(message="Pesan Anda untuk AI", image="Lampiran gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    # Use channel_id for shared memory in the channel
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Hanya lampiran gambar yang didukung.")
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
                    await interaction.followup.send(f"❌ Kesalahan memproses gambar: {e}")
                    return

    # 2. Get History
    history = await bot.memory.get_history(session_id)

    # 3. Save User Message to DB
    await bot.memory.add_message(session_id, "user", log_content)

    # 4. Generate Response
    try:
        response_text = await bot.ai.generate_response(history, user_content)
    except Exception as e:
        await interaction.followup.send(f"⚠️ Kesalahan AI: {e}")
        return

    # 5. Save AI Response to DB
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response to Discord
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_str("#00d26a") # Premium Greenish color
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()} berkata:", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Diminta oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar dari teks (AI Image Generation)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    await interaction.followup.send("❌ Gagal membuat gambar. Server sedang sibuk.")
                    return

                data = await resp.read()
                file = discord.File(io.BytesIO(data), filename="image.png")

                embed = discord.Embed(title="🎨 Hasil Generasi Gambar", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
                embed.set_image(url="attachment://image.png")
                embed.set_footer(text=f"Diminta oleh {interaction.user.display_name}")

                await interaction.followup.send(file=file, embed=embed)
    except Exception as e:
         await interaction.followup.send(f"⚠️ Terjadi kesalahan: {e}")


@bot.tree.command(name="reset", description="Hapus memori percakapan untuk channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memori percakapan telah dibersihkan!", ephemeral=True)

@bot.tree.command(name="model", description="Ganti Model AI (Flash Lite vs Premium Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Premium Pro (Cerdas)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Berpindah ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Kesalahan: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Lihat status dan pengaturan bot")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Info Bot", color=discord.Color.gold())
    embed.add_field(name="Model Aktif", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite (Permanen)", inline=False)
    embed.set_footer(text="Powered by Google Gemini 2.5")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
