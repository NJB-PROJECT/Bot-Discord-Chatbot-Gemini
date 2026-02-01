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
        self.http_session = None

    async def setup_hook(self):
        self.http_session = aiohttp.ClientSession()
        await self.memory.init_db()
        await self.tree.sync()
        print("Commands synced and DB initialized.")

    async def close(self):
        if self.http_session:
            await self.http_session.close()
        await super().close()

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters."""
    # Simple split by newline to preserve formatting if possible, else hard split
    if len(text) <= limit:
        return [text]

    chunks = []
    while text:
        if len(text) <= limit:
            chunks.append(text)
            break

        # Try to find a newline near the limit
        split_at = text.rfind('\n', 0, limit)
        if split_at == -1:
            split_at = limit

        chunk = text[:split_at]
        chunks.append(chunk)
        text = text[split_at:].lstrip() # Consume the used part

    return chunks

@bot.tree.command(name="chat", description="Mengobrol dengan AI (Mendukung riwayat & gambar)")
@app_commands.describe(message="Pesan Anda untuk AI", image="Lampiran gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Lampiran harus berupa gambar.")
            return

        # Download image
        async with bot.http_session.get(image.url) as resp:
            if resp.status != 200:
                await interaction.followup.send("❌ Gagal mengunduh gambar.")
                return
            image_data = await resp.read()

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

    # 6. Send Response
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(10, 10, 10) # Dark theme premium feel
        )
        if i == 0:
            model_name = bot.ai.get_current_model_name()
            embed.set_author(name=f"{model_name}", icon_url="https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg")

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Request oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar menggunakan AI (Gratis & Unlimited)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    try:
        encoded_prompt = urllib.parse.quote(prompt)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

        # Download the image to send as attachment (better reliability than embedding URL)
        async with bot.http_session.get(image_url) as resp:
            if resp.status != 200:
                await interaction.followup.send(f"❌ Gagal membuat gambar. Server merespons dengan kode {resp.status}.")
                return

            data = await resp.read()
            file = discord.File(io.BytesIO(data), filename=f"{prompt[:20]}.png")

            embed = discord.Embed(title="🎨 AI Image Generation", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
            embed.set_footer(text="Powered by Pollinations.ai")

            await interaction.followup.send(embed=embed, file=file)

    except Exception as e:
        await interaction.followup.send(f"❌ Terjadi kesalahan: {e}")

@bot.tree.command(name="reset", description="Hapus memori percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memori percakapan telah dihapus! Mulai topik baru.", ephemeral=False)

@bot.tree.command(name="model", description="Ganti Model AI")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat & Ringan)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Cerdas & Detail)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"✨ Model diganti ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Status Bot")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Informasi Bot", color=discord.Color.gold())
    embed.add_field(name="Model Aktif", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite (Persisten)", inline=False)
    embed.add_field(name="Fitur", value="• Chat Context\n• Image Analysis\n• Image Generation (/imagine)", inline=False)
    embed.set_footer(text="Gemini 2.5 Premium Implementation")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
