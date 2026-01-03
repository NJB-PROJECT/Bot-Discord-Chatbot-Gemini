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
    # In Docker, we might want to keep running so user can exec in and fix .env,
    # but for a bot, crashing is usually better to signal error.
    # We will just print loud warning.

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Initialize AI only if key is present to avoid crash on import/dry-run
        if GOOGLE_API_KEY:
            self.ai = AIHandler(api_key=GOOGLE_API_KEY)
        else:
            self.ai = None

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
    """Splits text into chunks of `limit` characters, trying to respect code blocks."""
    chunks = []
    current_chunk = ""

    # Simple line-based splitting to avoid breaking code blocks strictly
    lines = text.split('\n')

    for line in lines:
        if len(line) > limit:
            # If a single line is too long, we must split it hard
            # First, flush current chunk if any
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            # Split the long line into pieces
            for i in range(0, len(line), limit):
                chunks.append(line[i:i+limit])

        elif len(current_chunk) + len(line) + 1 > limit:
            chunks.append(current_chunk)
            current_chunk = line + "\n"
        else:
            current_chunk += line + "\n"

    if current_chunk:
        chunks.append(current_chunk)

    return chunks

@bot.tree.command(name="chat", description="Chat with the AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ Bot is not configured correctly (Missing Google API Key).", ephemeral=True)
        return

    await interaction.response.defer()

    user_id = str(interaction.user.id)
    # Use channel_id to make it conversational in the channel
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message # For simple text logging to DB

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

                # Convert to PIL Image for Gemini
                try:
                    pil_image = Image.open(io.BytesIO(image_data))
                    user_content.append(pil_image)
                    log_content += " [Image Attached]"
                except Exception as e:
                    await interaction.followup.send(f"❌ Error processing image: {e}")
                    return

    # 2. Get History
    history = await bot.memory.get_history(session_id)

    # 3. Save User Message to DB (Text part)
    await bot.memory.add_message(session_id, "user", log_content)

    # 4. Generate Response
    try:
        response_text = await bot.ai.generate_response(history, user_content)
    except Exception as e:
        await interaction.followup.send(f"⚠️ AI Error: {e}")
        return

    # 5. Save AI Response to DB
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response to Discord (using Embeds for "Rich" feel)
    chunks = split_text(response_text, limit=4000) # Embed description limit is 4096

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(0, 162, 255) # "Gemini Blue"ish
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()} says:", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        # Add footer only to the last chunk
        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory")

        if i == 0:
            await interaction.followup.send(embed=embed)
        else:
            await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate an image using AI (Premium & Free)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Using Pollinations.ai for free, unlimited, high-quality image generation
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(
        title="🎨 Image Generation",
        description=f"**Prompt:** {prompt}",
        color=discord.Color.purple()
    )
    embed.set_footer(text="Generated via Pollinations.ai • Free Premium Quality")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status == 200:
                    data = await resp.read()
                    file = discord.File(io.BytesIO(data), filename="generated_image.png")
                    embed.set_image(url="attachment://generated_image.png")
                    await interaction.followup.send(file=file, embed=embed)
                else:
                    await interaction.followup.send("❌ Failed to generate image (API Error).")
    except Exception as e:
        await interaction.followup.send(f"❌ Error: {str(e)}")

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memory cleared for this channel!", ephemeral=True)

@bot.tree.command(name="model", description="Switch AI Model (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 1.5 Flash (Lite/Fast)", value="flash"),
    app_commands.Choice(name="Gemini 1.5 Pro (Premium/Smart)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ Bot not configured.", ephemeral=True)
         return

    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Switched to **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status and current settings")
async def info(interaction: discord.Interaction):
    if not bot.ai:
        await interaction.response.send_message("❌ Bot not configured.", ephemeral=True)
        return

    embed = discord.Embed(title="🤖 Bot Info (Premium)", color=discord.Color.green())
    embed.add_field(name="Current Model", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Memory System", value="SQLite (Persistent)", inline=False)
    embed.add_field(name="Image Gen", value="Supported (/imagine)", inline=False)
    embed.set_footer(text="Powered by Google Gemini 1.5 & Pollinations")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env")
