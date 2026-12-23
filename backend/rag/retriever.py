"""Relevant-context retrieval."""

from langchain_core.documents import Document

from backend.rag.vector_store import VectorStoreManager


def retrieve_documents(
    store: VectorStoreManager,
    query: str,
    top_k: int,
    minimum_score: float,
) -> list[Document]:
    results = store.similarity_search_with_score(query, top_k)
    relevant: list[Document] = []
    for document, distance in results:
        distance_squared = float(distance) ** 2
        similarity = 1.0 - min(distance_squared / 2.0, 1.0)
        if similarity >= minimum_score:
            relevant.append(document)
    return relevant
