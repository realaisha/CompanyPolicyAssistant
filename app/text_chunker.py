
import re


def split_long_text(text, max_size, overlap):
    """Split long text at word boundaries."""

    words = text.split()
    parts = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if len(candidate) <= max_size:
            current = candidate
        else:
            if current:
                parts.append(current)

            previous_words = current.split()
            overlap_text = []

            for previous_word in reversed(previous_words):
                candidate_overlap = " ".join(
                    [previous_word] + overlap_text
                )

                if len(candidate_overlap) > overlap:
                    break

                overlap_text.insert(0, previous_word)

            current = " ".join(overlap_text + [word])

    if current:
        parts.append(current)

    return parts


def chunk_documents(documents, chunk_size=500, overlap=50):

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk_size or overlap.")

    chunks = []

    for document in documents:

        content = document["text"]

        # Identify Markdown headings
        lines = content.splitlines()

        sections = []
        current_section = "Introduction"
        current_content = []

        for line in lines:

            heading_match = re.match(r"^(#{1,6})\s+(.+)", line.strip())

            if heading_match:

                if current_content:
                    sections.append({
                        "section": current_section,
                        "content": "\n".join(current_content).strip()
                    })

                current_section = heading_match.group(2).strip()
                current_content = [line.strip()]

            else:
                current_content.append(line.strip())

        if current_content:
            sections.append({
                "section": current_section,
                "content": "\n".join(current_content).strip()
            })

        # Process each section
        for section in sections:

            section_name = section["section"]
            section_content = section["content"]

            if not section_content:
                continue

            if len(section_content) <= chunk_size:

                chunks.append({
                    "doc_id": document["source"],
                    "source": document["source"],
                    "section": section_name,
                    "text": section_content
                })

            else:

                # Preserve heading in every chunk
                heading_match = re.match(
                    r"^(#{1,6}\s+.+?)(?:\n|$)",
                    section_content
                )

                heading = (
                    heading_match.group(1)
                    if heading_match else ""
                )

                body = (
                    section_content[len(heading):].strip()
                    if heading else section_content
                )

                available_size = chunk_size - len(heading) - 2

                if available_size <= 0:
                    raise ValueError(
                        f"Heading too long in {document['doc_id']}"
                    )

                body_parts = split_long_text(
                    body,
                    available_size,
                    overlap
                )

                for part in body_parts:

                    chunk_content = (
                        f"{heading}\n\n{part}"
                        if heading else part
                    )

                    chunks.append({
                        "doc_id": document["source"],
                        "source": document["source"],
                        "section": section_name,
                        "text": chunk_content
                    })

    return chunks
