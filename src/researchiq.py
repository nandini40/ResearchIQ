"""
researchiq.py
-------------
Main entry-point for ResearchIQ.
Ties together: PDF processing → chunking → embedding → semantic search → DSPy QA.
"""

import os
import sys
from pathlib import Path

from pdf_processor import extract_text_from_pdf, get_pdf_metadata
from chunker import chunk_by_paragraphs, chunk_text
from embedder import embed_chunks, build_faiss_index, semantic_search
from qa_pipeline import ResearchIQPipeline


BANNER = """
╔══════════════════════════════════════════════════════╗
║          🔬  R E S E A R C H  I Q  🔬               ║
║   AI-Powered Research Paper Question Answering       ║
║   Powered by DSPy + Google Gemini + SentenceTransformers ║
╚══════════════════════════════════════════════════════╝
"""


class ResearchIQ:
    """
    High-level interface for the ResearchIQ system.

    Usage:
        riq = ResearchIQ(gemini_api_key="YOUR_KEY")
        riq.load_paper("paper.pdf")
        answer = riq.ask("What is the main contribution of this paper?")
        print(answer)
    """

    def __init__(
        self,
        gemini_api_key: str = "",
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 400,
        overlap: int = 40,
        top_k: int = 5,
    ):
        self.gemini_api_key = gemini_api_key or os.environ.get("GEMINI_API_KEY", "")
        self.embedding_model = embedding_model
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.top_k = top_k

        self._chunks = []
        self._index = None
        self._pipeline = None
        self._metadata = {}

    # ------------------------------------------------------------------
    # Paper Loading
    # ------------------------------------------------------------------

    def load_paper(self, pdf_path: str) -> None:
        """
        Ingest a PDF: extract text, chunk it, build the embedding index.

        Args:
            pdf_path: Path to the research paper PDF.
        """
        print(f"\n📄 Loading paper: {pdf_path}")

        # 1. Extract text
        raw_text = extract_text_from_pdf(pdf_path)
        self._metadata = get_pdf_metadata(pdf_path)
        print(f"   ✅ Extracted {len(raw_text):,} characters | {self._metadata['num_pages']} pages")

        # 2. Chunk
        self._chunks = chunk_by_paragraphs(raw_text, max_words=self.chunk_size)
        if len(self._chunks) < 5:
            # Fallback to sliding-window chunker if paragraphs are sparse
            self._chunks = chunk_text(raw_text, chunk_size=self.chunk_size, overlap=self.overlap)
        print(f"   ✅ Created {len(self._chunks)} text chunks")

        # 3. Embed + build index
        embeddings = embed_chunks(self._chunks, model_name=self.embedding_model)
        self._index = build_faiss_index(embeddings)
        print("   ✅ Semantic index ready\n")

    # ------------------------------------------------------------------
    # QA
    # ------------------------------------------------------------------

    def _ensure_pipeline(self) -> None:
        if self._pipeline is None:
            if not self.gemini_api_key:
                raise ValueError(
                    "Gemini API key not set. Pass it to ResearchIQ() or set "
                    "the GEMINI_API_KEY environment variable."
                )
            self._pipeline = ResearchIQPipeline(gemini_api_key=self.gemini_api_key)

    def ask(self, question: str) -> dict:
        """
        Answer a question about the loaded paper.

        Args:
            question: Natural-language question.

        Returns:
            Dict with 'answer', 'source_hint', and 'retrieved_passages'.
        """
        if self._index is None:
            raise RuntimeError("No paper loaded. Call load_paper() first.")

        self._ensure_pipeline()

        # Retrieve relevant chunks
        retrieved = semantic_search(
            query=question,
            index=self._index,
            chunks=self._chunks,
            top_k=self.top_k,
            model_name=self.embedding_model,
        )

        # Generate answer
        result = self._pipeline.answer(question, retrieved, top_k=self.top_k)
        result["retrieved_passages"] = retrieved
        return result

    def summarize(self) -> str:
        """Return a structured summary of the loaded paper."""
        if not self._chunks:
            raise RuntimeError("No paper loaded. Call load_paper() first.")
        self._ensure_pipeline()
        combined = " ".join(self._chunks[:20])  # first ~20 chunks as a sample
        return self._pipeline.summarize(combined)

    @property
    def metadata(self) -> dict:
        return self._metadata


# ------------------------------------------------------------------
# CLI
# ------------------------------------------------------------------

def main():
    print(BANNER)

    if len(sys.argv) < 2:
        print("Usage: python researchiq.py <path_to_pdf>")
        print("       Set GEMINI_API_KEY environment variable before running.")
        sys.exit(1)

    pdf_path = sys.argv[1]
    api_key = os.environ.get("GEMINI_API_KEY", "")

    riq = ResearchIQ(gemini_api_key=api_key)
    riq.load_paper(pdf_path)

    print(f"📋 Paper Metadata: {riq.metadata}\n")
    print("💬 Interactive QA Mode — type 'quit' to exit, 'summary' for paper summary\n")

    while True:
        try:
            question = input("❓ Your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Goodbye!")
            break

        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("👋 Goodbye!")
            break
        if question.lower() == "summary":
            print("\n📝 Generating paper summary...\n")
            print(riq.summarize())
            print()
            continue

        result = riq.ask(question)
        print(f"\n💡 Answer: {result['answer']}")
        print(f"📎 Source: {result['source_hint']}\n")


if __name__ == "__main__":
    main()
