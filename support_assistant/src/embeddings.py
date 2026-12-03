from typing import List, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import numpy as np
from support_assistant.src.data_loader import load_all_documents

class EmbeddingsGenerator:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", chunk_size: int = 600, chunk_overlap: int = 60):
        """
        Initialize the EmbeddingsGenerator with a specified model.

        Args:
            model_name (str): The name of the sentence transformer model to use.
            chunk_size (int): The size of each text chunk for embedding generation.
            chunk_overlap (int): The overlap size between consecutive text chunks.
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.model = SentenceTransformer(model_name)
        print(f"[Info] Loaded Embedding model: {model_name}")

    def chunk_documents(self, documents: List[Any]) -> List[str]:
        """
        Split documents into smaller chunks for embedding generation.

        Args:
            documents (List[Any]): A list of documents to be chunked.
        """
        splitter = RecursiveCharacterTextSplitter(chunk_size = self.chunk_size,
                                                  chunk_overlap = self.chunk_overlap,
                                                  length_function = len,
                                                  separators=["\n\n", "\n", " ", ""]
                                                  )
        chunks = splitter.split_documents(documents=documents)
        print(f"{len(chunks)} chunks created from {len(documents)} documents.")
        return chunks

    def embed_chunks(self, chunks: List[str]) -> np.ndarray:
        """
        Generate embeddings for the provided text chunks.

        Args:
            chunks (List[str]): A list of text chunks to be embedded.
        """
        texts = [chunk.page_content for chunk in chunks]
        print(f"Generating embeddings for {len(texts)} chunks...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        print(f"Generated embeddings for {len(chunks)} chunks.")
        return embeddings

if __name__ == "__main__":
    docs = load_all_documents(r"data")
    embd_pipeline = EmbeddingsGenerator()
    chunks = embd_pipeline.chunk_documents(docs)
    embeddings = embd_pipeline.embed_chunks(chunks)
    print(f"Eg: {embeddings[0] if len(embeddings) > 0 else None}")