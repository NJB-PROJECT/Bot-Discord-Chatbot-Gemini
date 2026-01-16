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
    # Log warning but don't exit to allow Docker to stay alive for debugging
    print("Warning: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot might fail to start.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        self.ai = None # Initialize later
        self.session = None

    async def setup_hook(self):
        # Initialize AI Handler
        if GOOGLE_API_KEY:
            self.ai = AIHandler(api_key=GOOGLE_API_KEY)

        # Initialize DB
        await self.memory.init_db()

        # Sync Commands
        await self.tree.sync()

        # Shared session for HTTP requests
        self.session = aiohttp.ClientSession()

        print("✅ Sistem Bot Gemini 2.5 Siap!")

    async def close(self):
        if self.session:
            await self.session.close()
        await super().close()

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat | Gemini 2.5"))

def split_text(text, limit=3800):
    """Splits text into chunks of `limit` characters, respecting newlines."""
    chunks = []
    while len(text) > limit:
        split_index = text.rfind('\n', 0, limit)

        if split_index == -1:
            split_index = limit
        elif split_index == 0:
             text = text[1:]
             continue

        chunks.append(text[:split_index])

        if split_index < len(text) and text[split_index] == '\n':
             text = text[split_index+1:]
        else:
             text = text[split_index:]

    if text:
        chunks.append(text)
    return chunks

@bot.tree.command(name="chat", description="Ngobrol dengan AI Gemini 2.5 (Support Gambar)")
@app_commands.describe(message="Pesan untuk AI", image="Lampirkan gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
         await interaction.followup.send("❌ **Error**: API Key Google belum dikonfigurasi.")
         return

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ **Error**: Hanya file gambar yang didukung.")
            return

        # Download image using shared session
        async with bot.session.get(image.url) as resp:
            if resp.status != 200:
                await interaction.followup.send("❌ Gagal mengunduh gambar.")
                return
            image_data = await resp.read()

            try:
                pil_image = Image.open(io.BytesIO(image_data))
                user_content.append(pil_image)
                log_content += " [Image Attached]"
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
        await interaction.followup.send(f"⚠️ **AI Error**: {e}")
        return

    # 5. Save AI Response
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response
    chunks = split_text(response_text)

    model_name = bot.ai.get_current_model_name()
    # Color logic: Purple for Pro, Green for Flash/Lite
    embed_color = discord.Color.purple() if "Pro" in model_name else discord.Color.green()

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=embed_color
        )
        if i == 0:
            embed.set_author(name=f"{model_name}", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Request oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar AI (Gratis & Unlimited)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    start_embed = discord.Embed(
        description=f"🎨 Sedang melukis: **{prompt}**...",
        color=discord.Color.orange()
    )
    await interaction.followup.send(embed=start_embed)

    # Fetch image to ensure it exists/load it
    async with bot.session.get(image_url) as resp:
        if resp.status != 200:
            await interaction.followup.send("❌ Gagal membuat gambar. Coba lagi nanti.")
            return
        data = await resp.read()

    file = discord.File(io.BytesIO(data), filename="image.png")

    embed = discord.Embed(title="🎨 Hasil Generasi Gambar", description=f"Prompt: `{prompt}`", color=discord.Color.gold())
    embed.set_image(url="attachment://image.png")
    embed.set_footer(text="Powered by Pollinations.ai (Free Premium)")

    await interaction.channel.send(embed=embed, file=file)

@bot.tree.command(name="reset", description="Hapus memori percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)

    embed = discord.Embed(
        description="🧹 **Memori Telah Direset!**\nSaya sudah melupakan percakapan sebelumnya di channel ini.",
        color=discord.Color.red()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Ganti Model AI (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat/Hemat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro (Pintar/Premium)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ AI belum siap.", ephemeral=True)
         return

    try:
        new_model_name = bot.ai.set_model(model.value)
        embed = discord.Embed(
            description=f"⚙️ Mode AI diganti ke: **{new_model_name}**",
            color=discord.Color.blue()
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Status Bot & Sistem")
async def info(interaction: discord.Interaction):
    model_name = bot.ai.get_current_model_name() if bot.ai else "N/A"

    embed = discord.Embed(title="🤖 Info Sistem Gemini 2.5", color=discord.Color.blurple())
    embed.add_field(name="Model Aktif", value=f"`{model_name}`", inline=False)
    embed.add_field(name="Sistem Memori", value="✅ SQLite (Persisten)", inline=True)
    embed.add_field(name="Hosting", value="🐳 Docker Container", inline=True)
    embed.add_field(name="Status", value="🟢 Online", inline=True)
    embed.set_footer(text="Developed for Premium Experience (Free)")

    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("❌ CRITICAL: DISCORD_TOKEN tidak ditemukan.")
