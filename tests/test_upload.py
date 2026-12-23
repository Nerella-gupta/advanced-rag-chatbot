from backend.config import Settings
from backend.services.document_service import DocumentService
from backend.utils.file_validation import (
    safe_filename,
    validate_pdf_filename,
    validate_pdf_mime,
)


class DummyStore:
    def add_documents(self, documents):
        return len(documents)

    def delete_document(self, document_id):
        return 0


def test_pdf_validation():
    assert validate_pdf_filename("report.pdf")
    assert validate_pdf_mime("report.pdf", "application/pdf")
    assert not validate_pdf_filename("report.exe")
    assert safe_filename("../../report.pdf") == "report.pdf"


def test_duplicate_upload_prevention(monkeypatch, tmp_path):
    settings = Settings(
        upload_dir=str(tmp_path),
        faiss_index_path=str(tmp_path / "index"),
    )
    service = DocumentService(settings, DummyStore())
    monkeypatch.setattr(
        "backend.services.document_service.load_pdf",
        lambda path, filename, document_id: [],
    )

    # The duplicate check is verified independently of PDF parsing.
    content = b"%PDF-1.4 test"
    service.documents["doc-1"] = {
        "document_id": "doc-1",
        "filename": "existing.pdf",
        "size_bytes": len(content),
        "chunk_count": 1,
        "indexed": True,
        "sha256": "duplicate",
    }
    service._save_catalog()
    assert service.find_duplicate("duplicate")["document_id"] == "doc-1"
