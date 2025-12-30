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

# We will run this check but not exit immediately if it's imported for testing,
# but effectively the bot needs these.
if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("Warning: DISCORD_TOKEN or GOOGLE_API_KEY missing. Bot may not start correctly.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        self.ai = None # Initialize later

    async def setup_hook(self):
        # Initialize AI Handler here to ensure it picks up the key if set late or just safe init
        if GOOGLE_API_KEY:
            self.ai = AIHandler(api_key=GOOGLE_API_KEY)

        await self.memory.init_db()
        await self.tree.sync()
        print("Commands synced and DB initialized.")

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

@bot.tree.command(name="chat", description="Talk to the Premium AI (Supports Context & Vision)")
@app_commands.describe(message="Your message", image="Optional image to analyze")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
         await interaction.followup.send("⚠️ AI System not initialized. Check API Keys.")
         return

    user_id = str(interaction.user.id)
    # Use channel_id to keep conversation distinct per channel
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

    # Check model for color
    model_name = bot.ai.get_current_model_name()
    embed_color = discord.Color.gold() if "pro" in model_name else discord.Color.blue()
    model_display = "💎 Gemini Premium (Pro)" if "pro" in model_name else "⚡ Gemini Lite (Flash)"

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=embed_color
        )
        if i == 0:
            embed.set_author(name=f"{model_display} says:", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate a Premium Image (Free)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Using Pollinations.ai (Free, no key required)
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(title="🎨 Image Generation", description=f"**Prompt:** {prompt}", color=discord.Color.purple())
    embed.set_image(url=image_url)
    embed.set_footer(text="Generated via Pollinations.ai (Free Premium Tier)")

    await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Clear conversation memory")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    embed = discord.Embed(description="🧹 **Memory Cleared!** I have forgotten previous context in this channel.", color=discord.Color.light_grey())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Switch AI Model Tier")
@app_commands.choices(model=[
    app_commands.Choice(name="⚡ Gemini Lite (Flash 1.5) - Fast & Efficient", value="flash"),
    app_commands.Choice(name="💎 Gemini Premium (Pro 1.5) - Smartest & Richest", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("⚠️ AI System not initialized.", ephemeral=True)
         return

    try:
        raw_name = bot.ai.set_model(model.value)
        display_name = "💎 Premium (Pro)" if "pro" in raw_name else "⚡ Lite (Flash)"
        await interaction.response.send_message(f"🔄 Switched to **{display_name}** model.", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env file")
