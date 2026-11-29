"""
qa_pipeline.py
--------------
DSPy + Google Gemini powered question-answering pipeline.
Uses the latest google-genai SDK (replaces deprecated google-generativeai).

Model: gemini-3.8-flash (latest available as of Nov 2026)
"""

import os
from typing import List, Tuple
import dspy


# ---------------------------------------------------------------------------
# DSPy Signatures
# ---------------------------------------------------------------------------

class ResearchQA(dspy.Signature):
    """
    Answer a research question using only the provided context passages.
    Be concise, factual, and cite which passage supports your answer.
    If the context does not contain enough information, say so explicitly.
    """
    context: str = dspy.InputField(
        desc="Relevant passages extracted from the research paper."
    )
    question: str = dspy.InputField(
        desc="The user's research question."
    )
    answer: str = dspy.OutputField(
        desc="A clear, concise answer grounded in the provided context."
    )
    source_hint: str = dspy.OutputField(
        desc="A short note (1 sentence) indicating which part of the context supports the answer."
    )


class PaperSummarizer(dspy.Signature):
    """
    Produce a structured summary of a research paper excerpt.
    Include: main objective, methodology, key findings, and limitations (if mentioned).
    """
    text: str = dspy.InputField(
        desc="Excerpt or full text from a research paper."
    )
    summary: str = dspy.OutputField(
        desc="Structured summary with sections: Objective, Methodology, Key Findings, Limitations."
    )


# ---------------------------------------------------------------------------
# DSPy Modules
# ---------------------------------------------------------------------------

class ResearchQAModule(dspy.Module):
    """Chain-of-thought QA module for research papers."""

    def __init__(self):
        super().__init__()
        self.qa = dspy.ChainOfThought(ResearchQA)

    def forward(self, context: str, question: str):
        return self.qa(context=context, question=question)


class PaperSummarizerModule(dspy.Module):
    """Summarization module for research papers."""

    def __init__(self):
        super().__init__()
        self.summarize = dspy.ChainOfThought(PaperSummarizer)

    def forward(self, text: str):
        return self.summarize(text=text)


# ---------------------------------------------------------------------------
# Pipeline orchestration
# ---------------------------------------------------------------------------

class ResearchIQPipeline:
    """
    End-to-end pipeline that:
      1. Loads Gemini via DSPy (using google-genai SDK under the hood via LiteLLM)
      2. Accepts retrieved context chunks
      3. Answers user questions in a structured, grounded way

    Supported models (Nov 2026):
      - gemini/gemini-3.8-flash   ← recommended (latest, fastest)
      - gemini/gemini-3.5-flash
      - gemini/gemini-2.5-flash
      - gemini/gemini-2.5-pro
    """

    def __init__(
        self,
        gemini_api_key: str,
        model: str = "gemini/gemini-3.8-flash",
    ):
        """
        Initialize the pipeline with a Gemini API key.

        Args:
            gemini_api_key: Your Google AI Studio API key.
            model:          LiteLLM-style model identifier for DSPy.
        """
        os.environ["GEMINI_API_KEY"] = gemini_api_key
        lm = dspy.LM(model=model, api_key=gemini_api_key)
        dspy.configure(lm=lm)

        self.qa_module = ResearchQAModule()
        self.summarizer = PaperSummarizerModule()
        self.model = model
        print(f"✅ ResearchIQ Pipeline initialised | model: {model}")

    def answer(
        self,
        question: str,
        retrieved_chunks: List[Tuple[float, str]],
        top_k: int = 5,
    ) -> dict:
        """
        Answer a question given retrieved context chunks.

        Args:
            question:         User's natural-language question.
            retrieved_chunks: List of (score, text) tuples from semantic search.
            top_k:            How many chunks to include in the context window.

        Returns:
            Dictionary with keys: question, answer, source_hint, context_used.
        """
        context_parts = []
        for rank, (score, chunk) in enumerate(retrieved_chunks[:top_k], 1):
            context_parts.append(f"[Passage {rank} | relevance={score:.3f}]\n{chunk}")
        context = "\n\n---\n\n".join(context_parts)

        prediction = self.qa_module(context=context, question=question)

        return {
            "question": question,
            "answer": prediction.answer,
            "source_hint": prediction.source_hint,
            "context_used": context,
        }

    def summarize(self, text: str) -> str:
        """
        Summarize a research paper excerpt.

        Args:
            text: Paper text (full or excerpt).

        Returns:
            Structured summary string.
        """
        prediction = self.summarizer(text=text[:4000])
        return prediction.summary


# ---------------------------------------------------------------------------
# Quick test / demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        print("⚠️  Set GEMINI_API_KEY environment variable to test this module.")
        print("   Example: $env:GEMINI_API_KEY = 'your_key'  (PowerShell)")
        sys.exit(0)

    # Verify connectivity with new SDK first
    try:
        from google import genai as _genai
        _client = _genai.Client(api_key=api_key)
        _models = [m.name for m in _client.models.list() if "flash" in m.name]
        print(f"✅ Gemini API connected | Available flash models: {_models[:3]}")
    except Exception as e:
        print(f"❌ Gemini API connection failed: {e}")
        sys.exit(1)

    pipeline = ResearchIQPipeline(gemini_api_key=api_key)

    mock_chunks = [
        (0.92, "Attention mechanisms allow models to focus on relevant tokens in a sequence."),
        (0.87, "The Transformer architecture dispenses with recurrence and relies solely on attention."),
        (0.80, "Multi-head attention runs the attention function in parallel across different subspaces."),
    ]

    result = pipeline.answer(
        question="How does the Transformer handle sequential data without recurrence?",
        retrieved_chunks=mock_chunks,
    )

    print("\n📌 Question:", result["question"])
    print("💡 Answer:", result["answer"])
    print("📎 Source hint:", result["source_hint"])
