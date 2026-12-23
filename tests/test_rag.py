from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from backend.rag.rag_pipeline import generate_answer, unique_sources
from backend.rag.text_splitter import split_documents
from backend.rag.vector_store import VectorStoreManager


class FakeEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [[float(len(text)), 1.0] for text in texts]

    def embed_query(self, text):
        return [float(len(text)), 1.0]


class FakeLLM:
    def invoke(self, messages):
        class Response:
            content = (
                "The test document states that RAG combines retrieval and generation. "
                "[Source: guide.pdf, Page: 2]"
            )

        return Response()


def test_text_chunking_preserves_metadata():
    source = Document(
        page_content="A" * 1200,
        metadata={"filename": "guide.pdf", "page_number": 2, "document_id": "doc-1"},
    )
    chunks = split_documents([source], chunk_size=500, chunk_overlap=50)
    assert len(chunks) >= 2
    assert all(chunk.metadata["filename"] == "guide.pdf" for chunk in chunks)
    assert all(chunk.metadata["page_number"] == 2 for chunk in chunks)
    assert all("chunk_index" in chunk.metadata for chunk in chunks)


def test_faiss_store_add_search_and_delete(tmp_path):
    store = VectorStoreManager(tmp_path, FakeEmbeddings())
    document = Document(
        page_content="Retrieval augmented generation",
        metadata={"filename": "guide.pdf", "page_number": 2, "document_id": "doc-1"},
    )
    assert store.add_documents([document]) == 1
    assert store.chunk_count() == 1
    assert store.document_chunk_count("doc-1") == 1

    results = store.similarity_search_with_score("retrieval", k=1)
    assert results
    assert results[0][0].metadata["filename"] == "guide.pdf"
    assert store.delete_document("doc-1") == 1
    assert store.chunk_count() == 0


def test_source_metadata_deduplicates_pages():
    documents = [
        Document(
            page_content="First snippet",
            metadata={"filename": "guide.pdf", "page_number": 2},
        ),
        Document(
            page_content="Repeated source",
            metadata={"filename": "guide.pdf", "page_number": 2},
        ),
        Document(
            page_content="Second source",
            metadata={"filename": "notes.pdf", "page_number": 4},
        ),
    ]
    sources = unique_sources(documents)
    assert [(source.filename, source.page_number) for source in sources] == [
        ("guide.pdf", 2),
        ("notes.pdf", 4),
    ]


def test_rag_answer_generation_and_missing_context():
    document = Document(
        page_content="RAG combines retrieval and generation.",
        metadata={"filename": "guide.pdf", "page_number": 2},
    )
    answer, sources = generate_answer(
        FakeLLM(),
        "What does RAG do?",
        [document],
        [],
    )
    assert "RAG" in answer
    assert len(sources) == 1

    answer, sources = generate_answer(FakeLLM(), "Unknown question", [], [])
    assert "do not contain sufficient information" in answer
    assert sources == []
