import os
import re
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.answer_generator import generate_answer
from app.document_loader import load_documents
from app.embedding_generator import (
    generate_embeddings,
    generate_query_embedding
)
from app.text_chunker import chunk_documents
from app.vector_store import create_vector_store, search_vector_store

TOP_K = 6
MAX_CHUNKS = 6

app = FastAPI(title="Company Policy Q&A Assistant", version="1.0.0")

documents_dir = Path(__file__).resolve().parent.parent / "documents"
chunks = chunk_documents(load_documents(str(documents_dir)))
vector_store = create_vector_store(generate_embeddings(chunks))


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


class Citation(BaseModel):
    doc_id: str
    section: str
    quote: str


class AnswerResponse(BaseModel):
    question: str
    answered: bool
    answer: str
    citations: list[Citation]


def error_response(status, message):
    return JSONResponse(status_code=status, content={"error": message})


@app.exception_handler(RequestValidationError)
def invalid_request(request: Request, exc: RequestValidationError):
    return error_response(422, "question must be 1-1000 characters")


@app.exception_handler(Exception)
def internal_error(request: Request, exc: Exception):
    return error_response(500, "internal error while answering")


def retrieve(question):
    """Search with the whole question and with each of its parts."""

    parts = [
        p.strip()
        for p in re.split(r"[?.]\s+|,\s*and\s+", question)
        if len(p.split()) >= 4
    ]
    queries = list(dict.fromkeys([question] + parts))

    result_lists = [
        search_vector_store(
            vector_store, generate_query_embedding(q), chunks, TOP_K
        )
        for q in queries
    ]

    # Keep each section's best score across the queries.
    best = {}
    for hits in result_lists:
        for hit in hits:
            key = (hit["doc_id"], hit["number"])
            if key not in best or hit["score"] > best[key]["score"]:
                best[key] = hit

    ranked = sorted(best.values(), key=lambda h: h["score"], reverse=True)
    return ranked[:MAX_CHUNKS]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):

    if not request.question.strip():
        return error_response(422, "question must not be empty")

    retrieved = retrieve(request.question)

    print("\nDEBUG - Retrieved chunks:")
    for chunk in retrieved:
        print(f"{chunk['score']:.4f} | {chunk['doc_id']} | {chunk['section']}")

    result = generate_answer(request.question, retrieved)

    return {"question": request.question, **result}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
