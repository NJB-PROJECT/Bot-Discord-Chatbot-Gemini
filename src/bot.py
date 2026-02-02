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
        self.session = None # Will be initialized in setup_hook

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

def split_text(text, limit=2000):
    """Splits text into chunks of `limit` characters."""
    # Simple split might cut words, a better approach is usually preferred but this works for now.
    # To be safer with markdown, we try to split by newlines if possible.
    chunks = []
    while text:
        if len(text) <= limit:
            chunks.append(text)
            break

        # Try to find a newline near the limit
        split_at = text.rfind('\n', 0, limit)
        if split_at == -1:
            split_at = limit

        chunks.append(text[:split_at])
        text = text[split_at:].lstrip() # Remove leading whitespace/newlines from next chunk
    return chunks

@bot.tree.command(name="chat", description="Ngobrol dengan AI (dukungan history & gambar)")
@app_commands.describe(message="Pesan anda untuk AI", image="Lampiran gambar opsional")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Hanya lampiran gambar yang didukung.")
            return

        # Download image using shared session
        async with bot.session.get(image.url) as resp:
            if resp.status != 200:
                await interaction.followup.send("❌ Gagal mengunduh lampiran.")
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

    # 3. Save User Message
    await bot.memory.add_message(session_id, "user", log_content)

    # 4. Generate Response
    try:
        response_text = await bot.ai.generate_response(history, user_content)
    except Exception as e:
        await interaction.followup.send(f"⚠️ Terjadi Kesalahan AI: {e}")
        return

    # 5. Save AI Response
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response
    # Determine color based on model
    model_key = bot.ai.get_current_model_key()
    embed_color = discord.Color.gold() if model_key == "pro" else discord.Color.blue()

    chunks = split_text(response_text, limit=4000)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=embed_color
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()} berkata:", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Direquest oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar dari teks (Premium Image Gen)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Encode prompt
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    try:
        async with bot.session.get(image_url) as resp:
            if resp.status != 200:
                await interaction.followup.send("❌ Gagal membuat gambar. Layanan mungkin sibuk.")
                return

            data = await resp.read()
            file = discord.File(io.BytesIO(data), filename=f"imagine_{interaction.id}.png")

            embed = discord.Embed(title="🎨 Hasil Imajinasi", description=f"Prompt: **{prompt}**", color=discord.Color.purple())
            embed.set_image(url=f"attachment://imagine_{interaction.id}.png")
            embed.set_footer(text=f"Generated by {bot.ai.get_current_model_name()}")

            await interaction.followup.send(file=file, embed=embed)

    except Exception as e:
        await interaction.followup.send(f"❌ Error: {str(e)}")

@bot.tree.command(name="reset", description="Hapus memori percakapan channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memori percakapan channel ini telah dibersihkan!", ephemeral=True)

@bot.tree.command(name="model", description="Ganti Model AI (Flash Lite vs Pro Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat/Hemat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Cerdas/Powerful)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Berpindah ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Tampilkan status bot")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Info Bot Premium", color=discord.Color.green())
    embed.add_field(name="Model Saat Ini", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite (Persisten)", inline=False)
    embed.add_field(name="Fitur", value="Chat, Vision, Image Gen", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Pollinations")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
