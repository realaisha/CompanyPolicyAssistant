import json
import os
import re
import time

import ollama

MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.35"))
# Total time for all attempts; the contract allows 60 seconds.
TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "55"))

REFUSAL = "The policy documents do not contain information about this."

SYSTEM_PROMPT = """You answer employee questions for Kestrel Nova Ltd
using ONLY the numbered policy lines you are given.

Reply in JSON:
- working: briefly compare any amounts or time periods in the question
  with the limits in the lines, and do any calculation.
- answer: a short, direct answer in plain language.
- evidence: the IDs of every line your answer relies on, and no others.
- status: "ANSWERED" if your answer gives information from the lines,
  even for only part of the question. "NOT_COVERED" if the lines say
  nothing that answers the question.

Rules:
- Answer every part of the question. If one part is not covered, say so.
- Keep conditions, deadlines and approvers exactly as written.
- Never guess who approves something or add advice that is not in the lines.
- A line about a related topic is not an answer.
- A rule that applies "within" a period or "above" an amount applies
  whenever the question's value meets that condition.
- Include any further step or decision that the same section requires."""


class GenerationError(Exception):
    """The model failed. This must become a 500, never a refusal."""


def refusal():
    return {"answered": False, "answer": REFUSAL, "citations": []}


def build_context(chunks):
    """Number each bullet or sentence so the model can point to it."""

    evidence = {}
    blocks = []

    for chunk in chunks:
        block = [f"{chunk['title']} - {chunk['section']}"]

        for line in chunk["lines"]:
            for part in re.split(r"(?<=\.)\s+(?=[A-Z])", line):
                key = f"L{len(evidence) + 1}"
                evidence[key] = {
                    "doc_id": chunk["doc_id"],
                    "section": chunk["number"],
                    "quote": part
                }
                block.append(f"{key}: {part}")

        blocks.append("\n".join(block))

    return "\n\n".join(blocks), evidence


def generate_answer(question, chunks):

    if not chunks or max(c["score"] for c in chunks) < SIMILARITY_THRESHOLD:
        return refusal()

    context, evidence = build_context(chunks)

    # Ollama constrains the output to this schema, so the model cannot
    # forget citations or invent line IDs.
    schema = {
        "type": "object",
        "properties": {
            "working": {"type": "string"},
            "answer": {"type": "string"},
            "evidence": {
                "type": "array",
                "items": {"type": "string", "enum": list(evidence)}
            },
            "status": {"type": "string",
                       "enum": ["ANSWERED", "NOT_COVERED"]}
        },
        "required": ["working", "answer", "evidence", "status"]
    }

    error = None
    deadline = time.monotonic() + TIMEOUT

    for attempt in range(2):
        remaining = deadline - time.monotonic()
        if remaining < 5:
            break

        try:
            response = ollama.Client(timeout=remaining).chat(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content":
                        f"Policy lines:\n\n{context}\n\nQuestion: {question}"}
                ],
                format=schema,
                options={
                    "temperature": 0.1 * attempt,
                    "num_ctx": 4096,
                    "num_predict": 500
                }
            )
            raw = response["message"]["content"]
            print("\nDEBUG - Raw LLM Answer:", raw)
            data = json.loads(raw)

            if data["status"] == "NOT_COVERED":
                return refusal()

            citations = [
                evidence[key]
                for key in dict.fromkeys(data["evidence"])
                if key in evidence
            ]
            answer = re.sub(r"\s*[\[(]L\d+[\])]", "", data["answer"]).strip()

            if citations and answer:
                return {
                    "answered": True,
                    "answer": answer,
                    "citations": citations
                }

            error = "model returned no answer or no evidence"

        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"

        print("DEBUG - Generation attempt failed:", error)

    raise GenerationError(error)
