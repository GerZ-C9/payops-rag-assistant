"""
main.py — PayOps RAG Assistant
FastAPI backend implementing a small Retrieval-Augmented Generation pipeline
over internal-style payment operations / pricing documents: chunk -> embed ->
retrieve -> generate a grounded, cited answer.

Run with:
    uvicorn backend.main:app --reload --app-dir .
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .rag_index import RagIndex, load_and_chunk
from .answer_generator import generate_answer

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "backend" / "data" / "docs"
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title="PayOps RAG Assistant", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

_chunks = load_and_chunk(DOCS_DIR)
_index = RagIndex(_chunks)


class AskRequest(BaseModel):
    question: str
    k: int = 4


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "backend": _index.backend,
        "documents": sorted({c.source for c in _chunks}),
        "chunk_count": len(_chunks),
    }


@app.get("/api/documents")
def documents() -> dict:
    by_doc: dict[str, int] = {}
    for c in _chunks:
        by_doc[c.source] = by_doc.get(c.source, 0) + 1
    return {"documents": by_doc}


@app.post("/api/ask")
def ask(req: AskRequest) -> dict:
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    retrieved = _index.search(req.question, k=req.k)
    answer = generate_answer(req.question, retrieved)
    return {"question": req.question, "answer": answer, "sources": retrieved, "backend": _index.backend}


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
