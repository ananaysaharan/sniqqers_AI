"""Embedding generation and semantic search via ChromaDB."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import chromadb
from chromadb.utils import embedding_functions

from career_os.config import get_settings

_client: chromadb.ClientAPI | None = None
_collection = None

COLLECTION_NAME = "career_os_memory"


def _get_collection():
    global _client, _collection
    if _collection is None:
        settings = get_settings()
        persist_dir = settings.DB_PATH.parent / "chroma"
        persist_dir.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(persist_dir))
        ef = embedding_functions.DefaultEmbeddingFunction()
        _collection = _client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=ef,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def add_to_memory(doc_id: str, text: str, metadata: dict | None = None) -> None:
    """Add or update a document in the vector store."""
    col = _get_collection()
    col.upsert(
        ids=[doc_id],
        documents=[text],
        metadatas=[metadata or {}],
    )


def search_memory(query: str, n_results: int = 5) -> list[dict[str, Any]]:
    """Semantic search — returns list of {id, text, metadata, distance}."""
    col = _get_collection()
    results = col.query(query_texts=[query], n_results=n_results)
    items = []
    for i, doc_id in enumerate(results["ids"][0]):
        items.append(
            {
                "id": doc_id,
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            }
        )
    return items
