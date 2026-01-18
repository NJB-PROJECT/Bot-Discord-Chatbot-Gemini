import asyncio
import os
import aiohttp
from dotenv import load_dotenv

# Mocking the AI Handler import to test logic without Discord
from src.ai_handler import AIHandler
from src.memory import MemoryManager

load_dotenv()

TEST_DB_NAME = "test_memory.db"

async def test_ai_logic():
    print("--- Testing AI Logic ---")
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Skipping AI test: No GOOGLE_API_KEY found.")
        return

    try:
        ai = AIHandler(api_key=api_key)
        print(f"Current Model: {ai.get_current_model_name()}")

        # Test text generation
        response = await ai.generate_response([], "Halo, perkenalkan dirimu secara singkat.")
        print(f"AI Response:\n{response}\n")

        # Test model switching
        print("Switching to Pro...")
        ai.set_model("pro")
        print(f"Current Model: {ai.get_current_model_name()}")

        response_pro = await ai.generate_response([], "Apa bedanya kamu dengan versi sebelumnya?")
        print(f"AI Pro Response:\n{response_pro}\n")
    except Exception as e:
        print(f"AI Logic Test Failed: {e}")

async def test_image_generation_availability():
    print("--- Testing Image Generation Endpoint ---")
    prompt = "A futuristic cyberpunk city with neon lights, realistic, 8k"
    url = f"https://image.pollinations.ai/prompt/{prompt.replace(' ', '%20')}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                print(f"URL: {url}")
                print(f"Status Code: {resp.status}")
                if resp.status == 200:
                    print("Image generation API is accessible.")
                else:
                    print("Image generation API might be down or blocking requests.")
    except Exception as e:
        print(f"Image Test Failed: {e}")

async def test_memory():
    print("--- Testing Memory ---")
    if os.path.exists(TEST_DB_NAME):
        os.remove(TEST_DB_NAME)

    mem = MemoryManager(db_path=TEST_DB_NAME)
    await mem.init_db()

    session_id = "test_session"
    await mem.add_message(session_id, "user", "Hello")
    await mem.add_message(session_id, "model", "Hi there")

    history = await mem.get_history(session_id)
    print(f"History retrieved: {len(history)} items")
    assert len(history) == 2 # 2 messages: 1 user, 1 model

    print(history)

    await mem.clear_history(session_id)
    history_cleared = await mem.get_history(session_id)
    print(f"History after clear: {len(history_cleared)}")
    assert len(history_cleared) == 0

    # Cleanup
    if os.path.exists(TEST_DB_NAME):
        os.remove(TEST_DB_NAME)
    print("Memory Test Passed.")

async def main():
    await test_memory()
    await test_image_generation_availability()
    # await test_ai_logic() # Uncomment to test real API calls (consumes quota)

if __name__ == "__main__":
    asyncio.run(main())
