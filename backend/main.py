from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
import shutil
import tempfile
from dotenv import load_dotenv
from .rag_service import RagService

# Load environment variables
load_dotenv()

app = FastAPI(title="RAG Chat API", description="API for RAG Chat with Gemini")

# Allow CORS for Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set to specific origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_service = RagService()

class ChatRequest(BaseModel):
    message: str
    history: List[dict] = []
    system_prompt: Optional[str] = None

@app.get("/")
def read_root():
    return {"status": "ok", "service": "RAG Chat API"}

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    try:
        # Save to temp file
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name
        
        try:
            result = await rag_service.ingest_pdf(tmp_path)
            return result
        finally:
            # Clean up temp file
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    except Exception as e:
        print(f"Error processing upload: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        response = await rag_service.chat(request.message, request.history, request.system_prompt)
        return {"role": "assistant", "content": response}
    except Exception as e:
        print(f"Error during chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
