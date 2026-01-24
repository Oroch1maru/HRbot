import os
import redis.asyncio as redis

from services.database.user_session_service import close_user_session

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"

SESSION_PREFIX = os.getenv("SESSION_KEY_PREFIX", "session:")

def _extract_session_id(redis_key: str) -> str | None:
    if not redis_key.startswith(SESSION_PREFIX):
        return None
    return redis_key[len(SESSION_PREFIX):] or None

async def listen_expired_sessions() -> None:
    r = redis.from_url(REDIS_URL, decode_responses=True)

    pubsub = r.pubsub()
    await pubsub.psubscribe("__keyevent@0__:expired")

    print("Listening Redis expired events on %s", REDIS_URL)

    try:
        async for msg in pubsub.listen():
            if msg.get("type") != "pmessage":
                continue

            key = msg.get("data")
            if not isinstance(key, str):
                continue

            session_id = _extract_session_id(key)
            if not session_id:
                continue

            try:
                print("deleting session from db")
                close_user_session(session_id=session_id)
            except Exception:
                print("Failed to close session in DB for session_id=%s", session_id)

    finally:
        try:
            await pubsub.close()
        finally:
            await r.close()