from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChunkIn(BaseModel):
    text: str
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocumentIn(BaseModel):
    name: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IngestRequest(BaseModel):
    document: DocumentIn
    chunks: List[ChunkIn]
