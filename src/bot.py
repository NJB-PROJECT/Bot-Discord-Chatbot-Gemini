import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
import urllib.parse
from dotenv import load_dotenv
from PIL import Image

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

def split_text(text, limit=2000):
    """Splits text into chunks of `limit` characters."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

@bot.tree.command(name="chat", description="Ngobrol dengan Gemini 2.5 (Support Memory & Gambar)")
@app_commands.describe(message="Pesan untuk AI", image="Upload gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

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
                    log_content += " [Image Attached]"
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

    # 6. Send Response to Discord (using Embeds for "Rich" feel)
    chunks = split_text(response_text, limit=4000)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.blue()
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()} says:", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Request oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar AI berkualitas tinggi (Premium & Gratis)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Use Pollinations.ai (Free, No Key)
    # FIX: Encode the FULL prompt including suffix to handle spaces correctly
    full_prompt = f"{prompt} highly detailed, 8k, realistic, cinematic lighting"
    encoded_prompt = urllib.parse.quote(full_prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status != 200:
                    await interaction.followup.send("❌ Gagal menghubungi server gambar.")
                    return
                data = await resp.read()

                filename = f"imagine_{interaction.id}.png"
                file = discord.File(io.BytesIO(data), filename=filename)

                embed = discord.Embed(
                    title="🎨 Gemini Studio",
                    description=f"**Prompt:** {prompt}",
                    color=discord.Color.purple()
                )
                embed.set_image(url=f"attachment://{filename}")
                embed.set_footer(text=f"Generated for {interaction.user.display_name} | via Pollinations.ai")

                await interaction.followup.send(embed=embed, file=file)
    except Exception as e:
        await interaction.followup.send(f"❌ Terjadi kesalahan: {e}")

@bot.tree.command(name="reset", description="Hapus memori percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memori percakapan telah dihapus! Mulai topik baru.", ephemeral=False)

@bot.tree.command(name="model", description="Ganti Model AI (Flash Lite vs Pro Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite ⚡ (Cepat & Ringan)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium 🌟 (Cerdas & Detail)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        # Verify the change by asking the AI instance
        display_name = bot.ai.get_current_model_name()
        await interaction.response.send_message(f"🤖 Model diganti ke: **{display_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Cek status bot dan model aktif")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Bot Info System", color=discord.Color.green())
    embed.add_field(name="Active Model", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Memory System", value="SQLite (Persistent/Dockerized)", inline=False)
    embed.add_field(name="Features", value="• Chat Context\n• Image Vision (Input)\n• Image Gen (/imagine)\n• Markdown Rich Text", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Pollinations.ai")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("DISCORD_TOKEN is missing!")
    else:
        bot.run(DISCORD_TOKEN)
