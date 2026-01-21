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
    # Log warning but don't exit to allow Docker debugging if variables are missing
    print("Warning: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot may not function correctly.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        if GOOGLE_API_KEY:
            self.ai = AIHandler(api_key=GOOGLE_API_KEY)
        else:
            self.ai = None

    async def setup_hook(self):
        await self.memory.init_db()
        await self.tree.sync()
        self.session = aiohttp.ClientSession()
        print("Commands synced, DB initialized, and Session started.")

    async def close(self):
        await self.session.close()
        await super().close()

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat | /imagine"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

@bot.tree.command(name="chat", description="Ngobrol dengan AI (Mendukung Memori & Gambar)")
@app_commands.describe(message="Pesan untuk AI", image="Lampirkan gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
         await interaction.response.send_message("❌ API Key missing.", ephemeral=True)
         return

    await interaction.response.defer()

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Hanya gambar yang didukung.")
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
        await interaction.followup.send(f"⚠️ AI Error: {e}")
        return

    # 5. Save AI Response
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(43, 45, 49) # Dark clean color
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url="https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg")

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Request oleh {interaction.user.display_name} • /reset untuk hapus memori")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate gambar AI (Gratis & Premium)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(title="🎨 Generating Image...", description=f"Prompt: `{prompt}`", color=discord.Color.purple())
    embed.set_footer(text="Powered by Pollinations.ai")

    try:
        async with bot.session.get(image_url) as resp:
            if resp.status == 200:
                data = await resp.read()
                file = discord.File(io.BytesIO(data), filename="image.png")

                final_embed = discord.Embed(title="🎨 Image Generated", color=discord.Color.purple())
                final_embed.set_image(url="attachment://image.png")
                final_embed.set_footer(text=f"Prompt: {prompt}")

                await interaction.followup.send(file=file, embed=final_embed)
            else:
                await interaction.followup.send(f"❌ Gagal generate gambar. Status: {resp.status}")
    except Exception as e:
        await interaction.followup.send(f"❌ Error: {e}")

@bot.tree.command(name="reset", description="Hapus memori percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memori percakapan telah dihapus!", ephemeral=True)

@bot.tree.command(name="model", description="Ganti Model AI (Flash Lite vs Pro Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Cepat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Pintar)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
        await interaction.response.send_message("❌ AI not initialized.", ephemeral=True)
        return

    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Model diganti ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Info status bot dan settings")
async def info(interaction: discord.Interaction):
    if not bot.ai:
         await interaction.response.send_message("❌ AI not initialized.", ephemeral=True)
         return

    embed = discord.Embed(title="🤖 Bot Status", color=discord.Color.blue())
    embed.add_field(name="Current Model", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Memory", value="Persistent (SQLite)", inline=False)
    embed.add_field(name="Features", value="Chat, Vision, Image Gen (/imagine)", inline=False)
    embed.set_thumbnail(url=bot.user.avatar.url if bot.user.avatar else None)
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env or environment variables.")
