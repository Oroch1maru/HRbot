from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/api", tags=["session"])

@router.get("/me")
async def get_me(request: Request):
    if not request.state.user:
        raise HTTPException(401, "Not authenticated")
    return request.state.user

@router.get("/session/check")
async def check_session(request: Request):
    return {
        "authenticated": request.state.user is not None,
        "user": request.state.user
    }
