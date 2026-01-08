from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RetrieveRequest(BaseModel):
    query_embedding: List[float]
    top_k: int = 5
    doc_id: Optional[int] = None  # search for 1 document
    metadata_filter: Dict[str, Any] = Field(default_factory=dict)  # filter for metadata format


class RetrievedChunk(BaseModel):
    id: int
    doc_id: Optional[int]
    text: str
    metadata: Dict[str, Any]
    score: float  # similarity score


class RetrieveResponse(BaseModel):
    results: List[RetrievedChunk]
