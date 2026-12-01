"""Central configuration for the admission chatbot."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()

TCP_HOST = os.getenv("TCP_HOST", "127.0.0.1")
TCP_PORT = int(os.getenv("TCP_PORT", "5000"))
TCP_MAX_MESSAGE_BYTES = int(os.getenv("TCP_MAX_MESSAGE_BYTES", "16384"))

CHROMA_PATH = Path(os.getenv("CHROMA_PATH", str(BASE_DIR / "chroma_db")))
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

CHROMA_COLLECTION = "silicon_admission_bge"
# CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "silicon_admission_brochure")
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))
# Cosine distance is in [0, 2] in the usual case; lower is more similar.
# Set to 1.0 initially; tune after testing with the actual brochure.
RAG_MAX_DISTANCE = float(os.getenv("RAG_MAX_DISTANCE", "1.0"))

# PDF_PATH = Path(os.getenv("ADMISSION_PDF_PATH", str(BASE_DIR / "data" / "admission_brochure.pdf")))
MARKDOWN_PATH = Path(
    os.getenv(
        "ADMISSION_MARKDOWN_PATH",
        str(BASE_DIR / "data" / "admission_brochure.md")
    )
)