# Gemini RAG Chatbot 🤖

A premium Retrieval-Augmented Generation (RAG) chat application powered by Google Gemini 2.0. Upload PDFs and chat with an AI that understands your documents!

## ✨ Features

- 📄 **PDF Upload & Processing**: Upload any PDF and the AI will index it
- 🎨 **Premium Dark UI**: Beautiful, modern interface with smooth animations
- ⚡ **Local Embeddings**: No quotas - uses local sentence transformers
- 🔧 **Custom System Prompts**: Configure the AI's behavior and personality
- 💬 **Context-Aware Chat**: AI responses are grounded in your uploaded documents

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Node.js 16+
- Google Gemini API Key ([Get one free](https://aistudio.google.com/))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/geminai-rag-chatbot.git
cd geminai-rag-chatbot
```

2. **Set up the Backend**
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

3. **Set up the Frontend**
```bash
cd frontend
npm install
cd ..
```

4. **Configure API Key**
```bash
# Copy the example env file
copy .env.example .env

# Edit .env and add your Gemini API key
# GOOGLE_API_KEY=your_actual_api_key_here
```

### Running the App

Open **two terminals**:

**Terminal 1 - Backend:**
```bash
.\venv\python.exe -m uvicorn backend.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Then open **http://localhost:5173** in your browser!

## 🎯 Usage

1. **Upload a PDF**: Click the upload area in the sidebar
2. **Set System Prompt** (optional): Customize AI behavior (e.g., "You are a helpful tutor")
3. **Ask Questions**: Chat about the content in your PDF!

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **LangChain**: RAG orchestration
- **Google Gemini 2.0 Flash**: Latest AI model
- **HuggingFace Embeddings**: Local, free text embeddings
- **ChromaDB**: Vector database

### Frontend
- **React + TypeScript**: UI framework
- **Vite**: Build tool
- **Tailwind CSS**: Styling
- **Framer Motion**: Animations

## 📝 License

MIT

## 🤝 Contributing

Contributions welcome! Feel free to open issues or PRs.
