
from operator import index

from app.document_loader import load_documents
from app.text_chunker import chunk_documents
from app.embedding_generator import (
    generate_embeddings,
    generate_query_embedding
)
from app.vector_store import (
    create_vector_store,
    search_vector_store
)
from app.answer_generator import generate_answer


def test_answer_generator():

    # Load policy documents
    documents = load_documents("documents")

    # Split documents into chunks
    chunks = chunk_documents(documents)

    # Generate embeddings
    embeddings = generate_embeddings(chunks)

    # Create FAISS index
    index = create_vector_store(embeddings)

    # Employee question
    question = "What is the vesting schedule for employee stock options?"    # Generate question embedding
    query_embedding = generate_query_embedding(question)

    # Retrieve relevant policy chunks
    retrieved_chunks = search_vector_store(
        index,
        query_embedding,
        chunks,
        top_k=3
    )

    # Generate answer
    answer = generate_answer(
        question,
        retrieved_chunks
    )

    print("\nEmployee Question:")
    print(question)

    print("\nGenerated Answer:")
    print(answer)


if __name__ == "__main__":
    test_answer_generator()

