"""FAISS vector store management."""

from pathlib import Path
from typing import Iterable

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import FAISS


class VectorStoreManager:
    """Maintains a validated, persistent FAISS store."""

    def __init__(self, index_path: Path, embeddings: Embeddings):
        self.index_path = index_path
        self.embeddings = embeddings
        self.store: FAISS | None = None
        self.index_path.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self) -> None:
        index_file = self.index_path / "index.faiss"
        if not index_file.exists():
            self.store = None
            return
        required = [index_file, self.index_path / "index.pkl"]
        if not all(path.is_file() for path in required):
            raise RuntimeError("The FAISS index is incomplete or unavailable.")
        try:
            self.store = FAISS.load_local(
                str(self.index_path),
                self.embeddings,
                allow_dangerous_deserialization=True,
            )
        except Exception as exc:
            raise RuntimeError("The FAISS index could not be safely loaded.") from exc

    def add_documents(self, documents: list[Document]) -> int:
        if not documents:
            return 0
        if self.store is None:
            self.store = FAISS.from_documents(documents, self.embeddings)
        else:
            self.store.add_documents(documents)
        self.store.save_local(str(self.index_path))
        return len(documents)

    def similarity_search_with_score(
        self,
        query: str,
        k: int,
    ) -> list[tuple[Document, float]]:
        if self.store is None:
            return []
        return self.store.similarity_search_with_score(query, k=k)

    def chunk_count(self) -> int:
        if self.store is None:
            return 0
        return len(self.store.docstore._dict)

    def document_chunk_count(self, document_id: str) -> int:
        if self.store is None:
            return 0
        return sum(
            1
            for document in self.store.docstore._dict.values()
            if document.metadata.get("document_id") == document_id
        )

    def delete_document(self, document_id: str) -> int:
        if self.store is None:
            return 0
        matching_ids = [
            vector_id
            for vector_id, document in self.store.docstore._dict.items()
            if document.metadata.get("document_id") == document_id
        ]
        if not matching_ids:
            return 0
        self.store.delete(ids=matching_ids)
        if self.chunk_count() == 0:
            self.store = None
            for path in (self.index_path / "index.faiss", self.index_path / "index.pkl"):
                if path.exists():
                    path.unlink()
        else:
            self.store.save_local(str(self.index_path))
        return len(matching_ids)
