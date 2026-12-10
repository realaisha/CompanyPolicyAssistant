
from app.document_loader import load_documents
from app.text_chunker import chunk_documents
from app.embedding_generator import generate_embeddings, generate_query_embedding
from app.vector_store import create_vector_store, search_vector_store


def test_vector_store():

    documents = load_documents("documents")
    chunks = chunk_documents(documents)

    embeddings = generate_embeddings(chunks)

    index = create_vector_store(embeddings)

    question = "How many unused leave days can I carry over into next year, and when do I have to use them?"

    query_embedding = generate_query_embedding(question)

    results = search_vector_store(
        index,
        query_embedding,
        chunks,
        top_k=3
    )

    print("\nRetrieved policy chunks:")

    for result in results:
        print("\nSource:", result["source"])
        print("Section:", result["section"])
        print("Score:", result["score"])
        print("Text:", result["text"])


if __name__ == "__main__":
    test_vector_store()
