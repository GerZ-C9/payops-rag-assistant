"""
rag_index.py
Minimal Retrieval-Augmented Generation index: chunk markdown docs, embed them,
and retrieve the top-k most relevant chunks for a query via cosine similarity.

Two embedding backends:
  - OpenAI embeddings (text-embedding-3-small) when OPENAI_API_KEY is set.
  - TF-IDF (scikit-learn) as a fully offline fallback, so the whole pipeline
    (chunk -> embed -> retrieve) is runnable and demoable without any API key.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class Chunk:
    text: str
    source: str
    chunk_id: int


def load_and_chunk(docs_dir: Path, max_chars: int = 600) -> list[Chunk]:
    """Splits each markdown file into paragraph-based chunks, merging short
    paragraphs together up to `max_chars` so chunks carry enough context."""
    chunks: list[Chunk] = []
    for path in sorted(docs_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]

        buffer = ""
        cid = 0
        for para in paragraphs:
            if len(buffer) + len(para) + 1 <= max_chars:
                buffer = f"{buffer}\n{para}".strip()
            else:
                if buffer:
                    chunks.append(Chunk(text=buffer, source=path.name, chunk_id=cid))
                    cid += 1
                buffer = para
        if buffer:
            chunks.append(Chunk(text=buffer, source=path.name, chunk_id=cid))
    return chunks


class RagIndex:
    """Holds chunks + their embeddings and answers similarity queries."""

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.backend = "openai" if os.environ.get("OPENAI_API_KEY") else "tfidf"
        self._vectorizer = None
        self._matrix = None
        self._build()

    def _build(self) -> None:
        texts = [c.text for c in self.chunks]
        if self.backend == "openai":
            self._matrix = np.array(self._embed_openai(texts))
        else:
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._vectorizer = TfidfVectorizer(stop_words="english")
            self._matrix = self._vectorizer.fit_transform(texts).toarray()

    def _embed_openai(self, texts: list[str]) -> list[list[float]]:
        from openai import OpenAI

        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        model = os.environ.get("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        resp = client.embeddings.create(model=model, input=texts)
        return [d.embedding for d in resp.data]

    def _embed_query(self, query: str) -> np.ndarray:
        if self.backend == "openai":
            return np.array(self._embed_openai([query])[0])
        return self._vectorizer.transform([query]).toarray()[0]

    @staticmethod
    def _cosine_sim(query_vec: np.ndarray, matrix: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(matrix, axis=1) * (np.linalg.norm(query_vec) + 1e-9)
        norms[norms == 0] = 1e-9
        return (matrix @ query_vec) / norms

    def search(self, query: str, k: int = 4) -> list[dict]:
        query_vec = self._embed_query(query)
        sims = self._cosine_sim(query_vec, self._matrix)
        top_idx = np.argsort(-sims)[:k]
        return [
            {
                "text": self.chunks[i].text,
                "source": self.chunks[i].source,
                "score": round(float(sims[i]), 4),
            }
            for i in top_idx
            if sims[i] > 0
        ]
