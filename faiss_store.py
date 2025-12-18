from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import faiss
import numpy as np


@dataclass
class IndexedVector:
    id: int
    vector: np.ndarray


class InMemoryFaissStore:
    """
    Very small in-memory FAISS store for demo and local development.

    In production this could be backed by persisted index files and sharding.
    """

    def __init__(self, dim: int):
        self.dim = dim
        self.index = faiss.IndexFlatIP(dim)  # cosine similarity via normalized vectors
        self.id_map: List[int] = []

    @staticmethod
    def _normalize(vecs: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-10
        return vecs / norms

    def add(self, ids: List[int], vectors: np.ndarray) -> None:
        if vectors.ndim == 1:
            vectors = vectors.reshape(1, -1)
        vectors = self._normalize(vectors.astype("float32"))
        self.index.add(vectors)
        self.id_map.extend(ids)

    def search(self, query: np.ndarray, top_k: int) -> List[Tuple[int, float]]:
        if query.ndim == 1:
            query = query.reshape(1, -1)
        query = self._normalize(query.astype("float32"))
        scores, idxs = self.index.search(query, top_k)
        results: List[Tuple[int, float]] = []
        for i, score in zip(idxs[0], scores[0]):
            if i == -1:
                continue
            results.append((self.id_map[i], float(score)))
        return results


