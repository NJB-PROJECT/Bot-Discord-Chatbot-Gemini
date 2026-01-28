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
        # Shared session for http requests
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

def split_text(text, limit=2000):
    """Splits text into chunks of `limit` characters, preserving formatting."""
    chunks = []
    current_chunk = ""

    # Simple split by lines to avoid breaking code blocks strictly mid-line if possible
    lines = text.split('\n')

    for line in lines:
        if len(current_chunk) + len(line) + 1 > limit:
            chunks.append(current_chunk)
            current_chunk = line + "\n"
        else:
            current_chunk += line + "\n"

    if current_chunk:
        chunks.append(current_chunk)

    # Fallback if a single line is too long (rare but possible)
    final_chunks = []
    for chunk in chunks:
        if len(chunk) > limit:
            final_chunks.extend([chunk[i:i+limit] for i in range(0, len(chunk), limit)])
        else:
            final_chunks.append(chunk)

    return final_chunks

@bot.tree.command(name="chat", description="Ngobrol dengan AI (support history & gambar)")
@app_commands.describe(message="Pesan kamu untuk AI", image="Lampiran gambar opsional")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    user_id = str(interaction.user.id)
    # Use channel_id to make it conversational in the channel
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Format tidak didukung: Hanya Gambar.")
            return

        # Download image
        async with bot.session.get(image.url) as resp:
            if resp.status != 200:
                await interaction.followup.send("❌ Gagal mengunduh lampiran.")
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
        await interaction.followup.send(f"⚠️ Error AI: {e}")
        return

    # 5. Save AI Response to DB
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response to Discord
    chunks = split_text(response_text, limit=4000)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(43, 45, 49) # Dark/Premium feel
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        # Add footer only to the last chunk
        if i == len(chunks) - 1:
            embed.set_footer(text=f"Direquest oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Hapus memori percakapan channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memori percakapan channel ini telah dihapus!", ephemeral=True)

@bot.tree.command(name="model", description="Ganti Model AI (Lite vs Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat/Hemat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Pintar/Rich)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Berpindah ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="imagine", description="Buat gambar dari teks (AI Art Generator)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Enhance prompt slightly for better results
    full_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{full_prompt}?width=1024&height=1024&model=flux&nologo=true"

    try:
        async with bot.session.get(url) as resp:
            if resp.status != 200:
                await interaction.followup.send(f"❌ Gagal membuat gambar. Status: {resp.status}")
                return

            data = await resp.read()
            file = discord.File(io.BytesIO(data), filename=f"imagine_{prompt[:20]}.png")

            embed = discord.Embed(title="🎨 AI Art Generator", description=f"Prompt: **{prompt}**", color=discord.Color.purple())
            embed.set_image(url=f"attachment://imagine_{prompt[:20]}.png")
            embed.set_footer(text=f"Generated for {interaction.user.display_name} via Pollinations.ai")

            await interaction.followup.send(file=file, embed=embed)

    except Exception as e:
        await interaction.followup.send(f"⚠️ Terjadi kesalahan: {e}")

@bot.tree.command(name="info", description="Info status bot dan sistem")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Info Bot Gemini 2.5", color=discord.Color.green())
    embed.add_field(name="Model Aktif", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite (Persistent/Aman)", inline=False)
    embed.add_field(name="Fitur Premium", value="✅ Embeds\n✅ Markdown\n✅ Image Gen\n✅ Context Aware", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Pollinations.ai")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
