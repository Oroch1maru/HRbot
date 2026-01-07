import uuid
import json
from utils.redis_client import redis_client
from dotenv import load_dotenv
import os

load_dotenv()

SESSION_TTL = int(os.getenv("SESSION_TTL", "3600"))

class SessionManager:
    async def create_session(self, user_data: dict) -> str:
        print(f"[SESSION_MANAGER] Check:{user_data}")
        session_id = str(uuid.uuid4())
        key = f"session:{session_id}"
        print("[SESSION_MANAGER]", redis_client, type(redis_client))
        await redis_client.set(
            key,
            json.dumps(user_data),
            ex=SESSION_TTL
        )
        print("[SESSION_MANAGER] True")
        return session_id

    async def get_session(self, session_id: str):
        key = f"session:{session_id}"
        data = await redis_client.get(key)

        if not data:
            return None

        return json.loads(data)

    async def delete_session(self, session_id: str):
        key = f"session:{session_id}"
        deleted = await redis_client.delete(key)

        return deleted == 1


session_manager = SessionManager()
