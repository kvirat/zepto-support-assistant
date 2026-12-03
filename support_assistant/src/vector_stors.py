import os
import pickle
import numpy as np
import faiss
from typing import List, Any
from sentence_transformers import SentenceTransformer
from support_assistant.src.embeddings import EmbeddingsGenerator
from pathlib import Path

class FaissVectorStore:
    def __init__(self, persist_dir: str | os.PathLike[str] | None = None, embedding_model: str = "all-MiniLM-L6-v2", chunk_size: int = 600, chunk_overlap: int = 60):
        self.persist_dir = str(persist_dir or Path(__file__).resolve().parents[1] / "faiss_store")
        os.makedirs(self.persist_dir, exist_ok=True)
        self.index = None
        self.metadata = []
        self.embedding_model = embedding_model
        self.model = SentenceTransformer(embedding_model)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        print(f"Loaded FaissVectorStore with embedding model: {embedding_model}")

    def build_vectorstore(self, documents: List[Any]):
        if not documents:
            raise ValueError("Cannot build a vector store without documents.")

        embd_pipeline = EmbeddingsGenerator(model_name=self.embedding_model, chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap)
        chunks = embd_pipeline.chunk_documents(documents)
        if not chunks:
            raise ValueError("Cannot build a vector store because document splitting produced no chunks.")

        embeddings = embd_pipeline.embed_chunks(chunks)
        embeddings = np.asarray(embeddings, dtype="float32")
        if embeddings.ndim != 2 or embeddings.shape[0] == 0:
            raise ValueError("Cannot build a vector store because embedding generation returned no vectors.")

        metadata = [{"text": chunk.page_content} for chunk in chunks]
        self.add_embeddings(embeddings, metadata)
        self.save()
        print(f"Vector store built and saved in {self.persist_dir}")

    def add_embeddings(self, embeddings: np.ndarray, metadata: List[dict]):
        if embeddings.ndim != 2 or embeddings.shape[0] == 0:
            raise ValueError("Embeddings must be a non-empty 2D array.")

        dimention = embeddings.shape[1]
        if self.index is None:
            self.index = faiss.IndexFlatL2(dimention)
        self.index.add(embeddings)
        if metadata:
            self.metadata.extend(metadata)
        print(f"Added {embeddings.shape[0]} embeddings to the vector store.")

    def save(self):
        faiss_Path = os.path.join(self.persist_dir, "faiss_index.index")
        metadata_Path = os.path.join(self.persist_dir, "metadata.pkl")
        faiss.write_index(self.index, faiss_Path)
        with open(metadata_Path, "wb") as f:
            pickle.dump(self.metadata, f)
        print(f"Saved Faiss index and metadata to {self.persist_dir}")

    def load(self):
        faiss_path = os.path.join(self.persist_dir, "faiss_index.index")
        meta_path = os.path.join(self.persist_dir, "metadata.pkl")
        self.index = faiss.read_index(faiss_path)
        with open(meta_path, "rb") as f:
            self.metadata = pickle.load(f)
        print(f"Loaded Faiss index and metadata from {self.persist_dir}")

    def search(self, query_embedding: np.ndarray, top_k: int = 5):
        D, I = self.index.search(query_embedding, top_k)
        results = []
        for idx, dist in zip(I[0], D[0]):
            if idx < 0:
                continue
            meta = self.metadata[idx] if idx < len(self.metadata) else None
            results.append({"index": idx, "distance": dist, "metadata": meta})
        return results

    def query(self, query_text: str, top_k: int = 5):
        print(f"Querying vector store for: '{query_text}'")
        query_emb = self.model.encode([query_text]).astype('float32')
        return self.search(query_emb, top_k=top_k)

# Example usage
if __name__ == "__main__":
    from support_assistant.src.data_loader import load_all_documents

    docs = load_all_documents(str(Path(__file__).resolve().parents[1] / "docs"))
    store = FaissVectorStore(r"faiss_store")
    store.build_vectorstore(docs)
    store.load()
    print(store.query("What is Order Cancellation Policy?", top_k=3))