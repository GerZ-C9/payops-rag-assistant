# PayOps RAG Assistant

A small **Retrieval-Augmented Generation (RAG)** service: ask natural-language
questions over a set of internal-style payment operations and pricing
documents, and get grounded, source-cited answers — built with **FastAPI**
and a lightweight **React** frontend (CDN, no build step).

## Why this project

This is a companion project to [InsightPulse AI](../insightpulse-ai), built
to close a specific gap: showing hands-on RAG / AI-driven-approach work, not
just statistical modeling. The knowledge base (`backend/data/docs/`) is
written to mirror the kind of internal documentation a payments operations /
pricing team actually works with: an anomaly response playbook, a pricing
policy doc, and an incident escalation matrix — directly connected to the
anomaly detection and pricing work in my experience (Visa, NielsenIQ).

Pipeline:
1. **Chunk** — markdown docs are split into paragraph-based chunks (~600
   chars) that preserve enough context per chunk.
2. **Embed** — each chunk is embedded with OpenAI's `text-embedding-3-small`
   (or TF-IDF via scikit-learn when no API key is set, so the app is fully
   runnable offline).
3. **Retrieve** — cosine similarity search returns the top-k most relevant
   chunks for a question.
4. **Generate** — the chunks are passed to an LLM with a prompt that forces
   it to answer only from the provided context and cite the source file
   (basic hallucination guardrail). Falls back to an extractive answer
   (top chunk + sources) when no API key is set.

## Stack

- **Backend:** FastAPI, numpy, scikit-learn (TF-IDF fallback), OpenAI SDK
  (embeddings + chat completions)
- **Frontend:** React 18 (UMD via CDN) + Babel standalone, single HTML file
- **Retrieval:** in-memory cosine similarity (no external vector DB —
  intentionally simple/explainable for a portfolio project at this scale)

## Running locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# optional: enable real OpenAI embeddings + LLM answers
cp .env.example .env   # then paste your OPENAI_API_KEY

python -m uvicorn backend.main:app --reload --app-dir .
```

Open http://127.0.0.1:8000 and try one of the sample questions (e.g. "What's
the SLA for a Sev-1 anomaly?") or type your own.

## API

- `GET  /api/health` — status, active backend (`openai` or `tfidf`), doc list
- `GET  /api/documents` — chunk count per source document
- `POST /api/ask` — `{"question": "...", "k": 4}` → grounded answer + cited
  source chunks

## Possible next steps

- Swap the in-memory cosine search for a real vector DB (pgvector, Qdrant)
  once the doc set grows beyond a few dozen files
- Add conversation memory / multi-turn follow-up questions
- Add an evaluation set (question → expected source) to track retrieval
  quality as the knowledge base grows
- Deploy alongside InsightPulse AI behind a shared FastAPI gateway
