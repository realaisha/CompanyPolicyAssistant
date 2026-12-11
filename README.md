# Company Policy Q&A Assistant

A REST service that answers employee questions using only the Kestrel Nova Ltd
policy documents, with a quoted citation for each answer. When the documents do
not cover a question, it says so.

## Setup (Windows)

Requires Python 3.9+ and [Ollama](https://ollama.com).

```
ollama pull qwen2.5:1.5b
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

On macOS or Linux, activate with `source venv/bin/activate`.
The embedding model is downloaded on the first start.

The service listens on port 8000. Settings are environment variables
(see `.env.example`); set them in the terminal, e.g. `set PORT=8080`.
The `.env` file is not loaded automatically.

## API

- `GET /health` returns `{"status": "ok"}`
- `POST /ask` takes `{"question": "..."}` (1-1000 characters) and returns
  `question`, `answered`, `answer` and `citations` (`doc_id`, `section`, `quote`)
- Invalid input returns 422; a model failure returns 500. Both use `{"error": "..."}`

## Evaluation

With the service running, in a second terminal:

```
python evaluate.py
```

This reads `test_questions.csv` and overwrites `results.csv`. The `outcome` and
`notes` columns are filled in by hand.

## Models

- Answer generation: `qwen2.5:1.5b` through Ollama (local, free)
- Embeddings: `all-MiniLM-L6-v2` through sentence-transformers (small, free, runs on
  CPU), with normalised vectors

## Design choices

- **Splitting:** one chunk per numbered `##` section. Sections are short, each is
  one topic, and the section number is what a citation needs. The document title
  is added to each chunk to help retrieval.
- **Vector store:** in-memory FAISS inner-product index (cosine similarity on
  normalised embeddings). The corpus is small, so exact search is enough.
- **Retrieval:** the whole question and each of its parts are searched (6 results
  each), and the 6 best-scoring sections are kept. This helps questions that need
  two policies. Passing 12 sections caused model timeouts on the test machine.
- **Citations:** each bullet or sentence gets a line ID. The model returns the IDs
  it used in a fixed JSON format, and the code copies the quotes from the policy
  text, so quotes are never written by the model.
- **Refusal:** in two stages. If the best similarity score is below 0.35 the model
  is not called. Otherwise the model can answer `NOT_COVERED`.
- **Time limit:** 55 seconds in total for model calls, with one retry for unusable
  output if time remains. A failure is an error, never a refusal.

## Limitations

- The small model makes reasoning mistakes even when the right section is
  retrieved (see questions 7, 10, 11 and 12).
- Answers can differ between runs.
- The model sometimes cites lines it did not need. The code checks that a quote
  exists, not that it supports the answer.
- The threshold, number of sections and prompt rules were adjusted while looking
  at the 15 test questions, so performance on new questions may be lower.

## Results

| Outcome | Count |
|---|---|
| Correct answers | 8 |
| Correct refusals | 3 |
| Failures: partially correct (7, 11, 12) | 3 |
| Failures: incorrect (10) | 1 |

All four failures happened at answer generation: the needed section had been
retrieved. Details are in `results.csv`.

## DEMO VIDEO
here's a linck to the demo video: https://drive.google.com/file/d/1wbqHl9_9LAa4Axg6uMolxfi9armIgev8/view?usp=drive_link