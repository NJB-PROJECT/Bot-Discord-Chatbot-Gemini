import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
from dotenv import load_dotenv
from PIL import Image
import urllib.parse
import time

# Local imports
from memory import MemoryManager
from ai_handler import AIHandler

# Load environment variables
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("WARNING: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot might fail to start or answer.")
    # We continue to allow Docker debugging if keys are missing initially

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Initialize AI Handler only if Key exists to avoid crash on startup if user forgot env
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

def split_text(text, limit=1900):
    """Splits text into chunks of `limit` characters."""
    chunks = []
    current_chunk = ""

    for line in text.splitlines(keepends=True):
        if len(current_chunk) + len(line) <= limit:
            current_chunk += line
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = line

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

@bot.tree.command(name="chat", description="Chat with the AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ Google API Key is missing. Check your environment variables.", ephemeral=True)
        return

    await interaction.response.defer()

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Supported attachments: Images only.")
            return

        # Download image
        async with aiohttp.ClientSession() as session:
            async with session.get(image.url) as resp:
                if resp.status != 200:
                    await interaction.followup.send("❌ Failed to download attachment.")
                    return
                image_data = await resp.read()

                try:
                    pil_image = Image.open(io.BytesIO(image_data))
                    user_content.append(pil_image)
                    log_content += " [Image Attached]"
                except Exception as e:
                    await interaction.followup.send(f"❌ Error processing image: {e}")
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
            color=discord.Color.from_rgb(43, 45, 49) # Dark clean color
        )

        if i == 0:
            model_display = "Flash ⚡" if "flash" in bot.ai.current_model_name else "Pro 🧠"
            embed.set_author(name=f"Gemini {model_display}", icon_url="https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg")

        if i == len(chunks) - 1:
             embed.set_footer(text=f"Asked by {interaction.user.display_name} • /model to switch • /imagine to gen image")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate an image (Premium & Free)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # 100% Free Premium Image Generation using Pollinations.ai
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(title="🎨 Generating Image...", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
    embed.set_image(url=image_url)
    embed.set_footer(text="Generated via Pollinations.ai (Free Premium)")

    await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memory cleared for this channel!", ephemeral=True)

@bot.tree.command(name="model", description="Switch AI Model (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 1.5 Flash (Lite/Fast - Default)", value="flash"),
    app_commands.Choice(name="Gemini 1.5 Pro (Premium/Smart)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ AI not initialized.", ephemeral=True)
         return

    try:
        new_model_name = bot.ai.set_model(model.value)

        embed = discord.Embed(title="⚙️ Model Switched", color=discord.Color.gold())
        embed.add_field(name="New Model", value=f"`{new_model_name}`", inline=False)
        embed.add_field(name="Type", value="Premium" if "pro" in model.value else "Lite/Fast", inline=True)

        await interaction.response.send_message(embed=embed, ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status")
async def info(interaction: discord.Interaction):
    if not bot.ai:
         await interaction.response.send_message("❌ AI not initialized.", ephemeral=True)
         return

    embed = discord.Embed(title="🤖 Gemini Bot Info", color=discord.Color.blue())
    embed.add_field(name="Current Model", value=bot.ai.get_current_model_name(), inline=True)
    embed.add_field(name="Memory", value="Persistent (SQLite)", inline=True)
    embed.add_field(name="Hosting", value="Docker (Self-hosted)", inline=False)
    embed.add_field(name="Features", value="• Chat with History\n• Image Analysis\n• Image Generation (/imagine)\n• Markdown Support", inline=False)

    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in your .env file or environment variables.")
