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

    async def on_ready(self):
        print(f'Logged in as {self.user} (ID: {self.user.id})')
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat | Gemini 2.5"))

bot = GeminiBot()

def split_text(text, limit=3000):
    """Splits text into chunks of `limit` characters to fit in Embeds."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

@bot.tree.command(name="chat", description="Ngobrol dengan AI (Bisa ingat percakapan & lihat gambar)")
@app_commands.describe(message="Pesan kamu untuk AI", image="Lampiran gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    user_id = str(interaction.user.id)
    # Use channel_id for shared conversation in the channel
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            embed = discord.Embed(title="❌ Error", description="Format file harus gambar.", color=discord.Color.red())
            await interaction.followup.send(embed=embed)
            return

        # Download image
        async with aiohttp.ClientSession() as session:
            async with session.get(image.url) as resp:
                if resp.status != 200:
                    embed = discord.Embed(title="❌ Error", description="Gagal mengunduh gambar.", color=discord.Color.red())
                    await interaction.followup.send(embed=embed)
                    return
                image_data = await resp.read()

                # Convert to PIL Image for Gemini
                try:
                    pil_image = Image.open(io.BytesIO(image_data))
                    user_content.append(pil_image)
                    log_content += " [Gambar Terlampir]"
                except Exception as e:
                    embed = discord.Embed(title="❌ Error", description=f"Gagal memproses gambar: {e}", color=discord.Color.red())
                    await interaction.followup.send(embed=embed)
                    return

    # 2. Get History
    history = await bot.memory.get_history(session_id)

    # 3. Save User Message to DB
    await bot.memory.add_message(session_id, "user", log_content)

    # 4. Generate Response
    try:
        response_text = await bot.ai.generate_response(history, user_content)
    except Exception as e:
        embed = discord.Embed(title="⚠️ AI Error", description=str(e), color=discord.Color.red())
        await interaction.followup.send(embed=embed)
        return

    # 5. Save AI Response to DB
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response to Discord (Rich Embeds)
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(10, 200, 255) # Premium Cyan color
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Direquest oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar dari teks (AI Image Generation)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Encode prompt for URL
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status != 200:
                    embed = discord.Embed(title="❌ Error", description="Gagal membuat gambar. Server sedang sibuk.", color=discord.Color.red())
                    await interaction.followup.send(embed=embed)
                    return

                data = await resp.read()
                file = discord.File(io.BytesIO(data), filename="generated_image.jpg")

                embed = discord.Embed(title="🎨 Hasil Generasi Gambar", description=f"Prompt: **{prompt}**", color=discord.Color.purple())
                embed.set_image(url="attachment://generated_image.jpg")
                embed.set_footer(text=f"Powered by Pollinations • {bot.ai.get_current_model_name()}")

                await interaction.followup.send(embed=embed, file=file)

    except Exception as e:
        embed = discord.Embed(title="❌ Error", description=f"Terjadi kesalahan: {e}", color=discord.Color.red())
        await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Hapus memori percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    embed = discord.Embed(title="🧹 Memori Direset", description="Ingatan percakapan di channel ini telah dihapus.", color=discord.Color.green())
    await interaction.response.send_message(embed=embed, ephemeral=False)

@bot.tree.command(name="model", description="Ganti Model AI (Lite vs Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat & Ringan)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Pintar & Kreatif)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        embed = discord.Embed(title="🤖 Model Diganti", description=f"Sekarang menggunakan: **{new_model_name}**", color=discord.Color.gold())
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Cek status bot")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Informasi Bot", color=discord.Color.blue())
    embed.add_field(name="Model Aktif", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Sistem Memori", value="SQLite (Persisten)", inline=False)
    embed.add_field(name="Fitur", value="Chat, Vision, Image Gen (/imagine)", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Pollinations.ai")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
