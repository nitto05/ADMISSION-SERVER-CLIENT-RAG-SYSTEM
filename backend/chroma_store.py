
"""ChromaDB access and Markdown brochure retrieval.

Uses locally generated BGE embeddings for both documents
and incoming user queries.
"""

from functools import lru_cache
import chromadb

from backend.config import (
    CHROMA_PATH,
    CHROMA_COLLECTION,
    RAG_TOP_K,
    RAG_MAX_DISTANCE,
)

from backend.embedding_engine import embed_query


def get_client():
    """Create or retrieve the persistent ChromaDB client."""

    CHROMA_PATH.mkdir(parents=True, exist_ok=True)

    return chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )


@lru_cache(maxsize=1)
def get_collection():
    """Get or create the BGE embedding collection."""

    client = get_client()

    return client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        },
        metadata={
            "description": (
                "Silicon University admission brochure "
                "using local BGE embeddings"
            ),
            "embedding_model": "BAAI/bge-small-en-v1.5",
            "embedding_dimension": 384,
        },
    )


def collection_status():
    """Return the current ChromaDB collection status."""

    try:
        collection = get_collection()
        count = collection.count()

        return {
            "ready": count > 0,
            "count": count,
            "name": collection.name,
        }

    except Exception as exc:

        return {
            "ready": False,
            "count": 0,
            "name": CHROMA_COLLECTION,
            "error": str(exc),
        }


def retrieve_context(query: str, top_k: int | None = None):
    """Retrieve relevant brochure chunks using BGE query embeddings."""

    query = (query or "").strip()

    if not query:
        return []

    collection = get_collection()

    if collection.count() == 0:
        return []

    # Determine the number of results to retrieve.
    k = max(
        1,
        min(top_k or RAG_TOP_K, collection.count())
    )

    # Generate the query embedding using the same BGE model
    # that was used during document ingestion.
    query_embedding = embed_query(query)

    # Search ChromaDB using the supplied embedding.
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    documents = (result.get("documents") or [[]])[0]
    metadatas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]

    matches = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances,
    ):

        if not document:
            continue

        distance = (
            float(distance)
            if distance is not None
            else None
        )

        # Ignore results that are too dissimilar.
        if (
            distance is not None
            and distance > RAG_MAX_DISTANCE
        ):
            continue

        metadata = metadata or {}

        matches.append({
            "content": document,
            "source": metadata.get(
                "source",
                "admission_brochure.md"
            ),
            "page": metadata.get("page", "?"),
            "section": metadata.get("section", "General"),
            "chunk": metadata.get("chunk", "?"),
            "distance": distance,
        })

    return matches


def format_context(matches):
    """Format retrieved Markdown chunks for the Groq LLM."""

    if not matches:
        return ""

    parts = []

    for index, item in enumerate(matches, start=1):

        parts.append(
            f"[Source {index}: {item['source']}]\n"
            f"[Section: {item['section']}]\n"
            f"[Page: {item['page']}]\n"
            f"{item['content']}"
        )

    return "\n\n".join(parts)
