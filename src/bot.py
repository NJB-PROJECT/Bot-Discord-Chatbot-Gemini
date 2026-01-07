import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
from dotenv import load_dotenv
from PIL import Image
import urllib.parse
import random

# Local imports
from memory import MemoryManager
from ai_handler import AIHandler

# Load environment variables
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    # We don't exit here so the container stays alive for debugging if envs are missing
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
        print("Commands synced and DB initialized.")

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=2000):
    """Splits text into chunks of `limit` characters to fit Discord limits."""
    chunks = []
    while len(text) > limit:
        # Find the nearest newline before the limit to avoid breaking formatting
        split_at = text.rfind('\n', 0, limit)
        if split_at == -1: # No newline found, hard split
            split_at = limit

        chunks.append(text[:split_at])
        text = text[split_at:].lstrip() # Remove leading whitespace from next chunk

    if text:
        chunks.append(text)
    return chunks

@bot.tree.command(name="chat", description="Chat with the AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
        await interaction.followup.send("⚠️ API Key missing. Please check configuration.")
        return

    user_id = str(interaction.user.id)
    # Use channel_id for conversational context in that channel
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

    # 6. Send Response to Discord (Rich Embeds)
    chunks = split_text(response_text, limit=4000) # Embed description limit is 4096

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(0, 162, 255) # Premium Blue
        )
        if i == 0:
            model_name = "Gemini 2.5 " + ("Pro" if "pro" in bot.ai.get_current_model_name() else "Flash Lite")
            embed.set_author(name=f"{model_name}", icon_url=bot.user.avatar.url if bot.user.avatar else "https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg")

        # Add footer only to the last chunk
        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate a premium AI image (Free)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Use Pollinations.ai for free, unlimited, no-API-key generation
    # URL Encode the prompt
    encoded_prompt = urllib.parse.quote(prompt)
    seed = random.randint(0, 100000)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?seed={seed}&width=1024&height=1024&nologo=true"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status != 200:
                    await interaction.followup.send("❌ Failed to generate image. Service might be busy.")
                    return
                data = await resp.read()

                file = discord.File(io.BytesIO(data), filename=f"imagine_{seed}.png")

                embed = discord.Embed(title="🎨 Generated Image", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
                embed.set_image(url=f"attachment://imagine_{seed}.png")
                embed.set_footer(text="Generated via Pollinations.ai (Premium & Free)")

                # Send the final response to the deferred interaction
                await interaction.followup.send(file=file, embed=embed)

    except Exception as e:
        await interaction.followup.send(f"❌ Error: {str(e)}")

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 **Memory Cleared!** I'm ready for a fresh start.", ephemeral=False)

@bot.tree.command(name="model", description="Switch AI Model (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Fast)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro (High Intelligence)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        if not bot.ai:
            await interaction.response.send_message("⚠️ AI system not initialized.", ephemeral=True)
            return

        bot.ai.set_model(model.value)
        # Verify the change
        current = bot.ai.get_current_model_name()
        display_name = "Gemini 2.5 Pro" if "pro" in current else "Gemini 2.5 Flash Lite"

        await interaction.response.send_message(f"🔄 Switched to **{display_name}**.", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status and current settings")
async def info(interaction: discord.Interaction):
    if not bot.ai:
        await interaction.response.send_message("⚠️ AI system not initialized.", ephemeral=True)
        return

    current_model = "Gemini 2.5 Pro" if "pro" in bot.ai.get_current_model_name() else "Gemini 2.5 Flash Lite"

    embed = discord.Embed(title="🤖 Bot Information", color=discord.Color.gold())
    embed.add_field(name="Current Model", value=current_model, inline=True)
    embed.add_field(name="Memory", value="Persistent (SQLite)", inline=True)
    embed.add_field(name="Hosting", value="Docker / Local", inline=True)
    embed.add_field(name="Image Gen", value="Supported (/imagine)", inline=False)
    embed.set_footer(text="Running on Python + Discord.py")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env file.")
