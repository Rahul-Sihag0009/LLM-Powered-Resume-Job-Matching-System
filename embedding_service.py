from __future__ import annotations

from functools import lru_cache
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from app.utils.config import get_settings


class EmbeddingService:
    """
    Abstraction over different embedding backends.

    Currently supports SentenceTransformers and is structured to support
    OpenAI embeddings if desired.
    """

    def __init__(self):
        self.settings = get_settings()
        self.backend = self.settings.embedding_backend
        self.model_name = self.settings.embedding_model_name
        self._st_model: SentenceTransformer | None = None

    def _get_st_model(self) -> SentenceTransformer:
        if self._st_model is None:
            self._st_model = SentenceTransformer(self.model_name)
        return self._st_model

    def embed_documents(self, texts: List[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 384), dtype="float32")
        if self.backend == "sentence_transformers":
            model = self._get_st_model()
            vecs = model.encode(texts, normalize_embeddings=False)
            return np.array(vecs, dtype="float32")
        raise ValueError(f"Unsupported embedding backend: {self.backend}")

    def embed_document(self, text: str) -> np.ndarray:
        return self.embed_documents([text])[0]

    @property
    def embedding_model_version(self) -> str:
        return self.model_name


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()


