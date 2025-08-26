import json
from typing import Type, Dict, Any

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from langchain.llms.base import BaseLLM
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain


class RAGRerankerToolInput(BaseModel):
    """Input schema for the RAG Reranker Tool."""
    query: str = Field(..., description="The search query to find relevant information.")
    k_retrieve: int = Field(12, description="Number of documents to retrieve (default 12).")
    k_rerank: int = Field(5, description="Number of documents to keep after reranking (default 5).")


class RAGRerankerTool(BaseTool):
    """
    Retrieves documents from a vector database, reranks them with an LLM
    and synthesizes a final answer.
    """
    # Static metadata (Pydantic fields)
    name: str = "RAG Reranker Tool"
    description: str = (
        "Retrieves documents from a vector database, reranks them with an LLM "
        "and synthesises a final answer."
    )
    args_schema: Type[BaseModel] = RAGRerankerToolInput

    # Custom (non-Pydantic) attributes are set later
    _llm: BaseLLM = None
    _rerank_prompt: PromptTemplate = None
    _synthesis_prompt: PromptTemplate = None
    _vector_db = None

    def __init__(self, llm: BaseLLM, vector_db, **data):
        """Initialize with LLM and vector database."""
        # Let Pydantic build the model first
        super().__init__(**data)

        # Now set custom attributes
        self._llm = llm
        self._vector_db = vector_db

        self._rerank_prompt = PromptTemplate(
            input_variables=["query", "documents"],
            template=(
                "You are a document reranking system...\n\n"
                "Query: {query}\n\nDocuments:\n{documents}\n\n"
                "Return JSON list with 'document_index', 'relevance_score', "
                "and 'reasoning'."
            )
        )

        self._synthesis_prompt = PromptTemplate(
            input_variables=["query", "contexts"],
            template=(
                "Based on the following query and contexts, write a "
                "comprehensive answer.\n\nQuery: {query}\n\n"
                "Relevant Contexts:\n{contexts}\n\nAnswer:"
            )
        )

    def _run(self, query: str, k_retrieve: int = 12, k_rerank: int = 5) -> Dict[str, Any]:
        """Execute the RAG reranking process."""
        # 1. Retrieve documents
        retrieved_docs = self._vector_db.query(query, k=k_retrieve)

        # 2. Prepare text for reranker
        formatted_docs = [
            f"Document {i+1}:\n{d['text']}\nMetadata:{d['metadata']}\nScore:{d['score']}"
            for i, d in enumerate(retrieved_docs)
        ]
        rerank_chain = LLMChain(llm=self._llm, prompt=self._rerank_prompt)
        rerank_json = rerank_chain.run(
            query=query, documents="\n\n".join(formatted_docs)
        )

        # 3. Parse reranking results (defensively)
        try:
            rerank_data = sorted(
                json.loads(rerank_json),
                key=lambda x: x["relevance_score"],
                reverse=True
            )[:k_rerank]
            top_indices = [item["document_index"] - 1 for item in rerank_data]
            reranked_docs = [retrieved_docs[i] for i in top_indices]
        except Exception:
            # Fallback to vector-DB score
            reranked_docs = sorted(
                retrieved_docs,
                key=lambda x: x["score"],
                reverse=True
            )[:k_rerank]

        # 4. Synthesis
        contexts = "\n\n".join(
            f"Context {i+1}:\n{doc['text']}" for i, doc in enumerate(reranked_docs)
        )
        synthesis_chain = LLMChain(llm=self._llm, prompt=self._synthesis_prompt)
        answer = synthesis_chain.run(query=query, contexts=contexts)

        return {
            "query": query,
            "retrieved_documents": retrieved_docs,
            "reranked_documents": reranked_docs,
            "final_answer": answer
        }
