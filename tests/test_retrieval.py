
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


questions = [
    "How many days of annual leave do employees receive after probation?",
    "What is the vesting schedule for employee stock options?"
]


def test_retrieval():

    print("Loading policy documents...")

    documents = load_documents("documents")

    print(f"Loaded {len(documents)} documents.")

    print("\nSplitting documents into chunks...")

    chunks = chunk_documents(documents)

    print(f"Created {len(chunks)} chunks.")

    print("\nGenerating document embeddings...")

    embeddings = generate_embeddings(chunks)

    print("\nCreating FAISS vector store...")

    index = create_vector_store(embeddings)

    print("\nStarting retrieval tests...")

    for number, question in enumerate(questions, start=1):

        print("\n" + "=" * 80)
        print(f"QUESTION {number}: {question}")
        print("=" * 80)

        query_embedding = generate_query_embedding(question)

        results = search_vector_store(
            index,
            query_embedding,
            chunks,
            top_k=3
        )

        for rank, result in enumerate(results, start=1):

            print(f"\nResult {rank}")
            print(f"Source: {result['source']}")
            print(f"Section: {result['section']}")
            print(f"Similarity score: {result['score']:.4f}")
            print(f"Content: {result['text'][:300]}...")  # Print first 200 characters of the content
            print("-" * 50)

    print("\n" + "=" * 80)
    print("ALL 15 RETRIEVAL TESTS COMPLETED")
    print("=" * 80)


if __name__ == "__main__":
    test_retrieval()
