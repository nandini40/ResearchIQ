import io
import os
import dspy
import faiss
import numpy as np
import pypdf
from django.conf import settings

_embed_model = None
_dspy_ready = False


def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        from sentence_transformers import SentenceTransformer
        _embed_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embed_model


def _ensure_dspy():
    global _dspy_ready
    if not _dspy_ready:
        api_key = getattr(settings, "GEMINI_API_KEY", "") or os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        lm = dspy.LM(model="gemini/gemini-3.8-flash", api_key=api_key)
        dspy.configure(lm=lm)
        _dspy_ready = True


class _ResearchQA(dspy.Signature):
    """Answer a research question using only the provided context passages."""
    context: str = dspy.InputField()
    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="Concise answer grounded in the context.")
    source_hint: str = dspy.OutputField(desc="Short citation of the supporting passage.")


class _PaperSummary(dspy.Signature):
    """Produce a concise structured summary: Objective, Methodology, Key Findings."""
    text: str = dspy.InputField()
    summary: str = dspy.OutputField()


def extract_and_chunk_pdf(file_bytes: bytes, max_words: int = 350) -> tuple[int, list[str]]:
    reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    pages = []
    for i, page in enumerate(reader.pages):
        txt = (page.extract_text() or "").strip()
        if txt:
            pages.append(f"[Page {i + 1}] {txt}")
    full_text = "\n\n".join(pages)
    words = full_text.split()
    chunks = []
    step = max(max_words - 40, 100)
    for start in range(0, len(words), step):
        chunk = " ".join(words[start : start + max_words]).strip()
        if chunk:
            chunks.append(chunk)
        if start + max_words >= len(words):
            break
    return len(reader.pages), chunks


def answer_question(chunks: list[str], question: str, top_k: int = 5) -> tuple[str, str]:
    _ensure_dspy()
    model = _get_embed_model()
    embeddings = model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True).astype(np.float32)
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    q_emb = model.encode([question], convert_to_numpy=True, normalize_embeddings=True).astype(np.float32)
    scores, indices = index.search(q_emb, min(top_k, len(chunks)))

    passages = [
        f"[Passage {rank} | score={float(score):.3f}]\n{chunks[idx]}"
        for rank, (score, idx) in enumerate(zip(scores[0], indices[0]), 1)
        if 0 <= idx < len(chunks)
    ]
    qa = dspy.ChainOfThought(_ResearchQA)
    pred = qa(context="\n\n---\n\n".join(passages), question=question)
    return pred.answer, pred.source_hint


def summarize_chunks(chunks: list[str]) -> str:
    _ensure_dspy()
    summarizer = dspy.ChainOfThought(_PaperSummary)
    pred = summarizer(text=" ".join(chunks[:15])[:4000])
    return pred.summary
