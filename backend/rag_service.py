import os
# from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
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
        self.model_candidates = self._load_model_candidates()
        self.model_index = 0
        self.current_model = None
        # Initialize Gemini if key is present
        if os.getenv("GOOGLE_API_KEY"):
            try:
                self.setup_gemini()
            except Exception as e:
                print(f"Error initializing Gemini: {e}")

    def _load_model_candidates(self):
        default_models = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]
        models_from_list = os.getenv("GEMINI_MODELS", "")
        explicit_model = os.getenv("GEMINI_MODEL", "")

        candidates = []

        if explicit_model.strip():
            candidates.append(explicit_model.strip())

        if models_from_list.strip():
            candidates.extend([model.strip() for model in models_from_list.split(",") if model.strip()])

        if not candidates:
            candidates = default_models

        deduped = []
        seen = set()
        for model in candidates:
            if model not in seen:
                deduped.append(model)
                seen.add(model)

        return deduped

    def _is_quota_error(self, error_message: str):
        normalized = error_message.lower()
        return (
            "resource_exhausted" in normalized
            or "quota exceeded" in normalized
            or "429" in normalized
            or "rate limit" in normalized
        )

    def _switch_to_next_model(self):
        if self.model_index + 1 >= len(self.model_candidates):
            return False

        self.model_index += 1
        self.setup_gemini(self.model_candidates[self.model_index])
        return True

    def setup_gemini(self, model_name: str = None):
        print("Setting up Gemini components...")
        model_to_use = model_name or self.model_candidates[self.model_index]
        self.chat_model = ChatGoogleGenerativeAI(model=model_to_use, temperature=0.3)
        self.current_model = model_to_use
        # Use simple local embeddings to avoid Rate Limits (429)
        if not self.embeddings:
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
        
        # Create in-memory vector store (ephemeral)
        self.vector_store = InMemoryVectorStore.from_documents(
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

        def build_chain():
            return (
                {"context": self.retriever | format_docs, "input": RunnablePassthrough()}
                | prompt
                | self.chat_model
                | StrOutputParser()
            )

        rag_chain = build_chain()
        
        try:
            response = await rag_chain.ainvoke(message)
            return response
        except Exception as e:
            error_message = str(e)

            if self._is_quota_error(error_message):
                switched = False
                try:
                    switched = self._switch_to_next_model()
                except Exception as switch_error:
                    print(f"Error switching Gemini model: {switch_error}")

                if switched:
                    try:
                        retry_chain = build_chain()
                        return await retry_chain.ainvoke(message)
                    except Exception as retry_error:
                        retry_error_message = str(retry_error)
                        if self._is_quota_error(retry_error_message):
                            return (
                                "Gemini API quota is currently exhausted for available models. "
                                "Enable billing or set GEMINI_MODEL/GEMINI_MODELS in your .env to a model with active quota, "
                                "then retry after the cooldown window."
                            )
                        print("Error generating response after model fallback:")
                        print(traceback.format_exc())
                        return f"Error: {retry_error_message}"

                return (
                    f"Gemini API quota exceeded for model '{self.current_model}'. "
                    "Enable billing or configure GEMINI_MODEL/GEMINI_MODELS in your .env, "
                    "then retry after about a minute."
                )

            print("Error generating response:")
            block = traceback.format_exc()
            print(block)
            return f"Error: {error_message}"
