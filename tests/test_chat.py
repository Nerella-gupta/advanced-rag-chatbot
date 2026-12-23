from langchain_core.documents import Document

from backend.config import Settings
from backend.rag.retriever import retrieve_documents
from backend.services.chat_service import ChatService


class DummyStore:
    def similarity_search_with_score(self, query, k):
        if query == "known":
            return [
                (
                    Document(
                        page_content="Supported fact",
                        metadata={"filename": "facts.pdf", "page_number": 3},
                    ),
                    0.1,
                )
            ]
        return []


class DummyLLM:
    def invoke(self, messages):
        class Response:
            content = "Supported fact."

        return Response()


def test_chat_history_is_maintained():
    settings = Settings(top_k=4, min_relevance_score=0.25)
    service = ChatService(settings, DummyStore(), DummyLLM())
    first = service.chat("known", "session-1")
    second = service.chat("follow up", "session-1")
    assert first.session_id == "session-1"
    assert len(service.sessions["session-1"]) == 2
    assert second.answer
    service.reset_session("session-1")
    assert "session-1" not in service.sessions


def test_retrieval_filters_irrelevant_results():
    store = DummyStore()
    documents = retrieve_documents(store, "known", top_k=4, minimum_score=0.25)
    assert len(documents) == 1
