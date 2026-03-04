import aiosqlite
import os

DB_PATH = os.getenv("DB_PATH", "./supportlens.db")


async def get_db():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS traces (
                id TEXT PRIMARY KEY,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                category TEXT NOT NULL CHECK(category IN (
                    'Billing', 'Refund', 'Account Access', 'Cancellation', 'General Inquiry'
                )),
                timestamp TEXT NOT NULL,
                response_time_ms INTEGER NOT NULL
            )
        """)
        await db.commit()
