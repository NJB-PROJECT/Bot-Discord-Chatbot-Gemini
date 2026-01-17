import discord
from discord import app_commands
from discord.ext import commands
import os
import io
import aiohttp
from dotenv import load_dotenv
from PIL import Image
import urllib.parse

# Local imports
from memory import MemoryManager
from ai_handler import AIHandler

# Load environment variables
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Warning instead of exit to allow Docker debugging if keys are missing initially
if not DISCORD_TOKEN or not GOOGLE_API_KEY:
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
        self.session = None

    async def setup_hook(self):
        await self.memory.init_db()
        await self.tree.sync()
        self.session = aiohttp.ClientSession()
        print("Commands synced, DB initialized, and Session created.")

    async def close(self):
        if self.session:
            await self.session.close()
        await super().close()

bot = GeminiBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="/chat | Gemini 2.5"))

def split_text(text, limit=4000):
    """Splits text into chunks of `limit` characters to fit Discord Embed limits."""
    chunks = []
    while text:
        if len(text) <= limit:
            chunks.append(text)
            break

        # Try to split at the last newline before the limit
        split_at = text.rfind('\n', 0, limit)
        if split_at == -1:
            split_at = limit

        chunk = text[:split_at]
        # Consuming the split character(s) appropriately
        # If we split at a newline, we want to start the next chunk after it
        if split_at < len(text) and text[split_at] == '\n':
             text = text[split_at+1:]
        else:
             text = text[split_at:]

        chunks.append(chunk)
    return chunks

@bot.tree.command(name="chat", description="Chat with Gemini 2.5 (supports history & images)")
@app_commands.describe(message="Your message to the AI", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
        await interaction.followup.send("⚠️ API configuration missing. Please check the bot logs.")
        return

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
        async with bot.session.get(image.url) as resp:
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

    # 6. Send Response to Discord
    chunks = split_text(response_text)

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.from_rgb(136, 119, 235) if "pro" in bot.ai.current_model_alias else discord.Color.from_rgb(255, 215, 0)
        )
        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url=bot.user.avatar.url if bot.user.avatar else "https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d4735304ff6292a690345.svg")

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset • /imagine")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate an image (Free Premium)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    try:
        async with bot.session.get(image_url) as resp:
            if resp.status != 200:
                await interaction.followup.send(f"❌ Failed to generate image. Status: {resp.status}")
                return

            data = await resp.read()
            file = discord.File(io.BytesIO(data), filename=f"{prompt[:10].replace(' ', '_')}.png")

            embed = discord.Embed(title="🎨 Generated Image", description=f"Prompt: **{prompt}**", color=discord.Color.purple())
            embed.set_image(url=f"attachment://{file.filename}")
            embed.set_footer(text="Generated via Pollinations.ai (Free Premium)")

            await interaction.followup.send(file=file, embed=embed)

    except Exception as e:
        await interaction.followup.send(f"❌ Error generating image: {str(e)}")


@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    embed = discord.Embed(description="🧹 **Memory Cleared!** I have forgotten previous conversations in this channel.", color=discord.Color.orange())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Switch AI Model (Flash vs Pro)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Fast)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro (Premium/Smart)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
        await interaction.response.send_message("AI not initialized.", ephemeral=True)
        return

    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Switched to **{new_model_name}**", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in .env or environment variables.")
