"""Embedding model factory."""

from langchain_community.embeddings import HuggingFaceEmbeddings


def create_embeddings(model_name: str) -> HuggingFaceEmbeddings:
    try:
        return HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    except Exception as exc:
        raise RuntimeError(
            "Failed to load the embedding model. Verify the model name and network/cache."
        ) from exc
