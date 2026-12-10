
from app.document_loader import load_documents
from app.text_chunker import chunk_documents


documents = load_documents("documents")

chunks = chunk_documents(documents)

print(f"Total documents: {len(documents)}")
print(f"Total chunks: {len(chunks)}")

for index, chunk in enumerate(chunks):

    assert len(chunk["text"]) <= 500, (
        f"Chunk {index + 1} exceeds the limit"
    )

    assert chunk["doc_id"], "Missing document ID"
    assert chunk["section"], "Missing section name"

    print(f"\nChunk {index + 1}")
    print(f"Source: {chunk['doc_id']}")
    print(f"Section: {chunk['section']}")
    print(f"Characters: {len(chunk['text'])}")
    print(f"Content:\n{chunk['text']}")

print("\nAll chunking checks passed!")
