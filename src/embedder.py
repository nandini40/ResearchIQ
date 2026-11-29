"""
embedder.py
-----------
Generates dense vector embeddings for text chunks using
Sentence Transformers, and builds a FAISS index for fast
semantic retrieval.
"""

from typing import List, Tuple
import numpy as np

# Lazy imports so the module can be imported without GPU/model weights
_model = None
_faiss = None


def _load_model(model_name: str = "all-MiniLM-L6-v2"):
    """Load (or return cached) Sentence Transformer model."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        print(f"🤖 Loading embedding model: {model_name} ...")
        _model = SentenceTransformer(model_name)
        print("✅ Model loaded.")
    return _model


def _load_faiss():
    """Load (or return cached) FAISS module."""
    global _faiss
    if _faiss is None:
        import faiss as _faiss_module
        _faiss = _faiss_module
    return _faiss


def embed_chunks(
    chunks: List[str],
    model_name: str = "all-MiniLM-L6-v2",
    batch_size: int = 32,
) -> np.ndarray:
    """
    Embed a list of text chunks.

    Args:
        chunks:     List of text strings to embed.
        model_name: Sentence Transformer model identifier.
        batch_size: Encoding batch size.

    Returns:
        2-D numpy array of shape (n_chunks, embedding_dim).
    """
    model = _load_model(model_name)
    embeddings = model.encode(
        chunks,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,  # cosine similarity via dot product
    )
    return embeddings


def build_faiss_index(embeddings: np.ndarray):
    """
    Build a FAISS flat inner-product index (cosine similarity
    when embeddings are L2-normalised).

    Args:
        embeddings: 2-D float32 array of shape (n, dim).

    Returns:
        faiss.IndexFlatIP index populated with the embeddings.
    """
    faiss = _load_faiss()
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings.astype(np.float32))
    print(f"🗂️  FAISS index built with {index.ntotal} vectors (dim={dim})")
    return index


def semantic_search(
    query: str,
    index,
    chunks: List[str],
    top_k: int = 5,
    model_name: str = "all-MiniLM-L6-v2",
) -> List[Tuple[float, str]]:
    """
    Retrieve the top-k most semantically similar chunks for a query.

    Args:
        query:      Natural-language question or query string.
        index:      FAISS index populated with chunk embeddings.
        chunks:     Original text chunks (parallel to index vectors).
        top_k:      Number of results to return.
        model_name: Sentence Transformer model identifier.

    Returns:
        List of (score, chunk_text) tuples, sorted by score descending.
    """
    model = _load_model(model_name)
    q_emb = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype(np.float32)

    scores, indices = index.search(q_emb, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < len(chunks):
            results.append((float(score), chunks[idx]))

    return results


if __name__ == "__main__":
    sample_chunks = [
        "Neural networks are a set of algorithms modeled after the human brain.",
        "Transformers use attention mechanisms to process sequences in parallel.",
        "Gradient descent optimizes the loss function by updating model weights.",
        "BERT is a bidirectional transformer pre-trained on masked language modeling.",
        "ResNet introduced residual connections to train very deep neural networks.",
    ]

    print("🔎 Running quick semantic search demo...")
    embeddings = embed_chunks(sample_chunks)
    index = build_faiss_index(embeddings)

    query = "How do transformers handle sequence data?"
    results = semantic_search(query, index, sample_chunks, top_k=3)

    print(f"\n🔍 Query: {query}\n")
    for rank, (score, text) in enumerate(results, 1):
        print(f"  #{rank} (score={score:.4f}): {text}")
