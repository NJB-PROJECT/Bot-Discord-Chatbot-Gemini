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
# Note: In Docker, if this fails, we rely on PYTHONPATH=/app
try:
    from memory import MemoryManager
    from ai_handler import AIHandler
except ImportError:
    from src.memory import MemoryManager
    from src.ai_handler import AIHandler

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
        self.session = None

    async def setup_hook(self):
        self.session = aiohttp.ClientSession()
        await self.memory.init_db()
        await self.tree.sync()
        print("Commands synced and DB initialized.")

    async def close(self):
        if self.session:
            await self.session.close()
        await super().close()

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters to fit Discord Embed limits."""
    if len(text) <= limit:
        return [text]

    chunks = []
    current_chunk = ""
    for line in text.splitlines(keepends=True):
        if len(current_chunk) + len(line) <= limit:
            current_chunk += line
        else:
            chunks.append(current_chunk)
            current_chunk = line
    if current_chunk:
        chunks.append(current_chunk)
    return chunks

@bot.tree.command(name="chat", description="Ngobrol dengan AI (Bisa ingat percakapan & lihat gambar)")
@app_commands.describe(message="Pesan kamu untuk AI", image="Lampiran gambar (opsional)")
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
        try:
            async with bot.session.get(image.url) as resp:
                if resp.status != 200:
                    await interaction.followup.send("❌ Gagal mengunduh gambar.")
                    return
                image_data = await resp.read()

                # Convert to PIL Image for Gemini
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

    # 6. Send Response to Discord
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(0, 162, 255) # Custom Blue
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Request oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar dari teks (Gratis)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    try:
        # Encode prompt
        encoded_prompt = urllib.parse.quote(prompt)
        # Using Pollinations.ai (Free, no key)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

        # We download it to send as attachment because direct links sometimes don't unroll nicely or expire
        async with bot.session.get(image_url) as resp:
            if resp.status != 200:
                await interaction.followup.send(f"❌ Gagal membuat gambar. Status: {resp.status}")
                return
            data = await resp.read()

        file = discord.File(io.BytesIO(data), filename=f"imagine_{interaction.user.id}.png")

        embed = discord.Embed(title="🎨 Image Generated", description=f"Prompt: `{prompt}`", color=discord.Color.purple())
        embed.set_image(url=f"attachment://imagine_{interaction.user.id}.png")
        embed.set_footer(text=f"Generated via Pollinations.ai • Requested by {interaction.user.display_name}")

        await interaction.followup.send(file=file, embed=embed)

    except Exception as e:
        await interaction.followup.send(f"❌ Terjadi kesalahan: {str(e)}")

@bot.tree.command(name="reset", description="Hapus ingatan percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 **Memori channel ini telah dibersihkan!** AI lupa segalanya.", ephemeral=True)

@bot.tree.command(name="model", description="Ganti Model AI (Flash Lite vs Pro Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Pintar)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Model diganti ke: **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Lihat status bot")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Bot Status", color=discord.Color.green())
    embed.add_field(name="Model Aktif", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite Database (Persistent)", inline=False)
    embed.add_field(name="Fitur", value="• Chat (Text & Image)\n• Image Generation (/imagine)\n• Context Awareness", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Pollinations.ai")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
