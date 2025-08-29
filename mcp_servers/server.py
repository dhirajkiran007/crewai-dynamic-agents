#!/usr/bin/env python3
"""
CrewAI Unified MCP Server - Importing existing VectorDBSystem
"""

import asyncio
import json
import os
import sys
import logging
from pathlib import Path
from typing import Any, Dict, List

# Add project root to Python path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

# Import existing VectorDBSystem
from src.core.vector_db import VectorDBSystem

# MCP Framework
from mcp.server.models import InitializeResult
from mcp.server import NotificationOptions, Server
from mcp.types import Tool, TextContent, CallToolResult

# LangChain Components
from langchain.llms import OpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

# External APIs
from langchain_community.tools import DuckDuckGoSearchResults
from crewai_tools import CodeDocsSearchTool

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CrewAIUnifiedMCPServer:
    """Unified MCP Server using imported VectorDBSystem."""
    
    def __init__(self, config_path: str = "config.json"):
        self.server = Server("crewai-unified-server")
        self.config = self._load_config(config_path)
        
        # Initialize components
        self._setup_llm()
        self._setup_vector_db()      # Uses imported VectorDBSystem
        self._setup_external_tools()
        self._setup_prompts()
        
        # Register handlers
        self.setup_handlers()
        
        logger.info("CrewAI Unified MCP Server initialized with imported VectorDBSystem")

    def _load_config(self, config_path: str) -> Dict:
        """Load server configuration."""
        default_config = {
            "openai_model": "gpt-4o-mini",
            "embedding_model": "text-embedding-ada-002",
            "vector_db_path": "./chroma_test",
            "collection_name": "documents_test",
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "crewai_docs_url": "https://docs.crewai.com/"
        }
        
        try:
            if Path(config_path).exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    return {**default_config, **config}
        except Exception as e:
            logger.warning(f"Could not load config: {e}, using defaults")
        
        return default_config

    def _setup_llm(self):
        """Initialize LLM."""
        self.llm = OpenAI(
            model_name=self.config["openai_model"],
            temperature=0
        )
        logger.info(f"LLM initialized: {self.config['openai_model']}")

    def _setup_vector_db(self):
        """Initialize imported VectorDBSystem."""
        self.vector_db = VectorDBSystem(
            chunk_size=self.config["chunk_size"],
            chunk_overlap=self.config["chunk_overlap"],
            embedding_model=self.config["embedding_model"],
            chroma_persist_dir=self.config["vector_db_path"],
            chroma_collection_name=self.config["collection_name"]
        )
        logger.info(f"Imported VectorDBSystem initialized: {self.config['vector_db_path']}")

    def _setup_external_tools(self):
        """Initialize external tools."""
        self.search_tool = DuckDuckGoSearchResults()
        self.code_docs_tool = CodeDocsSearchTool(docs_url=self.config["crewai_docs_url"])
        logger.info("External tools initialized")

    def _setup_prompts(self):
        """Setup LLM prompts."""
        self.rerank_prompt = PromptTemplate(
            input_variables=["query", "documents"],
            template=(
                "Rank documents by relevance to the query.\n\n"
                "Query: {query}\n\nDocuments:\n{documents}\n\n"
                "Return JSON array with: document_index (1-based), relevance_score (0.0-1.0), reasoning"
            )
        )
        
        self.synthesis_prompt = PromptTemplate(
            input_variables=["query", "contexts"],
            template=(
                "Query: {query}\n\nContexts:\n{contexts}\n\n"
                "Provide a comprehensive answer:"
            )
        )
        
        self.ner_prompt = PromptTemplate(
            input_variables=["query", "documents"],
            template=(
                "Extract entities from documents.\n\n"
                "Query: {query}\n\nDocuments:\n{documents}\n\n"
                "Return JSON with: entity, type, sentence, doc_index"
            )
        )

    def setup_handlers(self):
        """Setup MCP request handlers."""
        
        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            return [
                Tool(
                    name="web_search",
                    description="Search the web using DuckDuckGo",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Search query"},
                            "max_results": {"type": "integer", "default": 5}
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="rag_query",
                    description="Query documents with RAG reranking using VectorDBSystem",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Query for retrieval"},
                            "k_retrieve": {"type": "integer", "default": 12},
                            "k_rerank": {"type": "integer", "default": 5}
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="add_document",
                    description="Add document using VectorDBSystem",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Document file path"},
                            "metadata": {"type": "object", "default": {}}
                        },
                        "required": ["file_path"]
                    }
                ),
                Tool(
                    name="query_documents",
                    description="Simple query using VectorDBSystem",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Search query"},
                            "k": {"type": "integer", "default": 5}
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="extract_entities",
                    description="Extract entities from documents",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Context query"},
                            "k_retrieve": {"type": "integer", "default": 10}
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="search_crewai_docs",
                    description="Search CrewAI documentation",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Documentation query"}
                        },
                        "required": ["query"]
                    }
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
            try:
                if name == "web_search":
                    return await self._handle_web_search(arguments)
                elif name == "rag_query":
                    return await self._handle_rag_query(arguments)
                elif name == "add_document":
                    return await self._handle_add_document(arguments)
                elif name == "query_documents":
                    return await self._handle_query_documents(arguments)
                elif name == "extract_entities":
                    return await self._handle_extract_entities(arguments)
                elif name == "search_crewai_docs":
                    return await self._handle_search_docs(arguments)
                else:
                    return CallToolResult(
                        content=[TextContent(type="text", text=f"Unknown tool: {name}")],
                        isError=True
                    )
            except Exception as e:
                logger.error(f"Error executing {name}: {str(e)}")
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Error: {str(e)}")],
                    isError=True
                )

    # ==================== TOOL HANDLERS ====================
    
    async def _handle_web_search(self, arguments: Dict[str, Any]) -> CallToolResult:
        """Handle web search."""
        query = arguments["query"]
        try:
            results = self.search_tool.run(query)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({
                    "query": query, "results": results, "status": "success"
                }, indent=2))]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Search error: {str(e)}")],
                isError=True
            )

    async def _handle_rag_query(self, arguments: Dict[str, Any]) -> CallToolResult:
        """Handle RAG query using VectorDBSystem."""
        query = arguments["query"]
        k_retrieve = arguments.get("k_retrieve", 12)
        k_rerank = arguments.get("k_rerank", 5)

        # Use vector database system
        docs = self.vector_db.query(query, k=k_retrieve)
        
        if not docs:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({
                    "query": query, "answer": "No documents found", "sources": []
                }))]
            )

        # Simple reranking (can be enhanced)
        top_docs = sorted(docs, key=lambda x: x["score"])[:k_rerank]
        
        # Generate answer
        contexts = "\n\n".join([f"Context {i+1}:\n{doc['text']}" 
                               for i, doc in enumerate(top_docs)])
        
        synthesis_chain = LLMChain(llm=self.llm, prompt=self.synthesis_prompt)
        answer = synthesis_chain.run(query=query, contexts=contexts)

        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps({
                "query": query,
                "answer": answer.strip(),
                "sources": [{"content": doc["text"][:200] + "...", "score": doc["score"]} 
                           for doc in top_docs],
                "status": "success"
            }, indent=2))]
        )

    async def _handle_add_document(self, arguments: Dict[str, Any]) -> CallToolResult:
        """Add document using VectorDBSystem."""
        file_path = arguments["file_path"]
        metadata = arguments.get("metadata", {})
        
        if not Path(file_path).exists():
            return CallToolResult(
                content=[TextContent(type="text", text=f"File not found: {file_path}")],
                isError=True
            )

        try:
            # Use vector database system's method directly
            filename = self.vector_db.add_document(file_path, metadata)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({
                    "status": "success",
                    "message": f"Document added: {filename}",
                    "using": "imported_VectorDBSystem"
                }))]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
                isError=True
            )

    async def _handle_query_documents(self, arguments: Dict[str, Any]) -> CallToolResult:
        """Query using VectorDBSystem."""
        query = arguments["query"]
        k = arguments.get("k", 5)

        try:
            # Use vector database system's method directly
            results = self.vector_db.query(query, k=k)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({
                    "query": query, "results": results, "count": len(results),
                    "using": "imported_VectorDBSystem", "status": "success"
                }, indent=2))]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Query error: {str(e)}")],
                isError=True
            )

    async def _handle_extract_entities(self, arguments: Dict[str, Any]) -> CallToolResult:
        """Extract entities using VectorDBSystem."""
        query = arguments["query"]
        k_retrieve = arguments.get("k_retrieve", 10)

        # Get docs from system
        docs = self.vector_db.query(query, k=k_retrieve)
        
        if not docs:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({
                    "query": query, "entities": [], "status": "no_documents"
                }))]
            )

        # Extract entities using LLM
        doc_block = "\n\n".join([f"[Doc {i+1}]\n{doc['text']}" for i, doc in enumerate(docs)])
        
        try:
            ner_chain = LLMChain(llm=self.llm, prompt=self.ner_prompt)
            entities_result = ner_chain.run(query=query, documents=doc_block)
            entities = json.loads(entities_result)
        except:
            entities = []

        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps({
                "query": query, "entities": entities, "status": "success"
            }, indent=2))]
        )

    async def _handle_search_docs(self, arguments: Dict[str, Any]) -> CallToolResult:
        """Search CrewAI docs."""
        query = arguments["query"]
        try:
            results = self.code_docs_tool._run(query)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({
                    "query": query, "results": results, "status": "success"
                }, indent=2))]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Docs search error: {str(e)}")],
                isError=True
            )

    async def run(self, transport_type: str = "sse", port: int = 8000):
        """Run the MCP server."""
        logger.info(f"Starting server with imported VectorDBSystem on port {port}")
        
        if transport_type == "sse":
            from mcp.server.sse import SseServerTransport
            async with SseServerTransport(port=port) as transport:
                await self.server.run(
                    transport,
                    InitializeResult(
                        protocolVersion="2024-11-05",
                        capabilities=self.server.get_capabilities(
                            notification_options=NotificationOptions(),
                            experimental_capabilities={}
                        )
                    )
                )


if __name__ == "__main__":
    # Configuration
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8000
    
    # Ensure OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY environment variable required")
        sys.exit(1)
    
    # Start server
    server = CrewAIUnifiedMCPServer(config_path=config_path)
    
    try:
        asyncio.run(server.run(transport_type="sse", port=port))
    except KeyboardInterrupt:
        logger.info("Server shutdown")
    except Exception as e:
        logger.error(f"Server error: {e}")
        sys.exit(1)
