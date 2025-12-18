from __future__ import annotations

from functools import lru_cache

from app.services.embedding_service import get_embedding_service
from app.utils.faiss_store import InMemoryFaissStore


@lru_cache(maxsize=1)
def get_resume_index() -> InMemoryFaissStore:
    emb = get_embedding_service()
    dim = emb.embed_document("dimension probe").shape[0]
    return InMemoryFaissStore(dim=dim)


@lru_cache(maxsize=1)
def get_job_index() -> InMemoryFaissStore:
    emb = get_embedding_service()
    dim = emb.embed_document("dimension probe").shape[0]
    return InMemoryFaissStore(dim=dim)


