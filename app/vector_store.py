
import faiss
import numpy as np


def create_vector_store(embeddings):
    """Create a FAISS index from document embeddings."""

    embeddings = np.asarray(embeddings, dtype="float32")

    if embeddings.ndim != 2 or len(embeddings) == 0:
        raise ValueError("Embeddings must be a non-empty 2D array.")

    dimension = embeddings.shape[1]

    # Inner product works as cosine similarity
    # because embeddings are normalized.
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def search_vector_store(index, query_embedding, chunks, top_k=3):
    """Retrieve the most relevant document chunks."""

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    ).reshape(1, -1)

    if query_embedding.shape[1] != index.d:
        raise ValueError("Query embedding dimension does not match index.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if index.ntotal != len(chunks):
        raise ValueError("Number of indexed embeddings must match chunks.")

    scores, indices = index.search(
        query_embedding,
        min(top_k, index.ntotal)
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        results.append({
            "score": float(score),
            "source": chunks[idx]["source"],
            "section": chunks[idx]["section"],
            "text": chunks[idx]["text"]
        })

    return results
