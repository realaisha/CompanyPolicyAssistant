
from app.document_loader import load_documents


documents = load_documents("documents")

print(f"Total documents loaded: {len(documents)}")

for document in documents:
    print("\nSource:", document["source"])
    print("Text preview:", document["text"][:300])