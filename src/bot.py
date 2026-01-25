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
    exit(1)

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        self.ai = AIHandler(api_key=GOOGLE_API_KEY)
        self.session = None

    async def setup_hook(self):
        self.session = aiohttp.ClientSession()
        await self.memory.init_db()
        await self.tree.sync()
        print("Commands synced and DB initialized.")

    async def close(self):
        if self.session:
            await self.session.close()
        await super().close()

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat"))

def split_text(text, limit=2000):
    """Splits text into chunks of `limit` characters, respecting newlines."""
    chunks = []
    while len(text) > limit:
        split_index = text.rfind('\n', 0, limit)
        if split_index == -1:
            split_index = limit

        chunks.append(text[:split_index])

        if split_index < len(text) and text[split_index] == '\n':
            text = text[split_index + 1:]
        else:
            text = text[split_index:]

    if text:
        chunks.append(text)
    return chunks

@bot.tree.command(name="imagine", description="Generate an image from text")
@app_commands.describe(prompt="Description of the image")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Use Pollinations.ai for free image generation
    # Replace spaces with %20 is handled by browser usually, but safe to just insert prompt
    url = f"https://image.pollinations.ai/prompt/{prompt}"

    try:
        async with bot.session.get(url) as resp:
            if resp.status != 200:
                await interaction.followup.send("❌ Failed to generate image (API error).")
                return
            data = await resp.read()

        file = discord.File(io.BytesIO(data), filename="image.png")
        embed = discord.Embed(title="🎨 Image Generated", description=f"Prompt: {prompt}", color=discord.Color.purple())
        embed.set_image(url="attachment://image.png")
        embed.set_footer(text="Powered by Pollinations.ai • Gemini 2.5 Premium")

        await interaction.followup.send(embed=embed, file=file)
    except Exception as e:
         await interaction.followup.send(f"❌ Error generating image: {e}")

@bot.tree.command(name="chat", description="Chat with the AI (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    user_id = str(interaction.user.id)
    # Use user_id as session_id for personal memory, or interaction.channel_id for channel memory
    # Here we use channel_id to make it conversational in the channel
    session_id = str(interaction.channel_id)

    # 1. Prepare User Input
    user_content = [message]
    log_content = message # For simple text logging to DB

    if image:
        if not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Supported attachments: Images only.")
            return

        # Download image
        async with bot.session.get(image.url) as resp:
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

    # 2. Get History (Text only for now as persisting images in DB is heavy,
    # history context will be text-based for past turns)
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
            color=discord.Color.blue()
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

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Memory cleared for this channel!", ephemeral=True)

@bot.tree.command(name="model", description="Switch AI Model (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Fast)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro (Powerful)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Switched to **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status and current settings")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 Bot Info", color=discord.Color.green())
    embed.add_field(name="Current Model", value=bot.ai.get_current_model_name(), inline=False)
    embed.add_field(name="Memory System", value="SQLite (Persistent)", inline=False)
    embed.set_footer(text="Powered by Google Gemini")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
