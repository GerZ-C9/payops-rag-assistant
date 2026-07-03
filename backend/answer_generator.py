"""
answer_generator.py
Turns a user question + retrieved chunks into a grounded answer.

With OPENAI_API_KEY set: calls the Chat Completions API with the retrieved
chunks as context and instructs it to cite sources and say "I don't know"
when the context doesn't cover the question (basic hallucination guardrail).

Without a key: falls back to an extractive "offline" answer built directly
from the top retrieved chunk, so the whole RAG loop (retrieve -> answer) is
demoable without any external API.
"""
from __future__ import annotations

import os

SYSTEM_PROMPT = """You are an internal assistant for a payments operations \
and pricing team. Answer ONLY using the provided context chunks. Every claim \
must be traceable to a chunk. Cite the source file for each key fact in \
parentheses, e.g. (source: pricing_policy.md). If the context does not \
contain the answer, say so explicitly instead of guessing. Be concise."""


def _mock_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return (
            "No relevant context was found for this question in the offline "
            "(no OPENAI_API_KEY) mode. Try rephrasing, or set an API key for "
            "full LLM-based answers."
        )
    top = chunks[0]
    other_sources = sorted({c["source"] for c in chunks[1:]})
    extra = f" Related context also found in: {', '.join(other_sources)}." if other_sources else ""
    return (
        f"[Offline mode — no OPENAI_API_KEY set, showing the most relevant "
        f"retrieved chunk instead of an LLM-generated answer]\n\n"
        f"{top['text']}\n\n(source: {top['source']}, similarity={top['score']})."
        f"{extra}"
    )


def generate_answer(question: str, chunks: list[dict]) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return _mock_answer(question, chunks)

    try:
        from openai import OpenAI

        context = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in chunks)
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
            temperature=0.1,
        )
        return response.choices[0].message.content
    except Exception as exc:  # noqa: BLE001
        return f"LLM call failed ({exc}). Offline fallback:\n\n" + _mock_answer(question, chunks)
