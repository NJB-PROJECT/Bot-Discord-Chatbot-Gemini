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
    print("WARNING: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot may not function correctly.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Dictionary to store model preferences: {channel_id: 'flash'|'pro'}
        self.model_preferences = {}

        if GOOGLE_API_KEY:
            self.ai = AIHandler(api_key=GOOGLE_API_KEY)
        else:
            self.ai = None

    async def setup_hook(self):
        await self.memory.init_db()
        await self.tree.sync()
        self.aiohttp_session = aiohttp.ClientSession()
        print("Commands synced, DB initialized, and HTTP session created.")

    async def close(self):
        await self.aiohttp_session.close()
        await super().close()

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
        split_index = text.rfind('\n', 0, limit)
        if split_index == -1:
            split_index = limit
        chunks.append(text[:split_index])
        text = text[split_index:].lstrip()
    return chunks

@bot.tree.command(name="chat", description="Chat with Gemini 2.5 (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ AI System not initialized (Missing API Key).", ephemeral=True)
        return

    await interaction.response.defer()

    user_id = str(interaction.user.id)
    session_id = str(interaction.channel_id)

    # 1. Determine Model
    current_model_key = bot.model_preferences.get(session_id, "flash")
    current_model_name = bot.ai.get_model_name(current_model_key)

    # 2. Prepare User Input
    user_content = [message]
    log_content = message

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Supported attachments: Images only.")
            return

        async with bot.aiohttp_session.get(image.url) as resp:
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

    # 3. Get History
    history = await bot.memory.get_history(session_id)

    # 4. Save User Message to DB
    await bot.memory.add_message(session_id, "user", log_content)

    # 5. Generate Response
    try:
        response_text = await bot.ai.generate_response(history, user_content, model_key=current_model_key)
    except Exception as e:
        await interaction.followup.send(f"⚠️ AI Error: {e}")
        return

    # 6. Save AI Response to DB
    await bot.memory.add_message(session_id, "model", response_text)

    # 7. Send Response to Discord
    chunks = split_text(response_text, limit=4000)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(0, 162, 255) if current_model_key == "flash" else discord.Color.purple()
        )

        if i == 0:
            embed.set_author(
                name=f"{current_model_name}",
                icon_url=bot.user.avatar.url if bot.user.avatar else "https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg"
            )

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate an image (Premium Feature)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(
        title="🎨 Image Generated",
        description=f"**Prompt:** {prompt}",
        color=discord.Color.gold()
    )
    embed.set_image(url=image_url)
    embed.set_footer(text=f"Generated for {interaction.user.display_name} • via Pollinations.ai")

    await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memory cleared for this channel!", ephemeral=True)

@bot.tree.command(name="model", description="Switch AI Model (Per Channel)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Fast & Efficient)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Reasoning & Creative)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    # Store preference in memory
    bot.model_preferences[str(interaction.channel_id)] = model.value

    model_name = bot.ai.get_model_name(model.value) if bot.ai else model.value
    await interaction.response.send_message(f"🤖 Model set to **{model_name}** for this channel.", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status and current settings")
async def info(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    current_key = bot.model_preferences.get(session_id, "flash")

    if not bot.ai:
        model_name = "Disconnected"
    else:
        model_name = bot.ai.get_model_name(current_key)

    embed = discord.Embed(title="🤖 Bot Information", color=discord.Color.green())
    embed.add_field(name="Current Channel Model", value=model_name, inline=False)
    embed.add_field(name="Memory System", value="SQLite (Persistent Local DB)", inline=False)
    embed.add_field(name="Features", value="• Rich Embeds\n• Image Analysis\n• Image Generation (/imagine)\n• Context Memory", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Python")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("Error: DISCORD_TOKEN not found.")
    else:
        bot.run(DISCORD_TOKEN)
