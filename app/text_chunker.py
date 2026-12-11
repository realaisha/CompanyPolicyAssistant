import re

SECTION_HEADING = re.compile(r"^##\s+(\d+)\.\s+(.+)$")


def chunk_documents(documents):
    """One chunk per numbered '## N. Title' section.

    The policy sections are short, so no further splitting is needed.
    Text above the first section (disclaimer, version line) is skipped.
    """

    chunks = []

    for document in documents:
        doc_id = document["source"].removesuffix(".md")
        title = doc_id
        current = None

        for line in document["text"].splitlines():
            line = line.strip()
            heading = SECTION_HEADING.match(line)

            if heading:
                current = {
                    "source": document["source"],
                    "doc_id": doc_id,
                    "number": heading.group(1),
                    "section": f"{heading.group(1)}. {heading.group(2)}",
                    "title": title,
                    "lines": []
                }
                chunks.append(current)
            elif line.startswith("# "):
                title = line[2:].strip()
            elif line and current:
                current["lines"].append(line)

    for chunk in chunks:
        # "text" is what gets embedded: titles help retrieval.
        chunk["text"] = "\n".join(
            [f"{chunk['title']} - {chunk['section']}"] + chunk["lines"]
        )

    return chunks
