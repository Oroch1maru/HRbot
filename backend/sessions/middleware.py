from fastapi import Request
import time

from sessions.session_manager import session_manager
from services.database.user_session_service import close_user_session

async def session_middleware(request: Request, call_next):
    """
    Session middleware with:
    - Sliding window (extends TTL on each request)
    - Inactivity timeout (30 min)
    - Absolute maximum duration (24 hours)
    """
    session_id = request.cookies.get('session_id')
    
    if session_id:
        session_data = await session_manager.get_session(session_id)
        if session_data:
            current_time = time.time()
            last_activity = session_data.get('last_activity', 0)
            session_created_at = session_data.get('session_created_at', current_time)
            
            # Import timeouts
            from sessions.session_manager import INACTIVITY_TIMEOUT, MAX_SESSION_DURATION
            
            # Check 1: Inactivity timeout
            inactivity_period = current_time - last_activity
            if inactivity_period > INACTIVITY_TIMEOUT:
                # User inactive too long - invalidate session
                await _invalidate_session(request, session_id)
            # Check 2: Absolute maximum duration (24 hours)
            elif (current_time - session_created_at) > MAX_SESSION_DURATION:
                # Session too old - force logout even if active
                await _invalidate_session(request, session_id)
            else:
                # Session valid - update activity and extend TTL (sliding window)
                session_data['last_activity'] = current_time
                await session_manager.extend_session(session_id, session_data)
                request.state.user = session_data
        else:
            request.state.user = None
    else:
        request.state.user = None
    
    return await call_next(request)


async def _invalidate_session(request: Request, session_id: str) -> None:
    await session_manager.delete_session(session_id)
    request.state.user = None
    close_user_session(session_id=session_id)
