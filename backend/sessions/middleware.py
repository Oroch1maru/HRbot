from fastapi import Request
from sessions.session_manager import session_manager

async def session_middleware(request: Request, call_next):
    session_id=request.cookies.get('session_id')
    if session_id:
        session_data = await session_manager.get_session(session_id)
        request.state.user = session_data
    else:
        request.state.user=None
    return await call_next(request)