"""
pdf_processor.py
----------------
Handles PDF ingestion and text extraction using PyPDF.
"""

import os
from pathlib import Path
from typing import Optional
import pypdf


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract all text from a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Extracted text as a single string.
    """
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {path.suffix}")

    reader = pypdf.PdfReader(str(path))
    pages_text = []

    for page_num, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            pages_text.append(f"[Page {page_num + 1}]\n{text.strip()}")

    full_text = "\n\n".join(pages_text)
    return full_text


def get_pdf_metadata(pdf_path: str) -> dict:
    """
    Extract metadata from a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Dictionary with metadata fields.
    """
    reader = pypdf.PdfReader(pdf_path)
    meta = reader.metadata or {}
    return {
        "title": meta.get("/Title", "Unknown"),
        "author": meta.get("/Author", "Unknown"),
        "subject": meta.get("/Subject", ""),
        "num_pages": len(reader.pages),
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python pdf_processor.py <path_to_pdf>")
        sys.exit(1)

    pdf_file = sys.argv[1]
    print("📄 Extracting text from:", pdf_file)
    text = extract_text_from_pdf(pdf_file)
    meta = get_pdf_metadata(pdf_file)

    print(f"\n📋 Metadata: {meta}")
    print(f"\n📝 Extracted {len(text)} characters")
    print("\n--- First 500 chars ---")
    print(text[:500])
