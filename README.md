# Advanced RAG Chatbot

An advanced Retrieval-Augmented Generation chatbot for grounded question answering across one or more PDF documents. It extracts PDF text, creates semantic embeddings, stores chunks in FAISS, retrieves relevant evidence, and uses Llama 3.1 through Ollama.

## Features

- Multi-PDF upload, validation, deduplication, indexing, and deletion
- Page-preserving PDF text extraction and recursive chunking
- Sentence Transformer embeddings and persistent local FAISS storage
- Retrieval-grounded answers with filename and page citations
- Per-session conversational history
- FastAPI REST API and modern Streamlit interface
- Health and operational metrics endpoints
- Prompt-injection-resistant system instructions

## Architecture

```text
Streamlit -> FastAPI REST API -> Document/Chat Services
                                      |
                              PDF Loader + Chunker
                                      |
                           HuggingFace Embeddings
                                      |
                              FAISS Vector Store
                                      |
                        Retriever -> Llama 3.1 via Ollama
                                      |
                               Answer + Citations
```

## Technology Stack

- Python 3.11
- FastAPI, Uvicorn, Pydantic
- LangChain and LangChain Community
- Ollama with Llama 3.1
- Sentence Transformers and HuggingFace `all-MiniLM-L6-v2`
- FAISS
- PyPDF / PyMuPDF
- Streamlit
- pytest

## Folder Structure

```text
advanced-rag-chatbot/
├── backend/
│   ├── api/
│   ├── rag/
│   ├── services/
│   ├── schemas/
│   └── utils/
├── frontend/
├── data/
├── tests/
├── .env.example
├── requirements.txt
├── run.py
└── README.md
```

## Installation

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
cd advanced-rag-chatbot
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Adjust `.env` for your local paths, Ollama settings, chunk size, retrieval threshold, and upload limit.

### 3. Install Ollama and download Llama

Install Ollama from <https://ollama.com>, then run:

```powershell
ollama pull llama3.1:8b
ollama serve
```

## Running the Application

Terminal 1:

```powershell
python run.py
```

FastAPI documentation is available at `http://127.0.0.1:8000/docs`.

Terminal 2:

```powershell
streamlit run frontend/app.py
```

Streamlit will open at `http://localhost:8501`.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/documents/upload` | Upload and index a PDF |
| GET | `/api/v1/documents` | List indexed documents |
| DELETE | `/api/v1/documents/{document_id}` | Delete a document and its chunks |
| POST | `/api/v1/chat` | Generate a grounded answer |
| DELETE | `/api/v1/sessions/{session_id}` | Clear conversation history |
| GET | `/api/v1/health` | Backend, Ollama, and vector status |
| GET | `/api/v1/metrics` | Document, chunk, and latency metrics |

Example chat request:

```json
{
  "question": "What is the main conclusion?",
  "session_id": "session-123"
}
```

## Testing

The tests mock external embedding and LLM services:

```powershell
pytest -q
```

## Security and Privacy

- PDF filenames are sanitized and upload size is restricted.
- Path traversal is prevented by UUID-based stored filenames.
- Uploaded file content is never logged.
- Prompt document text is marked as untrusted context.
- `.env` and private document/index data are excluded from Git.
- FAISS deserialization is allowed only for an application-owned local index.

## Screenshots

Add screenshots of the Streamlit dashboard and citation display here.

## Future Improvements

- OCR for scanned PDFs
- User authentication and role-based document isolation
- PostgreSQL catalog and Redis session storage
- Hybrid dense/sparse retrieval
- Cross-encoder reranking
- Streaming answers
