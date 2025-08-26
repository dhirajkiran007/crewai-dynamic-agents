import json
from typing import Type, List, Dict, Any

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from langchain.llms.base import BaseLLM
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain


class EntityExtractionToolInput(BaseModel):
    """Input schema for the Entity Extraction Tool."""
    query: str = Field(..., description="The user question or search query.")
    k_retrieve: int = Field(10, description="Number of documents to retrieve from the vector DB (default 10).")


class EntityExtractionTool(BaseTool):
    """
    Fetches top-k documents from a vector database and asks an LLM to extract
    all important entities (people, places, organizations, dates, products,
    scientific terms, etc.) together with their type and the sentence where
    they appear.
    """
    name: str = "Entity Extraction Tool"
    description: str = (
        "Fetches top-k documents from a vector database and asks an LLM to extract "
        "all important entities (people, places, organisations, dates, products, "
        "scientific terms, etc.) together with their type and the sentence where "
        "they appear."
    )
    args_schema: Type[BaseModel] = EntityExtractionToolInput

    # Non-Pydantic attributes
    _llm: BaseLLM = None
    _prompt: PromptTemplate = None
    _vector_db = None

    def __init__(self, llm: BaseLLM, vector_db, **data: Any):
        """Initialize with LLM and vector database."""
        # Let Pydantic build the model first
        super().__init__(**data)

        self._llm = llm
        self._vector_db = vector_db

        self._prompt = PromptTemplate(
            input_variables=["query", "documents"],
            template=(
                "You are an information extraction system.\n\n"
                "USER QUERY:\n{query}\n\n"
                "SOURCE DOCUMENTS:\n{documents}\n\n"
                "TASK:\n"
                "• Find EVERY important entity mentioned in the documents.\n"
                "• For each entity, provide:\n"
                "    - 'entity': the surface form\n"
                "    - 'type': PERSON, ORG, LOCATION, DATE, PRODUCT, LAW, EVENT, "
                "              WORK_OF_ART, CHEMICAL, etc. Use the best label you can.\n"
                "    - 'sentence': the exact sentence (trimmed) where the entity occurs.\n"
                "    - 'doc_index': which source document (starting at 1).\n\n"
                "Return ONLY valid JSON – a list of objects, e.g.:\n"
                "[\n"
                "  {{\"entity\":\"OpenAI\",\"type\":\"ORG\",\"sentence\":\"…\",\"doc_index\":2}},\n"
                "  {{\"entity\":\"San Francisco\",\"type\":\"LOCATION\", …}},\n"
                "  …\n"
                "]"
            )
        )

    def _run(self, query: str, k_retrieve: int = 10) -> Dict[str, Any]:
        """
        Extract entities from retrieved documents.
        
        Returns:
            dict with keys:
              • query
              • retrieved_documents
              • entities – list[dict] as described in the prompt
        """
        # 1. Retrieve documents
        retrieved_docs = self._vector_db.query(query, k=k_retrieve)

        # 2. Concatenate docs as expected by the prompt
        doc_block = "\n\n".join(
            f"[Document {i+1}]\n{d['text']}" for i, d in enumerate(retrieved_docs)
        )

        # 3. Ask the LLM to extract entities
        extract_chain = LLMChain(llm=self._llm, prompt=self._prompt)
        raw_entities_json = extract_chain.run(query=query, documents=doc_block)

        # 4. Parse cautiously
        try:
            entities: List[Dict[str, Any]] = json.loads(raw_entities_json)
        except Exception as e:
            # If parsing fails, fall back with empty list and surface the issue
            entities = []
            print(f"[EntityExtractionTool] JSON parse error: {e}\nRaw output:\n{raw_entities_json}")

        return {
            "query": query,
            "retrieved_documents": retrieved_docs,
            "entities": entities
        }
