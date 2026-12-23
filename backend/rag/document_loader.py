"""PDF loading and page extraction."""

from pathlib import Path

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader

from backend.utils.logger import get_logger


logger = get_logger(__name__)


def load_pdf(path: Path, filename: str, document_id: str) -> list[Document]:
    loader = PyPDFLoader(str(path))
    try:
        pages = loader.load()
    except Exception as exc:
        raise ValueError("The PDF is corrupted or could not be read.") from exc

    documents: list[Document] = []
    for page_number, page in enumerate(pages, start=1):
        text = " ".join(page.page_content.split())
        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "document_id": document_id,
                        "filename": filename,
                        "page_number": page_number,
                    },
                )
            )
    if not documents:
        raise ValueError("The PDF contains no readable text.")
    logger.info("Loaded %s pages from %s", len(documents), filename)
    return documents
