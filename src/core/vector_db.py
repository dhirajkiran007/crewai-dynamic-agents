import os
import logging
from typing import List, Dict, Any
from langchain.document_loaders.pdf import PDFPlumberLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.vectorstores import Chroma

from config.settings import (
    CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL, 
    CHROMA_PERSIST_DIR, CHROMA_COLLECTION_NAME
)

logger = logging.getLogger(__name__)

class VectoreDBSystem:
    """RAG pipeline for document ingestion and retrieval."""

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        embedding_model: str = "text-embedding-ada-002",
        chroma_persist_dir: str = "./chroma_test",
        chroma_collection_name: str = "documents_test",
    ) -> None:
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        self.embeddings = OpenAIEmbeddings(model=embedding_model)

        # 🗄️ Vector store (auto‑creates or reconnects to existing collection)
        self.vectorstore = Chroma(
            collection_name=chroma_collection_name,
            persist_directory=chroma_persist_dir,
            embedding_function=self.embeddings,
        )
        self.vectorstore.persist()

    @staticmethod
    def _load_file(file_path: str) -> str:
        """Extract raw text from a PDF using pdfplumber (offline)."""
        loader = PDFPlumberLoader(file_path)
        docs = loader.load()  # returns LangChain Document objects
        return "\n\n".join(doc.page_content for doc in docs)

    def add_document(self, file_path: str, metadata: Dict[str, Any] | None = None) -> str:
        """Parse ➜ chunk ➜ embed ➜ add to Chroma collection."""
        logger.info("Ingesting %s", file_path)
        text = self._load_file(file_path)
        chunks = self.text_splitter.split_text(text)

        if metadata is None:
            metadata = {}
        metadata["source"] = file_path

        for i, chunk in enumerate(chunks):
            chunk_id = f"{os.path.basename(file_path)}_{i}"
            self.vectorstore.add_texts([chunk], metadatas=[{**metadata, "chunk": i}], ids=[chunk_id])

        self.vectorstore.persist()
        logger.info("Added %d chunks from %s", len(chunks), file_path)
        return os.path.basename(file_path)

    def query(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Return *k* most similar chunks with score + metadata."""
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return [
            {"text": doc.page_content, "score": score, "metadata": doc.metadata}
            for doc, score in results
        ]
