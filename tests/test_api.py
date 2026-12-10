
import app.main as main
from fastapi.testclient import TestClient

client = TestClient(main.app)

def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Company Policy Q&A Assistant API is running."
    }

def test_ask_valid_question(monkeypatch):
    # Mock the embedding and retrieval steps.
    monkeypatch.setattr(
        main,
        "generate_query_embedding",
        lambda question: [0.1, 0.2, 0.3]
    )

    monkeypatch.setattr(
        main,
        "search_vector_store",
        lambda *args, **kwargs: [
            {
                "score": 0.78,
                "source": "01_annual_leave_policy.md",
                "section": "3. Entitlement",
                "text": "Employees receive 20 working days of paid annual leave."
            }
        ]
    )

    # Mock the answer generator.
    monkeypatch.setattr(
        main,
        "generate_answer",
        lambda question, chunks: {
            "answer": "Employees receive 20 working days of paid annual leave after probation.",
            "citations": [
                {
                    "source": "01_annual_leave_policy.md",
                    "section": "3. Entitlement"
                }
            ]
        }
    )

    response = client.post(
        "/ask",
        json={
            "question": "How many days of annual leave do employees receive after probation?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == "How many days of annual leave do employees receive after probation?"
    assert "20 working days" in data["answer"]
    assert len(data["citations"]) == 1
    assert data["citations"][0]["source"] == "01_annual_leave_policy.md"
    assert data["citations"][0]["section"] == "3. Entitlement"

def test_ask_unsupported_question(monkeypatch):
    monkeypatch.setattr(
        main,
        "generate_query_embedding",
        lambda question: [0.1, 0.2, 0.3]
    )

    monkeypatch.setattr(
        main,
        "search_vector_store",
        lambda *args, **kwargs: [
            {
                "score": 0.36,
                "source": "01_annual_leave_policy.md",
                "section": "4. Carryover",
                "text": "Unused annual leave may be carried over."
            }
        ]
    )

    monkeypatch.setattr(
        main,
        "generate_answer",
        lambda question, chunks: {
            "answer": (
                "The provided company policy documents do not "
                "contain enough information to answer this question."
            ),
            "citations": []
        }
    )

    response = client.post(
        "/ask",
        json={"question": "What is the vesting schedule for employee stock options?"}
    )

    assert response.status_code == 200

    data = response.json()

    assert "do not contain enough information" in data["answer"]
    assert data["citations"] == []

def test_ask_empty_question():
    response = client.post(
        "/ask",
        json={"question": ""}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Question cannot be empty."