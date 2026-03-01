# Gemini RAG Chatbot 🤖

A premium **Retrieval-Augmented Generation (RAG)** chat application powered by **Google Gemini 2.0 Flash**. Upload PDF documents and have context-aware conversations with an AI that truly understands your content.

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue?logo=python)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-latest-009688?logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **PDF Upload & Processing** | Upload any PDF — the app splits, embeds, and indexes it automatically |
| 💬 **Context-Aware Chat** | AI responses are grounded in your uploaded documents via RAG |
| ⚡ **Local Embeddings** | Uses HuggingFace `all-MiniLM-L6-v2` — no external embedding API quotas |
| 🔧 **Custom System Prompts** | Configure the AI's behavior and personality per session |
| 🎨 **Premium Dark UI** | Beautiful dark-themed interface with Framer Motion animations |
| 🔄 **Hot Reload** | Both backend (uvicorn `--reload`) and frontend (Vite HMR) support live reload |

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|---|---|
| **FastAPI** | Async Python web framework with automatic OpenAPI docs |
| **LangChain + LCEL** | RAG orchestration and chain composition |
| **Google Gemini 2.0 Flash** | Large language model for generation |
| **HuggingFace Embeddings** | Local sentence-transformer embeddings (`all-MiniLM-L6-v2`) |
| **LangChain InMemoryVectorStore** | In-memory vector store for document retrieval |
| **PyPDF** | PDF parsing and text extraction |

### Frontend
| Technology | Purpose |
|---|---|
| **React 19 + TypeScript** | UI framework with type safety |
| **Vite 7** | Lightning-fast build tool with HMR |
| **Tailwind CSS 3** | Utility-first styling |
| **Framer Motion** | Smooth animations and transitions |
| **Lucide React** | Icon library |

---

## 📋 Prerequisites

- **Python 3.11 or 3.12** (3.14 is **not** supported by LangChain/Pydantic yet)
- **Node.js 18+** and npm
- **Google Gemini API Key** — [Get one free at Google AI Studio](https://aistudio.google.com/)

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/SandhanuDulmeth/gemini-rag-chatbot.git
cd gemini-rag-chatbot
```

### 2. Backend Setup

```bash
# Create and activate virtual environment
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (CMD)
.\venv\Scripts\activate.bat

# macOS / Linux
source venv/bin/activate

# Install Python dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cd ..
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash
# Optional: fallback order if the first model is unavailable or quota-limited
GEMINI_MODELS=gemini-2.0-flash,gemini-1.5-flash
```

### 5. Run the Application

Open **two terminals** from the project root:

**Terminal 1 — Backend (port 8000):**
```bash
# Activate venv first, then:
python -m uvicorn backend.main:app --reload
```

**Terminal 2 — Frontend (port 5173):**
```bash
cd frontend
npm run dev
```

Open **http://localhost:5173** in your browser.

---

## 🎯 Usage

1. **Upload a PDF** — Click the upload area in the sidebar and select a `.pdf` file
2. **Set a System Prompt** *(optional)* — Customize AI behavior (e.g., *"You are a strict tutor. Only answer from the document."*)
3. **Ask Questions** — Type your question and press Enter. The AI will answer using your document as context.

---

## 📁 Project Structure

```
gemini-rag-chatbot/
├── backend/
│   ├── __init__.py          # Package init
│   ├── main.py              # FastAPI app, routes (/upload, /chat)
│   └── rag_service.py       # RAG pipeline (ingest, embed, retrieve, generate)
├── frontend/
│   ├── src/
│   │   ├── App.tsx           # Main chat UI component
│   │   ├── main.tsx          # React entry point
│   │   ├── App.css           # Component styles
│   │   ├── index.css         # Global / Tailwind styles
│   │   └── lib/utils.ts      # Utility functions (cn)
│   ├── index.html            # HTML entry point
│   ├── package.json          # Node dependencies & scripts
│   ├── vite.config.ts        # Vite configuration
│   ├── tailwind.config.js    # Tailwind CSS configuration
│   └── tsconfig.json         # TypeScript configuration
├── .env                      # Environment variables (create manually)
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check — returns `{ status: "ok" }` |
| `POST` | `/upload` | Upload a PDF file (multipart form) |
| `POST` | `/chat` | Send a chat message with optional history and system prompt |

> Full interactive API docs available at **http://localhost:8000/docs** when the backend is running.

---

## ⚠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'langchain_huggingface'` | Run `python -m pip install -r requirements.txt` with venv activated |
| `'.\venv\python.exe' is not recognized` | Use `python` directly (venv must be activated) or `.\venv\Scripts\python.exe` |
| Pydantic V1 / Python 3.14 warning | Use Python 3.11 or 3.12 — LangChain does not fully support 3.14 yet |
| PowerShell script execution policy error | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| CORS errors in browser | Ensure the backend is running on port 8000 |
| Gemini `429 RESOURCE_EXHAUSTED` quota errors | Wait for retry window, enable billing, or set `GEMINI_MODEL`/`GEMINI_MODELS` to models with available quota |

---

## 📝 License

This project is licensed under the [MIT License](LICENSE).

---

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
