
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


def test_retrieval_diagnostics():
    documents = load_documents("documents")
    chunks = chunk_documents(documents)

    embeddings = generate_embeddings(chunks)
    vector_store = create_vector_store(embeddings)

    questions = [
        "What should an employee do when they are too ill to work?",
        "Does the company support employee training?",
        "How do employees claim reimbursement for work expenses?",
        "How many annual leave days are available, and what learning support does the company provide?",
        "Can employees accept gifts from suppliers?"
    ]

    for question in questions:
        print("\n" + "=" * 80)
        print(f"QUESTION: {question}")

        query_embedding = generate_query_embedding(question)

        results = search_vector_store(
            vector_store,
            query_embedding,
            chunks,
            top_k=3
        )

        for i, result in enumerate(results, start=1):
            print(f"\nRESULT {i}")
            print(f"Similarity score: {result['score']:.4f}")
            print(f"Source: {result['source']}")
            print(f"Section: {result['section']}")
            print(f"Text: {result['text']}")
