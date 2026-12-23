"""Chat API models."""

from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    filename: str
    page_number: int
    snippet: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(default="default", min_length=1, max_length=128)


class ChatResponse(BaseModel):
    success: bool
    answer: str
    sources: list[SourceCitation]
    session_id: str
