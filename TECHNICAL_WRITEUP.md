# Technical Write-up: Company Policy Q&A Assistant

## 1. Project Overview

The Company Policy Q&A Assistant is a Retrieval-Augmented Generation (RAG) application designed to answer employee questions using a collection of company policy documents.

The objective is to make company policy information easier to access while ensuring that answers are grounded in the supplied documents. Rather than relying entirely on the language model's general knowledge, the assistant retrieves relevant sections from the policy documents and uses them as context when generating responses.

The application currently works with ten Markdown policy documents covering annual leave, sick leave, remote and hybrid work, business travel, expense reimbursement, IT equipment and security, learning and development, parental leave, code of conduct, and working hours and overtime.

The application exposes its functionality through a REST API built with FastAPI.

## 2. System Architecture

The application follows a Retrieval-Augmented Generation architecture. Its main components are document loading, text chunking, embedding generation, vector storage, semantic retrieval, answer generation, and API delivery.

### How the components work together

**1. Document loading**

The document loader reads the Markdown policy files from the `documents/` directory. These documents provide the knowledge base used by the assistant.

**2. Text chunking**

The loaded documents are divided into smaller text chunks. This makes it easier to retrieve specific policy information instead of processing entire documents for every question.

**3. Embedding generation**

The embedding generator converts the text chunks into numerical vector representations using a sentence-transformer model. When an employee submits a question, the question is converted into an embedding using the same embedding model.

**4. Vector storage and retrieval**

The generated document embeddings are stored in a FAISS vector store. When a question is submitted, the system performs a similarity search to identify the three most relevant document chunks.

**5. Answer generation**

The retrieved chunks are passed to the answer-generation component together with the employee's question. The language model uses the retrieved policy information as context to generate an answer.

**6. API response**

FastAPI receives the question through the `POST /ask` endpoint and returns a structured JSON response containing the original question, generated answer, and citations. Each citation identifies the source document and relevant section.

The application also provides a root endpoint (`GET /`) to confirm that the API is running.

## 3. Testing and Results

I tested the application at both the component and API levels.

The testing process included checking the document-processing and embedding components, verifying that the answer-generation component could load its model, and running the automated test suite.

The automated tests were executed using:

`python -m pytest -v`

All tests passed during the test run.

I also tested the API using an annual leave question:

**Question:** How many days of annual leave do employees receive after probation?

**Returned answer:** Employees receive 20 working days of paid annual leave after completing probation.

**Citation:** `01_annual_leave_policy.md`, Section 3: Entitlement.

This confirmed that the application could retrieve relevant policy information, generate an answer, and return a source citation through the API.

## 4. Where the Assistant Can Fail

Although the application successfully passed its current automated tests and produced a relevant answer during API testing, there are situations where its responses may be less reliable.

- **Ambiguous questions:** Questions that are vague or contain insufficient context may cause the retrieval system to select policy sections that are only partially relevant.
- **Incomplete retrieval:** The system retrieves the three most relevant chunks. Important information may be missed if it is located in other sections or spread across multiple chunks.
- **Incomplete answers:** The language model may generate an incomplete response or fail to include every relevant detail from the retrieved content.
- **Unsupported responses:** If the retrieved information is insufficient, the language model may still generate a response that is not fully supported by the available policy content. This requires further evaluation and safeguards.
- **Missing information:** The assistant cannot reliably answer questions about policies or information that are not included in its document collection.

These are potential failure cases and areas for further testing; they should not be interpreted as failures already confirmed during the current test run.

## 5. Improvements

Several improvements could make the application more reliable and suitable for wider use.

- **Improve retrieval accuracy:** Experiment with chunk sizes, chunk overlap, embedding models, and retrieval settings to improve the relevance of retrieved policy sections.
- **Introduce retrieval evaluation:** Build a collection of representative employee questions with expected source sections to measure retrieval accuracy.
- **Strengthen answer grounding:** Add stricter checks to ensure that answers are supported by retrieved policy content and that the assistant declines to answer when sufficient evidence is unavailable.
- **Improve citation validation:** Verify that generated citations correspond to the actual retrieved documents and sections.
- **Expand automated testing:** Include tests for ambiguous questions, missing information, empty input, irrelevant retrieval results, and unsupported answers.
- **Improve production readiness:** Add structured logging, monitoring, authentication, and appropriate access controls.

## 6. Known Limitations

The current implementation has some limitations:

1. It relies on the quality, accuracy, and completeness of the supplied policy documents.
2. Retrieval is based on semantic similarity and may return irrelevant or partially relevant sections for ambiguous questions.
3. Only the three most relevant chunks are retrieved for each question, which may not be sufficient for questions requiring information from several sections.
4. The quality and completeness of generated answers depend on the language model and the context supplied to it.
5. The assistant cannot provide reliable answers about information that is absent from the policy documents.
6. Policy changes require restarting the application so that the documents and vector store can be reloaded.
7. The current implementation exposes an API and does not include a dedicated employee-facing interface, authentication, or role-based access control.

## Conclusion

This project demonstrates how document processing, semantic search, vector databases, language models, and REST APIs can be combined to build a policy question-answering system.

The implementation provides a working foundation for retrieving company policy information and returning answers with source citations. Further work will focus on improving retrieval accuracy, strengthening answer grounding, expanding evaluation, and preparing the application for production use.