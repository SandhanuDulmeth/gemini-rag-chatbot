# Gemini RAG Chatbot — Technical Documentation

> **Version:** 1.0.0  
> **Last Updated:** March 2026  
> **Author:** Sandhanu Dulmeth  

---

## Table of Contents

1. [Overview](#1-overview)
2. [Architecture](#2-architecture)
3. [Backend](#3-backend)
   - [FastAPI Application (`main.py`)](#31-fastapi-application-mainpy)
   - [RAG Service (`rag_service.py`)](#32-rag-service-rag_servicepy)
   - [API Reference](#33-api-reference)
4. [Frontend](#4-frontend)
   - [Component Structure](#41-component-structure)
   - [State Management](#42-state-management)
   - [API Integration](#43-api-integration)
5. [RAG Pipeline](#5-rag-pipeline)
   - [Document Ingestion](#51-document-ingestion)
   - [Embedding & Vector Store](#52-embedding--vector-store)
   - [Retrieval & Generation](#53-retrieval--generation)
6. [Configuration](#6-configuration)
   - [Environment Variables](#61-environment-variables)
   - [Model Configuration](#62-model-configuration)
7. [Dependencies](#7-dependencies)
8. [Development Guide](#8-development-guide)
9. [Deployment Considerations](#9-deployment-considerations)
10. [Known Limitations](#10-known-limitations)

---

## 1. Overview

The **Gemini RAG Chatbot** is a full-stack application that lets users upload PDF documents and have context-aware conversations powered by Google's Gemini 2.0 Flash model. It uses Retrieval-Augmented Generation (RAG) to ground AI responses in the content of uploaded documents rather than relying solely on the model's training data.

### How It Works (High Level)

```
User uploads PDF
       │
       ▼
PDF → Text Extraction (PyPDF) → Chunking (RecursiveCharacterTextSplitter)
       │
       ▼
Chunks → Embeddings (HuggingFace all-MiniLM-L6-v2) → InMemoryVectorStore
       │
       ▼
User asks a question
       │
       ▼
Question → Retriever (similarity search) → Relevant chunks
       │
       ▼
System Prompt + Context + Question → Gemini 2.0 Flash → Response
```

---

## 2. Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend (React)                     │
│                  http://localhost:5173                    │
│                                                          │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │ Sidebar  │  │  Chat Area   │  │   Input Bar       │  │
│  │ - Upload │  │  - Messages  │  │   - Text + Send   │  │
│  │ - Prompt │  │  - Animations│  │                    │  │
│  └──────────┘  └──────────────┘  └───────────────────┘  │
└──────────────────────┬──────────────────────────────────┘
                       │  HTTP (fetch)
                       ▼
┌─────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                       │
│                  http://localhost:8000                    │
│                                                          │
│  ┌─────────────┐   ┌────────────────────────────────┐   │
│  │  main.py    │──▶│       rag_service.py            │   │
│  │  - /upload  │   │  - PDF loading (PyPDF)          │   │
│  │  - /chat    │   │  - Text splitting (LangChain)   │   │
│  │  - CORS     │   │  - Embeddings (HuggingFace)     │   │
│  └─────────────┘   │  - Vector store (InMemoryVectorStore) │   │
│                     │  - RAG chain (LCEL)             │   │
│                     │  - Gemini generation            │   │
│                     └────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

- **Frontend** communicates with **Backend** over HTTP on `localhost`.
- **Backend** manages the entire RAG pipeline in-memory (no persistent database).
- **CORS** is enabled for all origins during development.

---

## 3. Backend

### 3.1 FastAPI Application (`main.py`)

The entry point for the backend. Responsibilities:

| Responsibility | Detail |
|---|---|
| **App initialization** | Creates a `FastAPI` instance and loads `.env` via `python-dotenv` |
| **CORS middleware** | Allows all origins (`*`) for local development |
| **RagService singleton** | One `RagService` instance is shared across all requests |
| **File handling** | Uploads are saved to a temp file, processed, then cleaned up |
| **Error handling** | Catches exceptions and returns `HTTP 500` with detail messages |

#### Routes

```python
@app.get("/")          # Health check
@app.post("/upload")   # PDF upload (multipart/form-data)
@app.post("/chat")     # Chat endpoint (JSON body)
```

#### Request/Response Models

**ChatRequest** (Pydantic):
```python
class ChatRequest(BaseModel):
    message: str                      # User's question
    history: List[dict] = []          # Chat history (currently unused in chain)
    system_prompt: Optional[str] = None  # Custom system prompt
```

**Upload Response:**
```json
{ "status": "success", "chunks": 42 }
```

**Chat Response:**
```json
{ "role": "assistant", "content": "Based on the document..." }
```

---

### 3.2 RAG Service (`rag_service.py`)

The core intelligence layer. This class manages the complete RAG lifecycle.

#### Class: `RagService`

| Attribute | Type | Purpose |
|---|---|---|
| `vector_store` | `InMemoryVectorStore \| None` | In-memory LangChain vector store |
| `retriever` | `VectorStoreRetriever \| None` | LangChain retriever wrapping the vector store |
| `chat_model` | `ChatGoogleGenerativeAI \| None` | Gemini 2.0 Flash chat model |
| `embeddings` | `HuggingFaceEmbeddings \| None` | Local sentence-transformer embedding model |

#### Methods

| Method | Description |
|---|---|
| `__init__()` | Initializes attributes; calls `setup_gemini()` if `GOOGLE_API_KEY` is set |
| `setup_gemini()` | Creates the Gemini chat model and HuggingFace embeddings |
| `ingest_pdf(file_path)` | Loads PDF → splits into chunks → embeds → stores in InMemoryVectorStore |
| `chat(message, history, system_prompt)` | Retrieves relevant chunks → builds LCEL chain → invokes Gemini → returns response |

#### LCEL Chain (LangChain Expression Language)

The chat method constructs this chain:

```python
rag_chain = (
    {"context": retriever | format_docs, "input": RunnablePassthrough()}
    | prompt_template
    | chat_model
    | StrOutputParser()
)
```

This means:
1. **Retrieve** — The user's message is sent to the retriever, which returns relevant document chunks
2. **Format** — Chunks are concatenated into a single context string
3. **Prompt** — Context + user input are inserted into a `ChatPromptTemplate`
4. **Generate** — Gemini produces a response
5. **Parse** — The output is extracted as a plain string

---

### 3.3 API Reference

#### `GET /`

Health check endpoint.

**Response:**
```json
{ "status": "ok", "service": "RAG Chat API" }
```

---

#### `POST /upload`

Upload and process a PDF document.

**Request:** `multipart/form-data`
| Field | Type | Required | Description |
|---|---|---|---|
| `file` | File (`.pdf`) | Yes | The PDF document to process |

**Success Response (200):**
```json
{
  "status": "success",
  "chunks": 42
}
```

**Error Response (500):**
```json
{
  "detail": "Error message here"
}
```

---

#### `POST /chat`

Send a chat message and receive an AI-generated response.

**Request:** `application/json`
```json
{
  "message": "What is the main topic of chapter 3?",
  "history": [],
  "system_prompt": "You are a helpful tutor."
}
```

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `message` | string | Yes | — | The user's question |
| `history` | array | No | `[]` | Previous messages (not used in current chain) |
| `system_prompt` | string | No | Built-in default | Custom system instructions |

**Success Response (200):**
```json
{
  "role": "assistant",
  "content": "Chapter 3 discusses..."
}
```

**Error Response (500):**
```json
{
  "detail": "Error message here"
}
```

> **Note:** If no PDF has been uploaded, the response content will be:  
> `"Please upload a PDF document first to start chatting."`

---

## 4. Frontend

### 4.1 Component Structure

The frontend is a single-page React application built with TypeScript and Vite.

```
App.tsx (single component)
├── Sidebar (left panel, hidden on mobile)
│   ├── Logo / Title
│   ├── PDF Upload Area (drag-to-click)
│   └── System Prompt Textarea
├── Chat Area (main panel)
│   ├── Empty State (Bot icon + prompt)
│   ├── Message List (animated with Framer Motion)
│   │   ├── User Message Bubble (right-aligned, accent color)
│   │   └── Assistant Message Bubble (left-aligned, surface color)
│   └── Loading Indicator (bouncing dots)
└── Input Bar (bottom, rounded pill shape)
    ├── Text Input
    └── Send Button
```

### 4.2 State Management

All state is managed via React `useState` hooks in `App.tsx`:

| State | Type | Purpose |
|---|---|---|
| `messages` | `Message[]` | Chat history (user + assistant messages) |
| `input` | `string` | Current text in the input field |
| `systemPrompt` | `string` | Custom system prompt text |
| `isLoading` | `boolean` | True while waiting for chat response |
| `isUploading` | `boolean` | True while PDF is being uploaded/processed |
| `uploadStatus` | `'idle' \| 'success' \| 'error'` | Upload result state |
| `fileName` | `string` | Name of the uploaded PDF |

### 4.3 API Integration

The frontend communicates with the backend using the native `fetch` API:

| Action | Endpoint | Method | Body |
|---|---|---|---|
| Upload PDF | `http://localhost:8000/upload` | POST | `FormData` with file |
| Send Message | `http://localhost:8000/chat` | POST | JSON `{ message, history, system_prompt }` |

**Keyboard shortcut:** Press `Enter` to send (hold `Shift+Enter` for newline — though the input is single-line).

---

## 5. RAG Pipeline

### 5.1 Document Ingestion

1. **Upload** — User selects a PDF via the frontend
2. **Temp Storage** — Backend saves the file to a temporary location
3. **PDF Parsing** — `PyPDFLoader` extracts text from each page
4. **Text Splitting** — `RecursiveCharacterTextSplitter` divides text into overlapping chunks:
   - **Chunk size:** 1,000 characters
   - **Chunk overlap:** 200 characters
5. **Cleanup** — Temporary file is deleted after processing

### 5.2 Embedding & Vector Store

- **Embedding Model:** `all-MiniLM-L6-v2` (via `HuggingFaceEmbeddings`)
  - Runs **locally** — no API calls, no rate limits
  - Produces 384-dimensional vectors
  - Downloaded automatically on first use (~80 MB)
- **Vector Store:** LangChain `InMemoryVectorStore` (in-memory)
  - No persistence — data is lost when the server restarts
  - This avoids Windows file-lock issues with SQLite

### 5.3 Retrieval & Generation

1. **Query Embedding** — The user's question is embedded using the same model
2. **Similarity Search** — `InMemoryVectorStore` returns the most relevant document chunks
3. **Prompt Construction** — A `ChatPromptTemplate` combines:
   - System prompt (custom or default)
   - Retrieved context
   - User's question
4. **Generation** — Gemini 2.0 Flash generates a response grounded in the context
5. **Output Parsing** — `StrOutputParser` extracts the plain text response

**Default System Prompt:**
> *"You are a helpful assistant. Use the provided context to answer the question. If the answer is not in the context, say so."*

---

## 6. Configuration

### 6.1 Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_gemini_api_key
```

| Variable | Required | Description |
|---|---|---|
| `GOOGLE_API_KEY` | Yes | Google AI Studio API key for Gemini access |

The key is loaded via `python-dotenv` at startup.

### 6.2 Model Configuration

These values are hardcoded in `rag_service.py` and can be modified:

| Setting | Current Value | Location |
|---|---|---|
| LLM Model | `gemini-2.0-flash` | `setup_gemini()` |
| LLM Temperature | `0.3` | `setup_gemini()` |
| Embedding Model | `all-MiniLM-L6-v2` | `setup_gemini()` |
| Chunk Size | `1000` | `ingest_pdf()` |
| Chunk Overlap | `200` | `ingest_pdf()` |

---

## 7. Dependencies

### Python (`requirements.txt`)

| Package | Purpose |
|---|---|
| `fastapi` | Web framework |
| `uvicorn` | ASGI server |
| `python-multipart` | File upload support for FastAPI |
| `langchain` | Core LangChain framework |
| `langchain-google-genai` | Google Gemini integration |
| `langchain-huggingface` | HuggingFace embeddings integration |
| `langchain-community` | Community integrations (document loaders, connectors, etc.) |
| `langchain-text-splitters` | Text chunking utilities |
| `sentence-transformers` | Local embedding models |
| `pypdf` | PDF text extraction |
| `python-dotenv` | `.env` file loading |
| `tiktoken` | Token counting for OpenAI-compatible tokenizers |

### Node.js (`frontend/package.json`)

| Package | Purpose |
|---|---|
| `react` / `react-dom` | UI framework (v19) |
| `framer-motion` | Animation library |
| `lucide-react` | Icon components |
| `clsx` + `tailwind-merge` | Conditional class utilities |
| `tailwindcss` | Utility-first CSS |
| `vite` | Build tool |
| `typescript` | Type checking |

---

## 8. Development Guide

### Running in Development

```bash
# Terminal 1 — Backend (auto-reloads on file changes)
python -m uvicorn backend.main:app --reload

# Terminal 2 — Frontend (Vite HMR)
cd frontend
npm run dev
```

### Interactive API Docs

With the backend running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Building the Frontend for Production

```bash
cd frontend
npm run build    # Output in frontend/dist/
npm run preview  # Preview the production build locally
```

### Linting

```bash
cd frontend
npm run lint     # ESLint with React + TypeScript rules
```

### Adding New Endpoints

1. Define a Pydantic model in `backend/main.py`
2. Add the route with `@app.post("/your-endpoint")`
3. Implement logic in `RagService` if it involves the RAG pipeline
4. Call the endpoint from `App.tsx` using `fetch()`

---

## 9. Deployment Considerations

| Area | Recommendation |
|---|---|
| **Python version** | Use 3.11 or 3.12 — LangChain/Pydantic do not fully support 3.14 |
| **CORS** | Replace `allow_origins=["*"]` with your production domain |
| **Vector persistence** | Switch from in-memory vector store to a persistent store for production |
| **File storage** | Use cloud storage (S3, GCS) instead of temp files for uploaded PDFs |
| **Authentication** | Add API key or OAuth authentication to protect endpoints |
| **Rate limiting** | Add rate limiting middleware to prevent abuse |
| **HTTPS** | Use a reverse proxy (Nginx, Caddy) with TLS in production |
| **Environment** | Use a proper secrets manager instead of `.env` files |

---

## 10. Known Limitations

1. **No document persistence** — Uploaded documents live in memory only. Restarting the server clears all data.
2. **Single document at a time** — Uploading a new PDF replaces the previous one.
3. **No chat history in chain** — The `history` field is sent but not incorporated into the RAG chain. Each question is treated independently.
4. **No streaming** — Responses are returned in full, not streamed token-by-token.
5. **Python 3.14 incompatibility** — Pydantic V1 (used by LangChain internals) warns about Python 3.14+. Use 3.11 or 3.12.
6. **No mobile sidebar** — The sidebar (upload + system prompt) is hidden on mobile viewports.
7. **PDF only** — Other document formats (DOCX, TXT, etc.) are not supported.
