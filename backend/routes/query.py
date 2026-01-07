from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel

from controllers.query_controller import handle_query

router = APIRouter(prefix="/query", tags=["query"])

class QueryRequest(BaseModel):
    text: str

@router.post("/")
async def query(request: Request, body: QueryRequest):
    if not getattr(request.state, "user", None):
        raise HTTPException(401, "Not authenticated")
    return await handle_query(user=request.state.user, text=body.text)
