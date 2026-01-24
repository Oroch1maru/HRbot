import asyncio
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sessions.middleware import session_middleware
from sessions.redis_listener import listen_expired_sessions

from routes.session import router as session_router
from routes.auth import router as auth_router
from routes.query import router as query_router
from routes.admin import router as admin_router
from database.init import init_db

load_dotenv()

# Initialize database tables on startup
# init_db()

app = FastAPI(
    title="HRBot API",
    description="HR ChatBot with RAG and Microsoft Entra ID Authentication",
    version="1.0.0"
)

app.middleware("http")(session_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(session_router)
app.include_router(query_router)
app.include_router(admin_router)

_listener_task: asyncio.Task | None = None

@app.on_event("startup")
async def on_startup():
    init_db()

    global _listener_task
    _listener_task = asyncio.create_task(listen_expired_sessions())


@app.on_event("shutdown")
async def on_shutdown():
    global _listener_task
    if _listener_task:
        _listener_task.cancel()
        try:
            await _listener_task
        except asyncio.CancelledError:
            pass


@app.get("/")
async def root():
    return {
        "message": "HRBot API is running",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/auth/login, /auth/callback, /auth/logout",
            "session": "/api/me, /api/session/check",
            "admin": "/api/admin/stats, /api/admin/files, /api/admin/upload",
            "query": "/api/query"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=3000,
        reload=True
    )
