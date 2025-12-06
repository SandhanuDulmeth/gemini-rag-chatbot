import os
# from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain.chains import create_retrieval_chain
# from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import PyPDFLoader

class RagService:
    def __init__(self):
        self.vector_store = None
        self.retriever = None
        self.chat_model = None
        self.embeddings = None
        # Initialize Gemini if key is present
        if os.getenv("GOOGLE_API_KEY"):
            try:
                self.setup_gemini()
            except Exception as e:
                print(f"Error initializing Gemini: {e}")

    def setup_gemini(self):
        print("Setting up Gemini components...")
        self.chat_model = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)
        # Use simple local embeddings to avoid Rate Limits (429)
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    async def ingest_pdf(self, file_path: str):
        if not self.chat_model:
            self.setup_gemini()
        
        print(f"Loading PDF from {file_path}")
        loader = PyPDFLoader(file_path)
        docs = loader.load()
        
        print(f"Splitting {len(docs)} pages...")
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        splits = text_splitter.split_documents(docs)
        
        print(f"Creating embeddings for {len(splits)} chunks...")
        
        # Use in-memory Vector Store to avoid Windows file lock issues
        # persist_dir = "./chroma_db"
        # if os.path.exists(persist_dir):
        #     shutil.rmtree(persist_dir)
            
        # Create Vector Store (ephemeral)
        self.vector_store = Chroma.from_documents(
            documents=splits, 
            embedding=self.embeddings
        )
        self.retriever = self.vector_store.as_retriever()
        
        return {"status": "success", "chunks": len(splits)}

    async def chat(self, message: str, history: list, system_prompt: str = ""):
        if not self.retriever:
            return "Please upload a PDF document first to start chatting."
            
        system_prompt_text = system_prompt
        if not system_prompt_text:
            system_prompt_text = "You are a helpful assistant. Use the provided context to answer the question. If the answer is not in the context, say so."
        
        from langchain_core.runnables import RunnablePassthrough
        from langchain_core.output_parsers import StrOutputParser
        import traceback

        print(f"Generating response for: {message}")
        
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        # Define prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt_text + "\n\nContext:\n{context}"),
            ("user", "{input}"),
        ])
        
        # Define Chain using LCEL
        rag_chain = (
            {"context": self.retriever | format_docs, "input": RunnablePassthrough()}
            | prompt
            | self.chat_model
            | StrOutputParser()
        )
        
        try:
            response = await rag_chain.ainvoke(message)
            return response
        except Exception as e:
            print("Error generating response:")
            block = traceback.format_exc()
            print(block)
            return f"Error: {str(e)}"
