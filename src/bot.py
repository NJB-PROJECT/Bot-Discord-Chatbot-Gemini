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

# Note: We do not exit immediately here to allow Docker to start up and user to exec in to debug if needed.
# But we will warn loudly.
if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("WARNING: DISCORD_TOKEN or GOOGLE_API_KEY not found in environment variables. Bot may fail to start.")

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
        print("Commands synced and DB initialized.")

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=2000):
    """Splits text into chunks of `limit` characters."""
    chunks = []
    while text:
        if len(text) <= limit:
            chunks.append(text)
            break

        # Try to split at a newline close to the limit
        split_at = text.rfind('\n', 0, limit)

        if split_at == -1:
            # If no newline found, force split at limit
            split_at = limit

        chunks.append(text[:split_at])
        # Skip the newline char if we split there
        text = text[split_at:].lstrip()

    return chunks

@bot.tree.command(name="chat", description="Chat with the AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ API Key missing. Please configure GOOGLE_API_KEY.", ephemeral=True)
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
    chunks = split_text(response_text, limit=4000)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(114, 137, 218) # Discord Blurple
        )
        if i == 0:
            model_name = bot.ai.get_current_model_name()
            icon = "⚡" if "flash" in model_name else "🧠"
            embed.set_author(name=f"{icon} {model_name} says:", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate an image from text (Free Premium Feature)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Encode prompt for URL
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(
        title="🎨 Image Generation",
        description=f"**Prompt:** {prompt}",
        color=discord.Color.purple()
    )
    embed.set_footer(text="Generated via Pollinations.ai (Free)")

    # Send the image
    async with aiohttp.ClientSession() as session:
        async with session.get(image_url) as resp:
            if resp.status == 200:
                data = await resp.read()
                file = discord.File(io.BytesIO(data), filename="generated.png")
                embed.set_image(url="attachment://generated.png")
                await interaction.followup.send(file=file, embed=embed)
            else:
                await interaction.followup.send("❌ Failed to generate image. Please try again later.")

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    embed = discord.Embed(description="🧹 **Memory Cleared!** I have forgotten our previous conversation in this channel.", color=discord.Color.orange())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Switch AI Model")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 1.5 Flash (Fast/Lite)", value="flash"),
    app_commands.Choice(name="Gemini 1.5 Pro (Premium/Smart)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ API Key missing.", ephemeral=True)
         return

    try:
        new_model_name = bot.ai.set_model(model.value)
        embed = discord.Embed(title="⚙️ Model Switched", description=f"Now using **{new_model_name}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status and current settings")
async def info(interaction: discord.Interaction):
    if bot.ai:
        current_model = bot.ai.get_current_model_name()
    else:
        current_model = "N/A (No API Key)"

    embed = discord.Embed(title="🤖 Bot Info", color=discord.Color.gold())
    embed.add_field(name="Current Model", value=f"`{current_model}`", inline=True)
    embed.add_field(name="Memory", value="`SQLite` (Persistent)", inline=True)
    embed.add_field(name="Image Gen", value="`Pollinations.ai` (Free)", inline=True)
    embed.add_field(name="Hosting", value="Docker Container", inline=True)
    embed.set_footer(text="Premium Free Bot • Gemini 1.5")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Error: DISCORD_TOKEN is missing. Please set it in your environment or .env file.")
