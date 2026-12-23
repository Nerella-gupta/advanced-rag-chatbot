"""Chat endpoints."""

from fastapi import APIRouter, HTTPException, Request

from backend.schemas.chat import ChatRequest, ChatResponse


router = APIRouter(prefix="/api/v1", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request):
    try:
        return request.app.state.chat_service.chat(
            payload.question.strip(),
            payload.session_id,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Answer generation failed.",
        ) from exc


@router.delete("/sessions/{session_id}")
async def reset_session(session_id: str, request: Request):
    request.app.state.chat_service.reset_session(session_id)
    return {"success": True, "message": "Conversation reset successfully."}
