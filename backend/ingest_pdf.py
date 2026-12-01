"""Extract, chunk, and index the admission brochure PDF in ChromaDB.

Run from the project root:
    python -m backend.ingest_pdf
"""
import hashlib
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF

from backend.config import PDF_PATH
from backend.chroma_store import get_collection

CHUNK_SIZE = 1000       # characters; tune after inspecting extracted text
CHUNK_OVERLAP = 180     # overlap helps preserve context at chunk boundaries
BATCH_SIZE = 100


def split_text(text: str, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks, preferring paragraph/sentence boundaries."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            # Prefer a nearby natural boundary without producing tiny chunks.
            boundary = max(text.rfind(". ", start + chunk_size // 2, end),
                           text.rfind("; ", start + chunk_size // 2, end),
                           text.rfind(" ", start + chunk_size // 2, end))
            if boundary > start:
                end = boundary + 1
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def extract_pdf_chunks(pdf_path: Path):
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"Admission brochure not found: {pdf_path}\n"
            "Place your PDF at data/admission_brochure.pdf or set ADMISSION_PDF_PATH in .env."
        )
    all_docs, all_meta, all_ids = [], [], []
    pdf = fitz.open(pdf_path)
    try:
        for page_index, page in enumerate(pdf):
            page_text = page.get_text("text")
            for chunk_index, chunk in enumerate(split_text(page_text), start=1):
                # Stable IDs for the same PDF content/page/chunk.
                digest = hashlib.sha1(chunk.encode("utf-8")).hexdigest()[:10]
                record_id = f"p{page_index + 1}-c{chunk_index}-{digest}"
                all_docs.append(chunk)
                all_meta.append({
                    "source": pdf_path.name,
                    "page": page_index + 1,
                    "chunk": chunk_index,
                })
                all_ids.append(record_id)
    finally:
        pdf.close()
    return all_docs, all_meta, all_ids


def ingest_pdf():
    documents, metadatas, ids = extract_pdf_chunks(PDF_PATH)
    if not documents:
        raise ValueError(
            "No selectable text was extracted from the PDF. "
            "If it is a scanned brochure, OCR will be needed before ingestion."
        )

    collection = get_collection()
    # Remove previous chunks from this same source before re-indexing it,
    # so changed brochures do not leave stale passages behind.
    try:
        collection.delete(where={"source": PDF_PATH.name})
    except Exception:
        pass

    for start in range(0, len(documents), BATCH_SIZE):
        end = start + BATCH_SIZE
        collection.add(
            ids=ids[start:end],
            documents=documents[start:end],
            metadatas=metadatas[start:end],
        )

    print("\nPDF ingestion completed successfully.")
    print(f"PDF: {PDF_PATH}")
    print(f"Pages processed: {len(set(m['page'] for m in metadatas))}")
    print(f"Chunks stored: {len(documents)}")
    print(f"Chroma collection: {collection.name}")
    print(f"Total collection records: {collection.count()}")


if __name__ == "__main__":
    try:
        ingest_pdf()
    except Exception as exc:
        print(f"[INGESTION ERROR] {exc}", file=sys.stderr)
        raise SystemExit(1)
