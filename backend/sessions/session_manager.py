import uuid
import json
import time
from utils.redis_client import redis_client
from dotenv import load_dotenv
import os

load_dotenv()

# 30 minutes - sliding window (extends on each request)
# Roles from Microsoft token - changes apply after re-login
SESSION_TTL = int(os.getenv("SESSION_TTL", "1800"))
INACTIVITY_TIMEOUT = int(os.getenv("INACTIVITY_TIMEOUT", "1800"))
MAX_SESSION_DURATION = int(os.getenv("MAX_SESSION_DURATION", "86400"))  # 24 hours absolute max
STATE_TTL = 300  # 5 minutes for CSRF state tokens

class SessionManager:
    async def create_session(self, user_data: dict) -> str:
        """Create a new session with user data and activity tracking"""
        session_id = str(uuid.uuid4())
        key = f"session:{session_id}"
        
        # Add timestamps for activity tracking and absolute max duration
        current_time = time.time()
        user_data['last_activity'] = current_time
        user_data['session_created_at'] = current_time  # For absolute max duration check
        
        await redis_client.set(
            key,
            json.dumps(user_data),
            ex=SESSION_TTL
        )
        
        return session_id

    async def get_session(self, session_id: str):
        """Retrieve session data by session_id"""
        key = f"session:{session_id}"
        data = await redis_client.get(key)

        if not data:
            return None

        return json.loads(data)
    
    async def extend_session(self, session_id: str, user_data: dict):
        """
        Extend session TTL (sliding window)
        Called on each request to keep active users logged in
        """
        key = f"session:{session_id}"
        
        await redis_client.set(
            key,
            json.dumps(user_data),
            ex=SESSION_TTL  # Reset TTL to full duration
        )

    async def delete_session(self, session_id: str):
        """Delete a session"""
        key = f"session:{session_id}"
        deleted = await redis_client.delete(key)

        return deleted == 1
    
    async def store_state(self, state: str):
        """Store CSRF state token temporarily (5 min)"""
        key = f"state:{state}"
        await redis_client.set(key, "1", ex=STATE_TTL)
    
    async def validate_state(self, state: str) -> bool:
        """Validate and delete CSRF state token (one-time use)"""
        key = f"state:{state}"
        exists = await redis_client.exists(key)
        
        if exists:
            # Delete immediately after validation (one-time use)
            await redis_client.delete(key)
            return True
        
        return False


session_manager = SessionManager()
