import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
from dotenv import load_dotenv
from PIL import Image
import urllib.parse
import asyncio

# Local imports
from memory import MemoryManager
from ai_handler import AIHandler

# Load environment variables
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("Warning: DISCORD_TOKEN or GOOGLE_API_KEY not found. Ensure .env is set or env vars are passed.")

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
        self.session = None

    async def setup_hook(self):
        await self.memory.init_db()
        self.session = aiohttp.ClientSession()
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
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat & /imagine"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters to fit Discord embed limits."""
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
        # Consuming the newline if present to prevent infinite loop or bad formatting
        if split_at < len(text) and text[split_at] == '\n':
             text = text[split_at+1:]
        else:
             text = text[split_at:]

        chunks.append(chunk)
    return chunks

@bot.tree.command(name="chat", description="Chat dengan AI Gemini 2.5 (Support Gambar)")
@app_commands.describe(message="Pesan kamu untuk AI", image="Lampirkan gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ API Key belum dikonfigurasi.", ephemeral=True)
        return

    await interaction.response.defer()

    # Create a "Thinking" placeholder if needed, though defer() handles the "Bot is thinking..." state.

    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Hanya file gambar yang didukung.")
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
            color=discord.Color.from_rgb(138, 43, 226) if "Pro" in bot.ai.get_current_model_name() else discord.Color.blue()
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Request by {interaction.user.display_name} • /imagine untuk gambar")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Buat gambar premium AI gratis")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    encoded_prompt = urllib.parse.quote(prompt)
    # Using Pollinations.ai (No API Key required, free)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(title="🎨 Generating Image...", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
    embed.set_image(url=image_url)
    embed.set_footer(text="Powered by Pollinations.ai (Free Premium)")

    # Pollinations usually renders on the fly, so sending the URL in an embed works.
    # However, sometimes Discord fails to cache the preview immediately if the generation is slow.
    # To be safe/premium, we could download it and re-upload, but sending the URL is faster and usually works for this API.

    await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Hapus ingatan percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Ingatan percakapan telah dihapus! Mulai topik baru.", ephemeral=False)

@bot.tree.command(name="model", description="Ganti Model AI (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash (Cepat/Lite)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro (Pintar/Premium)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Mode diganti ke **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env or environment variables.")
