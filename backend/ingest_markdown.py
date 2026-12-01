
"""Read the admission Markdown file and ingest it into ChromaDB
using locally generated BGE embeddings.
"""

import re
import hashlib

from backend.config import MARKDOWN_PATH
from backend.chroma_store import get_collection
from backend.embedding_engine import embed_documents


CHUNK_SIZE = 1200
CHUNK_OVERLAP = 150


def read_markdown():
    """Read the Markdown brochure."""

    if not MARKDOWN_PATH.exists():
        raise FileNotFoundError(
            f"Markdown file not found: {MARKDOWN_PATH}"
        )

    return MARKDOWN_PATH.read_text(encoding="utf-8")


def split_text(text):
    """Split text into chunks with overlap."""

    text = text.strip()

    if not text:
        return []

    if len(text) <= CHUNK_SIZE:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        # Prefer breaking at a newline.
        if end < len(text):
            newline = text.rfind("\n", start, end)

            if newline > start:
                end = newline

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(end - CHUNK_OVERLAP, start + 1)

    return chunks


def parse_markdown(markdown):
    """Extract page-wise and section-wise content."""

    pages = []
    current_page = 1
    current_section = "General"
    current_lines = []

    for line in markdown.splitlines():

        # Detect page markers.
        page_match = re.match(
            r"<!--\s*PAGE:\s*(\d+)\s*-->",
            line.strip()
        )

        if page_match:

            if current_lines:
                pages.append({
                    "page": current_page,
                    "section": current_section,
                    "text": "\n".join(current_lines).strip()
                })

            current_page = int(page_match.group(1))
            current_lines = []
            continue

        # Detect Markdown headings.
        heading_match = re.match(
            r"^\s{0,3}#{1,6}\s+(.+)",
            line
        )

        if heading_match:
            current_section = heading_match.group(1).strip()

        current_lines.append(line)

    # Save remaining content.
    if current_lines:
        pages.append({
            "page": current_page,
            "section": current_section,
            "text": "\n".join(current_lines).strip()
        })

    return pages


def prepare_chunks(pages):
    """Create chunks with page and section metadata."""

    documents = []
    metadatas = []
    ids = []

    chunk_number = 0

    for page_data in pages:

        page = page_data["page"]
        section = page_data["section"]
        text = page_data["text"]

        if not text:
            continue

        # Include section name in the document text.
        section_text = f"Section: {section}\n\n{text}"

        chunks = split_text(section_text)

        for chunk in chunks:

            chunk_number += 1

            documents.append(chunk)

            metadatas.append({
                "source": MARKDOWN_PATH.name,
                "page": page,
                "section": section,
                "chunk": chunk_number,
            })

            # Generate a deterministic unique ID.
            chunk_hash = hashlib.md5(
                chunk.encode("utf-8")
            ).hexdigest()

            ids.append(
                f"markdown_{page}_{chunk_number}_{chunk_hash}"
            )

    return documents, metadatas, ids


def ingest():
    """Generate local embeddings and store chunks in ChromaDB."""

    print("=" * 55)
    print("SILICON ADMISSION - MARKDOWN INGESTION")
    print("=" * 55)

    # 1. Read Markdown.
    print("\n[1/5] Reading Markdown brochure...")

    markdown = read_markdown()

    # 2. Parse pages and sections.
    print("\n[2/5] Parsing pages and sections...")

    pages = parse_markdown(markdown)

    total_pages = len(set(p["page"] for p in pages))

    print(f"Pages detected: {total_pages}")

    # 3. Prepare chunks.
    print("\n[3/5] Preparing document chunks...")

    documents, metadatas, ids = prepare_chunks(pages)

    if not documents:
        raise ValueError(
            "No content found in the Markdown file."
        )

    print(f"Total chunks prepared: {len(documents)}")

    # 4. Generate local embeddings.
    print("\n[4/5] Generating local BGE embeddings...")

    embeddings = embed_documents(documents)

    if len(embeddings) != len(documents):
        raise ValueError(
            "Embedding count does not match document count."
        )

    if not embeddings:
        raise ValueError("No embeddings were generated.")

    embedding_dimension = len(embeddings[0])

    print("Embedding generation completed.")
    print(f"Embedding dimension: {embedding_dimension}")

    # 5. Store embeddings in ChromaDB.
    print("\n[5/5] Storing vectors in ChromaDB...")

    collection = get_collection()

    # Remove existing records from this source only.
    collection.delete(
        where={"source": MARKDOWN_PATH.name}
    )

    # Explicitly provide embeddings.
    # ChromaDB will NOT generate its own document embeddings.
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    print("\n" + "=" * 55)
    print("INGESTION COMPLETED SUCCESSFULLY!")
    print("=" * 55)

    print(f"Source file       : {MARKDOWN_PATH.name}")
    print(f"Pages processed   : {total_pages}")
    print(f"Chunks added      : {len(documents)}")
    print(f"Embedding size    : {embedding_dimension}")
    print(f"Collection        : {collection.name}")
    print(f"Total records     : {collection.count()}")

    print("=" * 55)


if __name__ == "__main__":
    ingest()
