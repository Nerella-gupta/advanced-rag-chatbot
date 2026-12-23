"""Document upload and deletion endpoints."""

from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status

from backend.schemas.document import (
    DocumentInfo,
    DocumentListResponse,
    DocumentUploadResponse,
)
from backend.utils.file_validation import validate_pdf_filename, validate_pdf_mime


router = APIRouter(prefix="/api/v1/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(request: Request, file: UploadFile = File(...)):
    if not validate_pdf_filename(file.filename or ""):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    if not validate_pdf_mime(file.filename or "", file.content_type):
        raise HTTPException(status_code=400, detail="Invalid PDF MIME type.")

    content = await file.read()
    settings = request.app.state.settings
    if len(content) > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the {settings.max_file_size_mb} MB limit.",
        )
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")

    try:
        document = request.app.state.document_service.process_upload(
            file.filename or "document.pdf",
            content,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Document processing failed.",
        ) from exc
    return DocumentUploadResponse(
        success=True,
        message="Document uploaded and indexed successfully.",
        document=document,
    )


@router.get("", response_model=DocumentListResponse)
async def list_documents(request: Request):
    documents = request.app.state.document_service.list_documents()
    return DocumentListResponse(success=True, documents=documents)


@router.delete("/{document_id}")
async def delete_document(document_id: str, request: Request):
    deleted = request.app.state.document_service.delete_document(document_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"success": True, "message": "Document deleted successfully."}
