"""
chunker.py
----------
Splits long research paper text into manageable, overlapping chunks
for downstream embedding and semantic search.
"""

from typing import List


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> List[str]:
    """
    Split text into overlapping word-based chunks.

    Args:
        text:       Full document text.
        chunk_size: Target number of words per chunk.
        overlap:    Number of words to overlap between consecutive chunks.

    Returns:
        List of text chunks.
    """
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk.strip())
        if end >= len(words):
            break
        start += chunk_size - overlap  # slide window with overlap

    return chunks


def chunk_by_paragraphs(text: str, max_words: int = 400) -> List[str]:
    """
    Split text by paragraphs; merge short ones, split long ones.

    Args:
        text:      Full document text.
        max_words: Max words allowed per chunk.

    Returns:
        List of text chunks.
    """
    raw_paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = []
    buffer = []
    buffer_word_count = 0

    for para in raw_paragraphs:
        para_words = para.split()
        # If adding this paragraph exceeds the limit, flush the buffer first
        if buffer_word_count + len(para_words) > max_words and buffer:
            chunks.append(" ".join(buffer))
            buffer = []
            buffer_word_count = 0
        # If a single paragraph is too long, chunk it directly
        if len(para_words) > max_words:
            sub_chunks = chunk_text(para, chunk_size=max_words, overlap=30)
            chunks.extend(sub_chunks)
        else:
            buffer.extend(para_words)
            buffer_word_count += len(para_words)

    if buffer:
        chunks.append(" ".join(buffer))

    return chunks


if __name__ == "__main__":
    sample = " ".join([f"word{i}" for i in range(1, 1001)])  # 1000 dummy words
    chunks = chunk_text(sample, chunk_size=200, overlap=20)
    print(f"✂️  Created {len(chunks)} chunks from 1000-word sample")
    for i, c in enumerate(chunks[:3], 1):
        print(f"\nChunk {i} (words {len(c.split())}):\n{c[:80]}...")
