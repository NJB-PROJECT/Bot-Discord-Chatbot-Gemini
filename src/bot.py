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

# Check keys but don't crash immediately (helpful for Docker logs debugging)
if not DISCORD_TOKEN or not GOOGLE_API_KEY:
    print("Warning: DISCORD_TOKEN or GOOGLE_API_KEY not found. Bot may not function correctly.")

# Setup Intents
intents = discord.Intents.default()
intents.message_content = True

class GeminiBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.memory = MemoryManager()
        self.ai = AIHandler(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None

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

@bot.tree.command(name="chat", description="Ngobrol dengan AI (Supports History & Images)")
@app_commands.describe(message="Pesan untuk AI", image="Lampirkan gambar (opsional)")
async def chat(interaction: discord.Interaction, message: str, image: discord.Attachment = None):
    if not bot.ai:
        await interaction.response.send_message("❌ API Key is missing. Check server logs.", ephemeral=True)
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

    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            description=chunk,
            color=discord.Color.purple() if bot.ai.current_model_name == 'pro' else discord.Color.blue()
        )
        if i == 0:
            embed.set_author(name="Gemini 2.5", icon_url=bot.user.avatar.url if bot.user.avatar else None)

        if i == len(chunks) - 1:
            model_display = "Premium (Pro)" if bot.ai.current_model_name == 'pro' else "Lite (Flash)"
            embed.set_footer(text=f"Model: {model_display} • Requested by {interaction.user.display_name}")

        await interaction.followup.send(embed=embed)

@bot.tree.command(name="imagine", description="Generate gambar AI (Gratis & Premium)")
@app_commands.describe(prompt="Deskripsi gambar yang ingin dibuat")
async def imagine(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()

    try:
        image_url = await bot.ai.generate_image(prompt)

        embed = discord.Embed(
            title="🎨 Image Generated",
            description=f"Prompt: **{prompt}**",
            color=discord.Color.gold()
        )
        embed.set_image(url=image_url)
        embed.set_footer(text="Powered by Pollinations.ai • Gemini 2.5")

        await interaction.followup.send(embed=embed)

    except Exception as e:
        await interaction.followup.send(f"❌ Error generating image: {e}")

@bot.tree.command(name="reset", description="Hapus ingatan percakapan di channel ini")
async def reset(interaction: discord.Interaction):
    session_id = str(interaction.channel_id)
    await bot.memory.clear_history(session_id)
    await interaction.response.send_message(f"🧹 Ingatan percakapan telah dihapus!", ephemeral=True)

@bot.tree.command(name="model", description="Ganti Model AI (Lite vs Premium)")
@app_commands.choices(model=[
    app_commands.Choice(name="Gemini 2.5 Flash (Lite/Cepat)", value="flash"),
    app_commands.Choice(name="Gemini 2.5 Pro (Premium/Cerdas)", value="pro")
])
async def model_switch(interaction: discord.Interaction, model: app_commands.Choice[str]):
    if not bot.ai:
         await interaction.response.send_message("❌ AI not initialized.", ephemeral=True)
         return

    try:
        bot.ai.set_model(model.value)
        # Update styling based on model
        response = f"🤖 Mode diganti ke **{model.name}**"
        await interaction.response.send_message(response, ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

if __name__ == "__main__":
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("Please set DISCORD_TOKEN in your .env file")
