import os
import sqlite3


class MemoryStore:
    def __init__(self, db_path="data/memory.db"):
        # Ensure the data/ folder exists before creating the database file
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        self.conn = sqlite3.connect(db_path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def save(self, role: str, content: str):
        """Saves a single message ('user' or 'assistant') to the database."""
        self.conn.execute(
            "INSERT INTO history (role, content) VALUES (?, ?)",
            (role, content),
        )
        self.conn.commit()

    def get_recent(self, limit=10) -> list:
        """Returns the most recent messages in chronological (oldest-to-newest) order."""
        rows = self.conn.execute(
            "SELECT role, content FROM history ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        # Reverse so the LLM reads the conversation from oldest to newest
        return list(reversed(rows))

    def clear(self):
        """Wipes all saved conversation history."""
        self.conn.execute("DELETE FROM history")
        self.conn.commit()


# Standalone test block
if __name__ == "__main__":
    mem = MemoryStore()
    mem.save("user", "Testing memory storage.")
    mem.save("assistant", "Memory systems verified and operational.")
    print("Saved messages:", mem.get_recent())
    mem.clear()  # Clean up the test messages so we start fresh
    print("After cleanup:", mem.get_recent())