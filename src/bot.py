import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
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
    # We don't exit here so the container can stay alive and print logs if keys are missing
    print("CRITICAL ERROR: DISCORD_TOKEN or GOOGLE_API_KEY not found in environment variables.")
    # In a real deployment we might want to exit, but for debugging Docker it's helpful to see the log.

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

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

@bot.tree.command(name="chat", description="Chat with the Premium AI (supports history & images)")
@app_commands.describe(message="Your message", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ Bot is not configured correctly (Missing Google API Key).", ephemeral=True)
        return

    await interaction.response.defer()

    # Determine context (Personal vs Channel)
    # Using Channel ID allows for group conversations where the bot remembers the thread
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

    # 6. Send Response
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(43, 45, 49) # Dark/Premium discord-like color
        )
        if i == 0:
            model_display = "✨ Gemini Pro" if "pro" in bot.ai.current_model_name else "⚡ Gemini Flash"
            embed.set_author(name=f"{model_display} AI", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Asked by {interaction.user.display_name} • /imagine to create images")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate a premium AI image (Free)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    try:
        image_url = bot.ai.generate_image_url(prompt)

        embed = discord.Embed(
            title="🎨 Image Generation",
            description=f"**Prompt:** {prompt}",
            color=discord.Color.purple()
        )
        embed.set_image(url=image_url)
        embed.set_footer(text="Generated via Pollinations.ai")

        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(f"❌ Error generating image: {str(e)}")

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 **Memory Cleared**\nI've forgotten our previous conversation in this channel. Let's start fresh!", ephemeral=True)

@bot.tree.command(name="model", description="Switch AI Model Tier")
@app_commands.choices(model=[
    app_commands.Choice(name="⚡ Gemini 1.5 Flash (Fast & Efficient)", value="flash"),
    app_commands.Choice(name="✨ Gemini 1.5 Pro (High Reasoning & Creative)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
        await interaction.response.send_message("❌ Bot not configured.", ephemeral=True)
        return

    try:
        new_model_name = bot.ai.set_model(model.value)

        display_name = "✨ Gemini 1.5 Pro" if model.value == "pro" else "⚡ Gemini 1.5 Flash"
        desc = "Switched to High-Intelligence Mode." if model.value == "pro" else "Switched to Fast/Lite Mode."

        embed = discord.Embed(title=f"Model Switched: {display_name}", description=desc, color=discord.Color.gold())
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("Bot cannot start: DISCORD_TOKEN missing.")
    else:
        bot.run(DISCORD_TOKEN)
