# Company Policy Q&A Assistant

## Project Overview

The Company Policy Q&A Assistant is a retrieval-augmented question-answering application that helps employees obtain information from company policy documents.

The application uses the supplied company policies as its knowledge source. It retrieves relevant policy sections, generates answers using a locally hosted language model, and returns document citations.

When the available policy information is insufficient, the assistant is designed to communicate that limitation instead of relying on external knowledge.

## Features

- Loads and processes Markdown company policy documents.
- Splits documents into searchable text chunks.
- Generates text embeddings using Sentence Transformers.
- Uses FAISS for similarity-based document retrieval.
- Generates responses using the Qwen 2.5 1.5B model through Ollama.
- Returns answers with source-document and section citations.
- Supports abstention when retrieved information is insufficient.
- Exposes functionality through a FastAPI REST API.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API |
| Sentence Transformers | Text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| FAISS | Vector similarity search |
| Ollama | Local LLM execution |
| Qwen 2.5 1.5B | Answer generation |
| Pytest | Automated testing |

## Project Structure

```text
CompanyPolicyAssistant/
│
├── app/
│   ├── main.py
│   ├── document_loader.py
│   ├── text_chunker.py
│   ├── embedding_generator.py
│   ├── vector_store.py
│   └── answer_generator.py
│
├── documents/
│   └── Company policy Markdown files
│
├── tests/
│   └── Automated test files
│
├── requirements.txt
├── README.md
└── .env
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd CompanyPolicyAssistant
```

### 2. Create and activate a virtual environment

Windows:

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```cmd
pip install -r requirements.txt
```

### 4. Install and start Ollama

Install Ollama and download the required model:

```cmd
ollama pull qwen2.5:1.5b
```

Ensure Ollama is running before starting the application.

### 5. Start the API

```cmd
uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## API Usage

### Endpoint

`POST /ask`

### Request

```json
{
  "question": "How many days of annual leave do employees receive after probation?"
}
```

### Example Response

```json
{
  "question": "How many days of annual leave do employees receive after probation?",
  "answer": "Employees receive 20 working days of paid annual leave after completing probation.",
  "citations": [
    {
      "source": "01_annual_leave_policy.md",
      "section": "3. Entitlement"
    }
  ]
}
```

## Testing

Run the automated tests:

```cmd
python -m pytest -v
```

The test suite covers document processing, embeddings, vector storage, retrieval, answer generation and API endpoints.

## Current Limitations

- Retrieval quality depends on embedding similarity and chunk selection.
- Generated answers and citation relevance require further validation.
- The application currently uses a local language model and requires Ollama.
- The vector index and document embeddings are generated when the application starts.
- The application is a demonstration and should not replace official HR guidance.

## Future Improvements

- Improve retrieval ranking and relevance evaluation.
- Introduce stronger citation-to-claim validation.
- Expand automated evaluation using supported and unsupported questions.
- Add document update and re-indexing capabilities.
- Improve deployment and production monitoring.

## Project Status

Functional prototype with REST API and automated tests.
## Demo

Watch the project demonstration:

[Company Policy Q&A Assistant – Demo Video](https://drive.google.com/file/d/1wbqHl9_9LAa4Axg6uMolxfi9armIgev8/view?usp=drive_link)