"""Chat session and RAG orchestration."""

import time

from langchain_core.language_models.chat_models import BaseChatModel

from backend.config import Settings
from backend.rag.rag_pipeline import generate_answer
from backend.rag.retriever import retrieve_documents
from backend.rag.vector_store import VectorStoreManager
from backend.schemas.chat import ChatResponse


class ChatService:
    def __init__(
        self,
        settings: Settings,
        store: VectorStoreManager,
        llm: BaseChatModel,
    ):
        self.settings = settings
        self.store = store
        self.llm = llm
        self.sessions: dict[str, list[tuple[str, str]]] = {}
        self.last_retrieval_latency_ms = 0.0

    def chat(self, question: str, session_id: str) -> ChatResponse:
        start = time.perf_counter()
        documents = retrieve_documents(
            self.store,
            question,
            self.settings.top_k,
            self.settings.min_relevance_score,
        )
        self.last_retrieval_latency_ms = (time.perf_counter() - start) * 1000

        history = self.sessions.setdefault(session_id, [])
        answer, sources = generate_answer(self.llm, question, documents, history)
        history.append((question, answer))
        if len(history) > 20:
            del history[:-20]
        return ChatResponse(
            success=True,
            answer=answer,
            sources=sources,
            session_id=session_id,
        )

    def reset_session(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)
