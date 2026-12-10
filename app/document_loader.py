
from pathlib import Path


def extract_text_from_markdown(file_path):
    """Extract text from a Markdown document."""

    file_path = Path(file_path)

    text = file_path.read_text(encoding="utf-8")

    return text


def load_documents(folder_path):
    """Load all Markdown documents from a folder."""

    documents = []

    md_files = Path(folder_path).glob("*.md")

    for md_file in md_files:
        text = extract_text_from_markdown(md_file)

        documents.append({
            "source": md_file.name,
            "text": text
        })

    return documents
