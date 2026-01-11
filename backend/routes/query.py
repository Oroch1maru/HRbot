# from fastapi import APIRouter, Request, HTTPException
# from pydantic import BaseModel

# from services.query_service import handle_query

# router = APIRouter(prefix="/api/query", tags=["query"])

# class QueryRequest(BaseModel):
#     text: str

# @router.post("/")
# async def query(request: Request, body: QueryRequest):
#     if not getattr(request.state, "user", None):
#         raise HTTPException(401, "Not authenticated")
#     return await handle_query(user=request.state.user, text=body.text)
