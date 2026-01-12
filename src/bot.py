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

if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("WARNING: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot may fail to start.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        # Only init AI if key is present to allow Docker debug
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
    """Splits text into chunks of `limit` characters to fit Discord Embed limits."""
    chunks = []
    while len(text) > limit:
        # Find the nearest newline before the limit
        split_index = text.rfind('\n', 0, limit)
        if split_index == -1:
            split_index = limit  # Hard split if no newline

        chunks.append(text[:split_index])
        text = text[split_index:].lstrip() # Remove leading whitespace from next chunk

    if text:
        chunks.append(text)
    return chunks

@bot.tree.command(name="chat", description="Chat with Gemini 2.5 (History & Vision supported)")
@app_commands.describe(message="Your message", image="Optional image attachment")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    await interaction.response.defer()

    if not bot.ai:
        await interaction.followup.send("❌ Error: Google API Key missing.")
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

    # 6. Send Response (Rich Embeds)
    chunks = split_text(response_text, limit=4000)

    for i, chunk in enumerate(chunks):
        # Determine color based on model
        color = discord.Color.purple() if "Pro" in bot.ai.get_current_model_name() else discord.Color.blue()

        embed = discord.Embed(
            description=chunk,
            color=color
        )

        if i == 0:
            embed.set_author(name=f"{bot.ai.get_current_model_name()}", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            embed.set_footer(text=f"Requested by {interaction.user.display_name} • /reset to clear memory")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate a premium AI image (Free)")
@app_commands.describe(prompt="Describe the image you want to generate")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    # Use Pollinations.ai for free generation
    # URL encode the prompt
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

    embed = discord.Embed(
        title="🎨 Image Generated",
        description=f"**Prompt:** {prompt}",
        color=discord.Color.gold()
    )
    embed.set_image(url=image_url)
    embed.set_footer(text="Generated via Pollinations.ai (Free Premium)")

    await interaction.followup.send(embed=embed)

@bot.tree.command(name="reset", description="Clear conversation memory for this channel")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    embed = discord.Embed(description="🧹 **Memory cleared** for this channel.", color=discord.Color.light_grey())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="model", description="Switch AI Model")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash Lite (Fast)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro Premium (Smart)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ API Key missing.", ephemeral=True)
         return

    try:
        new_model_name = bot.ai.set_model(model.value)
        await interaction.response.send_message(f"🤖 Switched to **{new_model_name}**")
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

@bot.tree.command(name="info", description="Show bot status")
async def info(interaction: discord.Interaction):
    model_name = bot.ai.get_current_model_name() if bot.ai else "Unknown"

    embed = discord.Embed(title="🤖 Gemini 2.5 Bot Info", color=discord.Color.green())
    embed.add_field(name="Current Model", value=model_name, inline=False)
    embed.add_field(name="Memory System", value="SQLite (Persistent)", inline=False)
    embed.add_field(name="Image Gen", value="Enabled (Pollinations.ai)", inline=False)
    embed.set_footer(text="Powered by Google Gemini & Pollinations.ai")
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Error: DISCORD_TOKEN not found.")
