"""Document ingestion and catalog management."""

import hashlib
import json
import shutil
import uuid
from pathlib import Path

from backend.config import Settings
from backend.rag.document_loader import load_pdf
from backend.rag.text_splitter import split_documents
from backend.rag.vector_store import VectorStoreManager
from backend.schemas.document import DocumentInfo
from backend.utils.file_validation import safe_filename


class DocumentService:
    def __init__(self, settings: Settings, store: VectorStoreManager):
        self.settings = settings
        self.store = store
        self.settings.upload_path.mkdir(parents=True, exist_ok=True)
        self.catalog_path = self.settings.upload_path / "catalog.json"
        self.documents: dict[str, dict] = self._load_catalog()

    def _load_catalog(self) -> dict[str, dict]:
        if not self.catalog_path.exists():
            return {}
        try:
            data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}

    def _save_catalog(self) -> None:
        self.catalog_path.write_text(
            json.dumps(self.documents, indent=2),
            encoding="utf-8",
        )

    def find_duplicate(self, sha256: str) -> dict | None:
        for document in self.documents.values():
            if document.get("sha256") == sha256:
                return document
        return None

    def process_upload(
        self,
        upload_filename: str,
        content: bytes,
    ) -> DocumentInfo:
        sha256 = hashlib.sha256(content).hexdigest()
        duplicate = self.find_duplicate(sha256)
        if duplicate:
            return DocumentInfo(**duplicate)

        document_id = str(uuid.uuid4())
        filename = safe_filename(upload_filename)
        stored_path = self.settings.upload_path / f"{document_id}_{filename}"
        stored_path.write_bytes(content)

        try:
            pages = load_pdf(stored_path, filename, document_id)
            chunks = split_documents(
                pages,
                self.settings.chunk_size,
                self.settings.chunk_overlap,
            )
            chunk_count = self.store.add_documents(chunks)
        except Exception:
            if stored_path.exists():
                stored_path.unlink()
            raise

        record = {
            "document_id": document_id,
            "filename": filename,
            "size_bytes": len(content),
            "chunk_count": chunk_count,
            "indexed": True,
            "sha256": sha256,
        }
        self.documents[document_id] = record
        self._save_catalog()
        return DocumentInfo(**record)

    def list_documents(self) -> list[DocumentInfo]:
        return [DocumentInfo(**record) for record in self.documents.values()]

    def delete_document(self, document_id: str) -> bool:
        record = self.documents.pop(document_id, None)
        if record is None:
            return False
        self.store.delete_document(document_id)
        for path in self.settings.upload_path.glob(f"{document_id}_*"):
            if path.is_file():
                path.unlink()
        self._save_catalog()
        return True
