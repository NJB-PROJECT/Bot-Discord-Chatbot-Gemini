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
    print("⚠️ Warning: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot might not start correctly.")
    # We don't exit here so Docker can keep running for debugging if needed,
    # but practically the bot needs these.

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        self.ai = None # Initialize later
        if GOOGLE_API_KEY:
             self.ai = AIHandler(api_key=GOOGLE_API_KEY)

    async def setup_hook(self):
        await self.memory.init_db()
        await self.tree.sync()
        print("✅ Commands synced and DB initialized.")

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'✅ Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=2000):
    """Splits text into chunks of `limit` characters, preserving Markdown where possible."""
    chunks = []
    current_chunk = ""

    lines = text.split('\n')
    for line in lines:
        if len(current_chunk) + len(line) + 1 > limit:
            chunks.append(current_chunk)
            current_chunk = line + "\n"
        else:
            current_chunk += line + "\n"

    if current_chunk:
        chunks.append(current_chunk)

    # Fallback if a single line is too long
    final_chunks = []
    for chunk in chunks:
        if len(chunk) > limit:
            final_chunks.extend([chunk[i:i+limit] for i in range(0, len(chunk), limit)])
        else:
            final_chunks.append(chunk)

    return final_chunks

@bot.tree.command(name="chat", description="Ngobrol dengan AI (Bisa ingat percakapan & kirim gambar)")
@app_commands.describe(message="Pesan kamu untuk AI", image="Lampirkan gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
        await interaction.followup.send("❌ API Key Google belum disetting.")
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

    # 6. Send Response to Discord (Rich Embeds)
    chunks = split_text(response_text, limit=3900) # Safety margin for embed limit

    for i, chunk in enumerate(chunks):
        # Determine color based on model
        embed_color = discord.Color.gold() if "Pro" in bot.ai.get_current_model_name() else discord.Color.blue()

        embed = discord.Embed(
            description=chunk,
            color=embed_color
        )

        if i == 0:
            embed.set_author(
                name=f"{bot.ai.get_current_model_name()} menjawab:",
                icon_url=bot.user.avatar.url if bot.user.avatar else None
            )

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Ditanya oleh {interaction.user.display_name} • /reset untuk hapus ingatan")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Hapus ingatan percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Ingatan percakapan di channel ini sudah dihapus!", ephemeral=True)

@bot.tree.command(name="model", description="Ganti Model AI (Lite vs Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Lite (Cepat & Hemat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Premium (Pintar & Detail)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
        await interaction.response.send_message("❌ AI belum dikonfigurasi.", ephemeral=True)
        return

    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🔄 Berhasil ganti ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="imagine", description="Generate gambar premium (Gratis)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat (Inggris lebih akurat)")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Using Pollinations.ai (Free, No Key)
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true"

    embed = discord.Embed(title="🎨 Image Generation", description=f"Prompt: `{prompt}`", color=discord.Color.purple())
    embed.set_image(url=image_url)
    embed.set_footer(text="Powered by Pollinations.ai (Free Premium)")

    await interaction.followup.send(embed=embed)

@bot.tree.command(name="info", description="Lihat status bot dan pengaturan")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Info Bot Gemini 2.5", color=discord.Color.green())
    current_model = bot.ai.get_current_model_name() if bot.ai else "Unknown"

    embed.add_field(name="Model Aktif", value=current_model, inline=False)
    embed.add_field(name="Memory", value="SQLite (Persisten)", inline=False)
    embed.add_field(name="Fitur", value="• Percakapan Kaya (Markdown)\n• Ingatan Konteks\n• Generate Gambar (/imagine)\n• Multi-Modal (Input Gambar)", inline=False)
    embed.set_footer(text="Dibuat dengan Python & Google Gemini")

    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("❌ Cannot start: DISCORD_TOKEN not set.")
