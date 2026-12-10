
from app.document_loader import load_documents
from app.text_chunker import chunk_documents
from app.embedding_generator import generate_embeddings


def test_embeddings():

    documents = load_documents("documents")

    chunks = chunk_documents(documents)

    embeddings = generate_embeddings(chunks)

    print("\nTotal chunks:", len(chunks))
    print("Embedding shape:", embeddings.shape)

    print("\nFirst embedding:")
    print(embeddings[0])

    print("\nEmbedding generation successful!")


if __name__ == "__main__":
    test_embeddings()
