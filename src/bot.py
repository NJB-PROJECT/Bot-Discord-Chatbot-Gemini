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

if not DISCORD_TOKEN:
    print("Warning: DISCORD_TOKEN missing.")
if not GOOGLE_API_KEY:
    print("Warning: GOOGLE_API_KEY missing.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Initialize AI Handler even if key is missing (graceful fail later)
        self.ai = AIHandler(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None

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

@bot.tree.command(name="chat", description="Mengobrol dengan AI (Support Text & Gambar)")
@app_commands.describe(message="Pesan kamu untuk AI", image="Lampirkan gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ API Key belum diatur. Cek konfigurasi.", ephemeral=True)
        return

    await interaction.response.defer()

    user_id = str(interaction.user.id)
    # Use channel_id for context/memory so everyone in the channel shares the "conversation"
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
    chunks = split_text(response_text, limit=4000) # Embed limit 4096

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(114, 137, 218) # Discord Blurple-ish
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()} menjawab:", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        # Add footer only to the last chunk
        if i == len(chunks) - 1:
            embed.set_footer(text=f"Diminta oleh {interaction.user.display_name} • /reset untuk hapus memori")
            embed.timestamp = interaction.created_at

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Hapus ingatan percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)

    embed = discord.Embed(
        title="🧹 Memori Bersih",
        description="Ingatan AI untuk channel ini telah dihapus. Kita mulai dari baru!",
        color=discord.Color.orange()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Ganti Model AI (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 1.5 Flash (Cepat & Ringan)", value="flash"),
    app_commands.Choice(name="Gemini 1.5 Pro (Cerdas & Kuat)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
        await interaction.response.send_message("❌ AI belum siap.", ephemeral=True)
        return

    try:
        new_model_name = bot.ai.set_model(model.value)
        embed = discord.Embed(
            title="⚙️ Model Diganti",
            description=f"Sekarang menggunakan: **{new_model_name}**",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="imagine", description="Buat gambar AI (Gratis & Premium)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Encode prompt for URL
    encoded_prompt = urllib.parse.quote(prompt)
    # Pollinations.ai is a great free resource for this without API keys
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(
        title="🎨 Gambar Dibuat!",
        description=f"**Prompt:** {prompt}",
        color=discord.Color.purple()
    )
    embed.set_image(url=image_url)
    embed.set_footer(text="Powered by Pollinations.ai • Gratis & Premium")

    await interaction.followup.send(embed=embed)

@bot.tree.command(name="info", description="Lihat status bot")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Bot Info", color=discord.Color.gold())

    model_name = bot.ai.get_current_model_name() if bot.ai else "Tidak aktif"

    embed.add_field(name="Model Aktif", value=model_name, inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite (Persistent/Local)", inline=False)
    embed.add_field(name="Fitur", value="• Chat (Flash/Pro)\n• Vision (Lihat Gambar)\n• Imagine (Buat Gambar)", inline=False)
    embed.set_footer(text="Dibuat dengan ❤️ menggunakan Python & Gemini")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env or environment variables.")
