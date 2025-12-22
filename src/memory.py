import aiosqlite
import time
import os

# Determine DB path based on environment or default to local folder
# In Docker, we will map /app/data so we want the DB there.
DATA_DIR = os.getenv("DATA_DIR", ".")
DB_NAME = os.path.join(DATA_DIR, "bot_memory.db")

class MemoryManager:
    def __init__(self, db_path=DB_NAME):
        self.db_path = db_path
        # Ensure directory exists if it's not current dir
        dirname = os.path.dirname(self.db_path)
        if dirname and not os.path.exists(dirname):
            os.makedirs(dirname, exist_ok=True)

    async def init_db(self):
        """Initialize the database table."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp REAL NOT NULL
                )
            """)
            await db.commit()

    async def add_message(self, session_id: str, role: str, content: str):
        """Add a message to the history."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO chat_history (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                (str(session_id), role, content, time.time())
            )
            await db.commit()

    async def get_history(self, session_id: str, limit: int = 20):
        """Retrieve recent chat history."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT role, content FROM chat_history WHERE session_id = ? ORDER BY timestamp DESC LIMIT ?",
                (str(session_id), limit)
            ) as cursor:
                rows = await cursor.fetchall()
                # Return in chronological order, mapping roles to Gemini format
                # Gemini expects 'user' and 'model'
                return [{"role": row[0], "parts": [row[1]]} for row in reversed(rows)]

    async def clear_history(self, session_id: str):
        """Clear history for a specific session."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM chat_history WHERE session_id = ?", (str(session_id),))
            await db.commit()
