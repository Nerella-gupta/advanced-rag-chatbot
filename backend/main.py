"""FastAPI application factory."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.chat import router as chat_router
from backend.api.health import router as health_router
from backend.api.upload import router as upload_router
from backend.config import get_settings
from backend.rag.embeddings import create_embeddings
from backend.rag.llm import create_llm
from backend.rag.vector_store import VectorStoreManager
from backend.services.chat_service import ChatService
from backend.services.document_service import DocumentService
from backend.utils.logger import get_logger


logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.settings = settings
    app.state.embedding_error = None
    try:
        embeddings = create_embeddings(settings.embedding_model)
    except Exception as exc:
        logger.error("Embedding model could not be initialized")
        app.state.embedding_error = str(exc)
        embeddings = None

    if embeddings is None:
        class EmptyStore:
            store = None

            def chunk_count(self):
                return 0

            def similarity_search_with_score(self, query, k):
                return []

            def add_documents(self, documents):
                raise RuntimeError("Embedding model is unavailable.")

            def delete_document(self, document_id):
                return 0

            def document_chunk_count(self, document_id):
                return 0

        store = EmptyStore()
    else:
        store = VectorStoreManager(settings.index_path, embeddings)

    llm = create_llm(
        settings.ollama_base_url,
        settings.ollama_model,
        settings.ollama_temperature,
        settings.ollama_timeout,
    )
    app.state.vector_store = store
    app.state.document_service = DocumentService(settings, store)
    app.state.chat_service = ChatService(settings, store, llm)
    logger.info("Advanced RAG Chatbot initialized")
    yield


app = FastAPI(
    title="Advanced RAG Chatbot",
    description="Grounded PDF question-answering API",
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(health_router)
