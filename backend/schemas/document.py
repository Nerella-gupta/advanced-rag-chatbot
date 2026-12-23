"""Document API models."""

from pydantic import BaseModel, Field


class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    size_bytes: int
    chunk_count: int
    indexed: bool
    sha256: str


class DocumentUploadResponse(BaseModel):
    success: bool
    message: str
    document: DocumentInfo


class DocumentListResponse(BaseModel):
    success: bool
    documents: list[DocumentInfo]
