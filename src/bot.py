import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
import random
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
    print("Warning: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot may not start correctly.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Initialize AI Handler only if Key is present to avoid immediate crash in Docker before env is set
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

import urllib.parse

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters to fit Discord Embed limits."""
    if not text:
        return []
    chunks = []
    while len(text) > limit:
        # Find the last newline within the limit to avoid breaking code blocks or words awkwardly
        split_at = text.rfind('\n', 0, limit)
        if split_at <= 0: # If no newline found or it's at the very beginning
            split_at = limit
        chunks.append(text[:split_at])
        text = text[split_at:]
    chunks.append(text)
    return chunks

@bot.tree.command(name="chat", description="Chat with the AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ API Key missing. Check server logs.", ephemeral=True)
        return

    await interaction.response.defer()

    user_id = str(interaction.user.id)
    # Use channel_id for shared context in a channel, which is usually preferred for bots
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
    chunks = split_text(response_text)

    # Dynamic Color based on Model
    model_name = bot.ai.get_current_model_name()
    embed_color = discord.Color.gold() if "pro" in model_name else discord.Color.blue()
    model_display = "Gemini 1.5 Pro (Premium)" if "pro" in model_name else "Gemini 1.5 Flash (Lite)"

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=embed_color
        )
        if i == 0:
            embed.set_author(name=f"{model_display}", icon_url="https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg")

        # Add footer only to the last chunk
        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate an image using AI (Pollinations)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Sanitize prompt for URL using urllib
    safe_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{safe_prompt}?nologo=true"

    embed = discord.Embed(title="🎨 Image Generation", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
    embed.set_footer(text="Powered by Pollinations.ai")

    async with aiohttp.ClientSession() as session:
        async with session.get(image_url) as resp:
            if resp.status == 200:
                data = await resp.read()
                file = discord.File(io.BytesIO(data), filename="image.png")
                embed.set_image(url="attachment://image.png")
                await interaction.followup.send(embed=embed, file=file)
            else:
                await interaction.followup.send("❌ Failed to generate image. Please try again.")

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    embed = discord.Embed(title="🧹 Memory Cleared", description="I've forgotten our previous conversation in this channel.", color=discord.Color.red())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Switch AI Model (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 1.5 Flash (Fast/Lite)", value="flash"),
    app_commands.Choice(name="Gemini 1.5 Pro (Powerful/Premium)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
        await interaction.response.send_message("❌ API Key missing.", ephemeral=True)
        return

    try:
        new_model_name = bot.ai.set_model(model.value)
        display_name = "Gemini 1.5 Pro" if "pro" in new_model_name else "Gemini 1.5 Flash"

        embed = discord.Embed(title="⚙️ Model Switched", description=f"Now using **{display_name}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status and current settings")
async def info(interaction: discord.Interaction):
    if not bot.ai:
        await interaction.response.send_message("❌ API Key missing.", ephemeral=True)
        return

    embed = discord.Embed(title="🤖 Bot Info", color=discord.Color.green())
    embed.add_field(name="Current Model", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Memory System", value="SQLite (Persistent)", inline=False)
    embed.add_field(name="Image Gen", value="Pollinations.ai (Free Premium)", inline=False)
    embed.set_thumbnail(url=bot.user.avatar.url if bot.user.avatar else None)
    embed.set_footer(text="Premium Free Tier Bot")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env file")
