
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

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

# Initialize FastAPI
app = FastAPI(
    title="Company Policy Q&A Assistant",
    description=(
        "An assistant that answers employee questions "
        "using company policy documents."
    ),
    version="1.0.0"
)

# Load and prepare policy documents
documents = load_documents("documents")

chunks = chunk_documents(documents)

embeddings = generate_embeddings(chunks)

vector_store = create_vector_store(embeddings)

# Define request structure
class QuestionRequest(BaseModel):
    question: str

# Define response structure
class Citation(BaseModel):
    source: str
    section: str


class AnswerResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]

@app.get("/")
def home():
    return {
        "message": "Company Policy Q&A Assistant API is running."
    }

@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):

    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    # Generate question embedding
    query_embedding = generate_query_embedding(
        request.question
    )

    # Retrieve relevant policy chunks
    retrieved_chunks = search_vector_store(
        vector_store,
        query_embedding,
        chunks,
        top_k=3
    )
    print("\nDEBUG - Retrieved chunks:")

    for chunk in retrieved_chunks:
        print(
            f"Score: {chunk['score']:.4f} | "
            f"Source: {chunk['source']} | "
            f"Section: {chunk['section']}"
        )

    # Generate answer with citations
    result = generate_answer(
    request.question,
    retrieved_chunks
    )

    return AnswerResponse(
        question=request.question,
        answer=result["answer"],
        citations=result["citations"]
    )