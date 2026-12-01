# Silicon University Admission Chatbot — Streamlit + TCP + ChromaDB RAG

A basic client-server admission chatbot. Streamlit provides the browser UI, a Python TCP client communicates with a multithreaded TCP server, ChromaDB retrieves relevant passages from an admission brochure, and Groq generates a grounded answer.

## Architecture

```text
Student browser
    |
    v
Streamlit frontend (frontend/app.py)
    |
    v
TCP client (backend/tcp_client.py)
    |
    | newline-delimited JSON over TCP
    v
TCP server (backend/server.py) -- thread per client
    |
    v
Client handler (backend/client_handler.py)
    |
    +--> ChromaDB retrieval (backend/chroma_store.py)
    |       ^
    |       | PDF chunks + embeddings
    |   ingest_pdf.py <-- data/admission_brochure.pdf
    |
    +--> Groq API (backend/groq_engine.py)
            |
            v
       Answer + source page metadata
```

Chroma uses a local persistent database directory (`chroma_db/`). This starter uses Chroma's default embedding function, so Chroma embeds both documents and queries. The collection uses cosine distance. The database is local; no separate Chroma server is required for this single-machine setup.

## Requirements

- Python 3.10+ (Python 3.11 or 3.12 is a good choice for a fresh environment)
- A Groq API key
- Internet access for installing Python packages and calling Groq
- The official admission brochure PDF

## 1. Open the project and create a virtual environment

Run commands from the project root (`Client-Server_CHATBOT`).

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Configure Groq

Copy `.env.example` to `.env` and set your own key:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Use a model ID currently available to your Groq account. Never share or commit `.env`.

## 3. Add the admission brochure

Place the PDF at:

```text
data/admission_brochure.pdf
```

The PDF is not included in this ZIP because the brochure has not been supplied with the project. If you use a scanned PDF, ordinary text extraction may not work and OCR will be needed.

## 4. Build the ChromaDB collection (one-time per brochure version)

```bash
python -m backend.ingest_pdf
```

The script extracts text page by page, creates overlapping chunks, and adds them to the persistent `silicon_admission_brochure` collection. Metadata records the PDF filename, page number, and chunk number. Re-running ingestion replaces the existing chunks for that same filename to avoid stale passages.

## 5. Start the TCP server

Open Terminal 1 at the project root:

```bash
python -m backend.server
```

The server listens on `127.0.0.1:5000` and handles each connected client in a separate thread.

## 6. Start Streamlit

Open Terminal 2 at the project root, activate the same virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

## 7. Test questions

- What are the eligibility criteria for B.Tech?
- Which documents are required during admission?
- What scholarship details are given in the brochure?
- Explain the admission process.

Answers are based on retrieved brochure chunks. Source filename and page number are shown below answers when retrieval returns them. Verify current deadlines and policy changes with the university's latest official notices.

## Project structure

```text
Client-Server_CHATBOT/
├── backend/
│   ├── config.py
│   ├── server.py
│   ├── client_handler.py
│   ├── tcp_client.py
│   ├── tcp_test_client.py
│   ├── chroma_store.py
│   ├── ingest_pdf.py
│   └── groq_engine.py
├── frontend/
│   └── app.py
├── data/
│   └── README.txt
├── chroma_db/
│   └── .gitkeep
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Notes and limitations

- The original `admission_data.json` is retained as a reference from the supplied project, but the new RAG answer path uses the brochure indexed in ChromaDB.
- This is a local, single-machine development setup. For multiple machines, the TCP server and Chroma database need to be hosted on a reachable server, with appropriate network security.
- Do not expose the TCP port or a Chroma server publicly without authentication, access controls, and network security.
- The chatbot has no access to Silicon University's private ERP, applicant records, payment status, or internal databases.
- If retrieval returns no sufficiently close passage, the assistant is instructed not to invent institution-specific facts.
- The initial `RAG_MAX_DISTANCE=1.0` is a starting threshold, not a universal relevance value. Tune it using real brochure questions and observed distances.

## Troubleshooting

**`ConnectionRefusedError` in Streamlit:** Start `python -m backend.server` first and confirm port 5000 is free.

**`No module named chromadb` / `streamlit`:** Activate the project's virtual environment and run `pip install -r requirements.txt`.

**No chunks extracted:** Confirm the PDF path and whether the PDF contains selectable text. Scanned pages require OCR.

**No relevant passages:** Check that ingestion completed, the collection count is nonzero, and tune `RAG_MAX_DISTANCE` after reviewing returned distances.

**Groq error:** Verify `GROQ_API_KEY` and `GROQ_MODEL` in `.env` and confirm the model is available to your account.
