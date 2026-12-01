
"""Local embedding engine using BGE Small English v1.5."""

from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"

# Load the model once and reuse it.
_model = None


def get_embedding_model():
    global _model

    if _model is None:
        print("Loading local embedding model...")
        _model = SentenceTransformer(MODEL_NAME)
        print("Embedding model loaded successfully.")

    return _model


def embed_documents(documents):
    """Generate embeddings for brochure chunks."""
    model = get_embedding_model()

    embeddings = model.encode(
        documents,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embeddings.tolist()


def embed_query(query):
    """Generate an embedding for a user's question."""
    model = get_embedding_model()

    query = (
        "Represent this sentence for searching relevant passages: "
        + query
    )

    embedding = model.encode(
        query,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embedding.tolist()
