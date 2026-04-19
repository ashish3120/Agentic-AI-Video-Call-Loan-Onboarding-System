"""
Database module - MongoDB Atlas connection and session operations.
"""

import os
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

MONGODB_URI = os.getenv("MONGODB_URI")

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Initialize MongoDB connection."""
    global client, db
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client.get_database("agentic")
    # Verify connection
    await client.admin.command("ping")
    print("[OK] Connected to MongoDB Atlas")


async def close_db():
    """Close MongoDB connection."""
    global client
    if client:
        client.close()
        print("[OK] MongoDB connection closed")


async def save_session(session_data: dict) -> str:
    """Save a loan onboarding session to the database."""
    session_data["timestamp"] = datetime.now(timezone.utc).isoformat()
    result = await db["sessions"].insert_one(session_data)
    return str(result.inserted_id)


async def get_session(session_id: str) -> dict:
    """Retrieve a session by its ID."""
    from bson import ObjectId
    session = await db["sessions"].find_one({"_id": ObjectId(session_id)})
    if session:
        session["_id"] = str(session["_id"])
    return session


async def get_all_sessions(limit: int = 50) -> list:
    """Retrieve recent sessions."""
    cursor = db["sessions"].find().sort("timestamp", -1).limit(limit)
    sessions = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        sessions.append(doc)
    return sessions
