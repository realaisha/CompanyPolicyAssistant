import faiss
import numpy as np


def create_vector_store(embeddings):
    """Create a FAISS index from normalised document embeddings."""

    embeddings = np.asarray(embeddings, dtype="float32")

    if embeddings.ndim != 2 or len(embeddings) == 0:
        raise ValueError("Embeddings must be a non-empty 2D array.")

    # Inner product equals cosine similarity for normalised vectors.
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return index


def search_vector_store(index, query_embedding, chunks, top_k=4):
    """Retrieve the most relevant chunks, keeping all their fields."""

    query = np.asarray(query_embedding, dtype="float32").reshape(1, -1)

    if query.shape[1] != index.d:
        raise ValueError("Query embedding dimension does not match index.")

    if index.ntotal != len(chunks):
        raise ValueError("Number of indexed embeddings must match chunks.")

    scores, indices = index.search(query, min(top_k, index.ntotal))

    return [
        {**chunks[i], "score": float(score)}
        for score, i in zip(scores[0], indices[0])
        if i != -1
    ]
