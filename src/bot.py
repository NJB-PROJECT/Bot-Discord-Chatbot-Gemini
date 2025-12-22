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
    print("Error: DISCORD_TOKEN or GOOGLE_API_KEY not found in environment variables.")
    # We don't exit here immediately in case we want to catch it in main,
    # but for Docker it's better to crash so the user knows.
    # However, let's allow it to run so the bot object exists, but it won't connect.

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Initialize AI only if key exists to avoid immediate crash on import if env missing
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

def split_text_smart(text, limit=4000):
    """
    Splits text into chunks, attempting to respect code blocks.
    Discord Embed Description limit is 4096. safely use 4000.
    """
    if len(text) <= limit:
        return [text]

    chunks = []
    current_chunk = ""
    inside_code_block = False

    lines = text.split('\n')

    for line in lines:
        # Check for code block toggle
        if line.strip().startswith('```'):
            inside_code_block = not inside_code_block

        # Calculate potential length
        # +1 for newline
        if len(current_chunk) + len(line) + 1 > limit:
            # If we are inside a code block, we need to close it in this chunk
            # and reopen it in the next
            if inside_code_block:
                current_chunk += "```"
                chunks.append(current_chunk)
                current_chunk = "```" + line.split('```')[-1] if '```' in line else "```\n" + line
            else:
                chunks.append(current_chunk)
                current_chunk = line
        else:
            if current_chunk:
                current_chunk += "\n" + line
            else:
                current_chunk = line

    if current_chunk:
        chunks.append(current_chunk)

    return chunks

@bot.tree.command(name="chat", description="Chat with the AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    # Defer immediately to avoid interaction timeout (gives us 15 mins)
    await interaction.response.defer()

    if not bot.ai:
         await interaction.followup.send("❌ Error: Google API Key is missing.")
         return

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type or not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Supported attachments: Images only (JPG, PNG, WEBP).")
            return

        # Download image
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(image.url) as resp:
                    if resp.status != 200:
                        await interaction.followup.send("❌ Failed to download attachment.")
                        return
                    image_data = await resp.read()

                    # Convert to PIL Image for Gemini
                    pil_image = Image.open(io.BytesIO(image_data))
                    user_content.append(pil_image)
                    log_content += " [Image Attached]"
        except Exception as e:
            await interaction.followup.send(f"❌ Error processing image: {e}")
            return

    # 2. Get History
    # (We only send text history to save tokens and DB complexity)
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
    chunks = split_text_smart(response_text)

    for i, chunk in enumerate(chunks):
        # Create a premium-looking embed
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(66, 133, 244) # Google Blue
        )

        # Header (only on first chunk)
        if i == 0:
            model_display = "Gemini Flash" if "flash" in bot.ai.current_model_name else "Gemini Pro"
            embed.set_author(
                name=f"{model_display} AI",
                icon_url="https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d473d5d44130b6a71f61.svg" # Generic Gemini sparkle URL or bot avatar
            )
            # If user attached an image, show it in the embed for context
            if image:
                embed.set_thumbnail(url=image.url)

        # Footer (only on last chunk)
        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory • /model to switch")
            embed.timestamp = interaction.created_at

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    embed = discord.Embed(
        title="✨ Memory Cleared",
        description="I've forgotten our previous conversation in this channel. We can start fresh!",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Switch AI Model (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 1.5 Flash (Fast & Efficient)", value="flash"),
    app_commands.Choice(name="Gemini 1.5 Pro (Reasoning & Complex Tasks)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ Error: Google API Key is missing.", ephemeral=True)
         return

    try:
        new_model_name = bot.ai.set_model(model.value)

        embed = discord.Embed(title="⚙️ Model Switched", color=discord.Color.gold())
        embed.add_field(name="New Model", value=f"`{new_model_name}`", inline=True)
        embed.set_footer(text="Model selection applies to all future messages until restart.")

        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status and current settings")
async def info(interaction: discord.Interaction):
    if not bot.ai:
         await interaction.response.send_message("❌ Error: Google API Key is missing.", ephemeral=True)
         return

    embed = discord.Embed(title="🤖 Bot Information", color=discord.Color.purple())

    # Model Info
    current_model = bot.ai.get_current_model_name()
    embed.add_field(name="🧠 Current Model", value=f"`{current_model}`", inline=True)

    # Status
    embed.add_field(name="🟢 Status", value="Online & Ready", inline=True)

    # Features
    features = (
        "• **Memory**: Remembers conversation history\n"
        "• **Vision**: Can analyze images\n"
        "• **Models**: Switchable (Flash/Pro)\n"
        "• **Premium**: Rich Embed formatting"
    )
    embed.add_field(name="✨ Features", value=features, inline=False)

    embed.set_footer(text="Powered by Google Gemini API")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("CRITICAL: DISCORD_TOKEN is missing!")
    else:
        bot.run(DISCORD_TOKEN)
