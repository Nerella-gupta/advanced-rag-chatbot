"""Health and metrics endpoints."""

from fastapi import APIRouter, Request

from backend.rag.llm import check_ollama_health


router = APIRouter(prefix="/api/v1", tags=["operations"])


@router.get("/health")
async def health(request: Request):
    settings = request.app.state.settings
    ollama_available, ollama_status = check_ollama_health(
        settings.ollama_base_url,
        timeout=3.0,
    )
    store = request.app.state.vector_store
    documents = request.app.state.document_service.documents
    return {
        "success": True,
        "status": "healthy" if ollama_available else "degraded",
        "backend": "healthy",
        "llm": {
            "available": ollama_available,
            "status": ollama_status,
            "model": settings.ollama_model,
        },
        "vector_database": {
            "available": True,
            "status": "initialized" if store.store is not None else "empty",
            "chunk_count": store.chunk_count(),
        },
        "document_count": len(documents),
    }


@router.get("/metrics")
async def metrics(request: Request):
    store = request.app.state.vector_store
    chat_service = request.app.state.chat_service
    documents = request.app.state.document_service.documents
    return {
        "success": True,
        "document_count": len(documents),
        "chunk_count": store.chunk_count(),
        "retrieval_latency_ms": round(chat_service.last_retrieval_latency_ms, 2),
        "active_sessions": len(chat_service.sessions),
    }
