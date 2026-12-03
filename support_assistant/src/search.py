import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from support_assistant.src.vector_stors import FaissVectorStore

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


class RagSearch:
    def __init__(self, persist_dir: str | Path | None = None, embedding_model: str = "all-MiniLM-L6-v2", llm_model: str = "qwen/qwen3.8-27b"):
        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY is missing from environment or .env")

        store_dir = Path(persist_dir) if persist_dir is not None else BASE_DIR / "faiss_store"
        self.vector_store = FaissVectorStore(persist_dir=str(store_dir), embedding_model=embedding_model)
        # load or build the vector store
        faiss_path = store_dir / "faiss_index.index"
        metadata_path = store_dir / "metadata.pkl"
        if not (faiss_path.exists() and metadata_path.exists()):
            from support_assistant.src.data_loader import load_all_documents

            documents = load_all_documents(str(BASE_DIR / "docs"))
            if not documents:
                raise FileNotFoundError(f"No supported policy documents found in {BASE_DIR / 'docs'}")
            self.vector_store.build_vectorstore(documents)
        else:
            self.vector_store.load()
        self.llm = ChatGroq(api_key=groq_api_key, model=llm_model)
        print(f"Groq LLM model initialized : {llm_model}")

    def search_and_summarize(self, query: str, top_k: int = 5) -> str:
        results = self.vector_store.query(query, top_k=top_k)
        texts = [result["metadata"]["text"] for result in results if result["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            return "No relevant documents found."
        prompt = f""""Summarize the following context for the query: '{query}'\n\nContext:\n{context}\n\nSummary:"""
        response = self.llm.invoke(prompt)
        return response.content

if __name__ == "__main__":
    rag_search = RagSearch()
    query = "What are the wallet rules?"
    summary = rag_search.search_and_summarize(query, top_k=3)
    print(f"Summary for query '{query}':\n{summary}")
    