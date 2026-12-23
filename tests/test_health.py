from types import SimpleNamespace

from fastapi.testclient import TestClient

from backend.main import app


class DummyStore:
    store = None

    def chunk_count(self):
        return 0


class DummyDocuments:
    documents = {}


def test_health_endpoint(monkeypatch):
    app.state.settings = SimpleNamespace(
        ollama_base_url="http://localhost:11434",
        ollama_model="llama3.1:8b",
    )
    app.state.vector_store = DummyStore()
    app.state.document_service = DummyDocuments()

    monkeypatch.setattr(
        "backend.api.health.check_ollama_health",
        lambda *args, **kwargs: (False, "Ollama server is unreachable"),
    )
    response = TestClient(app, raise_server_exceptions=False).get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["backend"] == "healthy"
    assert body["vector_database"]["chunk_count"] == 0
