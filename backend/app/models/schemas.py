from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class DocumentStatus(str, Enum):
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class DocumentInfo(BaseModel):
    doc_id: str
    filename: str
    status: DocumentStatus
    num_chunks: int = 0
    num_pages: int = 0
    num_tables: int = 0
    created_at: str = ""


class QueryRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    doc_id: Optional[str] = None


class ReasoningStep(BaseModel):
    step: str
    detail: str
    duration_ms: float = 0


class SourceChunk(BaseModel):
    text: str
    page: int
    chunk_type: str
    relevance_score: float
    doc_id: str
    filename: str


class QueryResponse(BaseModel):
    query_id: str
    original_query: str
    rephrased_query: Optional[str] = None
    answer: str
    confidence: float
    sources: list[SourceChunk]
    reasoning_steps: list[ReasoningStep]
    from_cache: bool = False


class CacheEntry(BaseModel):
    query_id: str
    query: str
    answer: str
    confidence: float
    hit_count: int = 1
    created_at: str
    feedback_score: Optional[float] = None


class FeedbackRequest(BaseModel):
    query_id: str
    score: float = Field(ge=0, le=1)
    comment: Optional[str] = None
