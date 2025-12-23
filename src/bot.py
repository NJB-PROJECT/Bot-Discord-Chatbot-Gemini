import discord
from discord import app_commands
from discord.ext import commands, tasks
import os
import io
import aiohttp
from dotenv import load_dotenv
from PIL import Image

# Local imports
try:
    from src.memory import MemoryManager
    from src.ai_handler import AIHandler
except ImportError:
    from memory import MemoryManager
    from ai_handler import AIHandler

# Load environment variables
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("Error: DISCORD_TOKEN or GOOGLE_API_KEY not found in environment variables.")
    # We don't exit here to allow unit tests to run, but in prod it will fail.
    if os.getenv("JULES_SESSION_ID") is None:
         exit(1)

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        self.ai = None # Initialized in setup_hook or later

    async def setup_hook(self):
        if GOOGLE_API_KEY:
            self.ai = AIHandler(api_key=GOOGLE_API_KEY)
        await self.memory.init_db()
        await self.tree.sync()
        print("Commands synced and DB initialized.")
        self.status_loop.start()

    @tasks.loop(minutes=5)
    async def status_loop(self):
        if self.ai:
            model_name = self.ai.get_current_model_name().split('/')[-1] # clean name
            activity_name = f"/chat | {model_name}"
            await self.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name=activity_name))

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters."""
    return [text[i:i+limit] for i in range(0, len(text), limit)]

@bot.tree.command(name="chat", description="Chat with the Premium AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
         await interaction.followup.send("❌ AI is not initialized (Missing API Key).")
         return

    # User-specific or Channel-specific memory?
    # To be "Premium" and support multiple users in one channel, channel-based is standard for chatbots,
    # but strictly separating by user might be better for privacy.
    # Let's stick to Channel ID so users can collaborate with the bot.
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    # Handle Image
    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Supported attachments: Images only.")
            return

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
    response_text = await bot.ai.generate_response(history, user_content)

    # 5. Save AI Response to DB
    await bot.memory.add_message(session_id, "model", response_text)

    # 6. Send Response (Premium Embeds)
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(43, 45, 49) # Dark Embed Color
        )

        # Header on first chunk
        if i == 0:
            model_display = bot.ai.get_current_model_name()
            embed.set_author(
                name=f"✨ {model_display}",
                icon_url="https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg" # Generic AI sparkle
            )
            if image:
                embed.set_thumbnail(url=image.url)

        # Footer on last chunk
        if i == len(chunks) - 1:
            embed.set_footer(text=f"Asked by {interaction.user.display_name} • /reset to clear memory")
            embed.timestamp = interaction.created_at

        if i == 0:
            await interaction.followup.send(embed=embed)
        else:
            await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)

    embed = discord.Embed(
        title="🧹 Memory Cleared",
        description="I have forgotten previous conversations in this channel.",
        color=discord.Color.orange()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Switch AI Model")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 1.5 Flash (Fast/Lite)", value="flash"),
    app_commands.Choice(name="Gemini 1.5 Pro (Premium/Powerful)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ AI not initialized.")
         return

    try:
        new_model_name = bot.ai.set_model(model.value)
        embed = discord.Embed(
            title="🔄 Model Switched",
            description=f"Now using: **{new_model_name}**",
            color=discord.Color.blue()
        )
        await interaction.response.send_message(embed=embed)
        # Update status immediately
        await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name=f"/chat | {new_model_name}"))
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
