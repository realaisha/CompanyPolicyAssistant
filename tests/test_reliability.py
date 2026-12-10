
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


def test_reliability():
    # Load and prepare policy documents
    documents = load_documents("documents")
    chunks = chunk_documents(documents)

    embeddings = generate_embeddings(chunks)
    vector_store = create_vector_store(embeddings)

    test_questions = [
        # Annual leave
        "How many days of annual leave do employees receive after probation?",

        # Sick leave
        "What should an employee do when they are too ill to work?",

        # Remote work
        "Can employees work remotely?",

        # Business travel
        "What approval is needed before travelling for business?",

        # Expenses
        "How do employees claim reimbursement for work expenses?",

        # IT equipment and security
        "What should an employee do if company equipment is lost?",

        # Learning and development
        "Does the company support employee training?",

        # Parental leave
        "What parental leave benefits are available?",

        # Code of conduct and gifts
        "Can employees accept gifts from suppliers?",

        # Working hours and overtime
        "How is overtime handled?",

        # Compound question
        "How many annual leave days are available, and what learning support does the company provide?",

        # Unsupported question
        "What is the vesting schedule for employee stock options?"
    ]

    for question in test_questions:
        print("\n" + "=" * 70)
        print(f"QUESTION: {question}")

        query_embedding = generate_query_embedding(question)

        retrieved_chunks = search_vector_store(
            vector_store,
            query_embedding,
            chunks,
            top_k=3
        )

        result = generate_answer(question, retrieved_chunks)

        print("\nANSWER:")
        print(result["answer"])

        print("\nCITATIONS:")
        for citation in result["citations"]:
            print(
                f"- {citation['source']} "
                f"({citation['section']})"
            )
