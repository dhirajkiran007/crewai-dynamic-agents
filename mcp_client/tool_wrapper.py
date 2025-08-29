"""
CrewAI Tool Wrappers for MCP Client
Converts MCP server calls into CrewAI-compatible tools
"""

import asyncio
import json
from typing import Type, Any, Dict
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from .client import CrewAIMCPClient


class MCPToolInput(BaseModel):
    """Base input schema for MCP tools."""
    query: str = Field(description="Input query or content")


class MCPSearchToolInput(BaseModel):
    """Input schema for web search tool."""
    query: str = Field(description="Search query")
    max_results: int = Field(default=5, description="Maximum results to return")


class MCPRAGToolInput(BaseModel):
    """Input schema for RAG tool."""
    query: str = Field(description="Query for document retrieval")
    k_retrieve: int = Field(default=12, description="Number of documents to retrieve")
    k_rerank: int = Field(default=5, description="Number of documents to rerank")


class MCPDocumentToolInput(BaseModel):
    """Input schema for document operations."""
    file_path: str = Field(description="Path to document file")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Document metadata")


class MCPWebSearchTool(BaseTool):
    """CrewAI tool wrapper for MCP web search."""
    
    name: str = "MCP Web Search"
    description: str = "Search the web for current information using MCP server"
    args_schema: Type[BaseModel] = MCPSearchToolInput

    def __init__(self, mcp_client: CrewAIMCPClient, **data):
        super().__init__(**data)
        self.mcp_client = mcp_client

    def _run(self, query: str, max_results: int = 5) -> str:
        """Execute web search via MCP server."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.mcp_client.web_search(query, max_results)
            )
            
            if result.get("status") == "success":
                return json.dumps(result, indent=2)
            else:
                return f"Search failed: {result.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"Error calling MCP web search: {str(e)}"
        finally:
            loop.close()


class MCPRAGTool(BaseTool):
    """CrewAI tool wrapper for MCP RAG queries."""
    
    name: str = "MCP RAG Query"
    description: str = "Query documents with RAG reranking using MCP server"
    args_schema: Type[BaseModel] = MCPRAGToolInput

    def __init__(self, mcp_client: CrewAIMCPClient, **data):
        super().__init__(**data)
        self.mcp_client = mcp_client

    def _run(self, query: str, k_retrieve: int = 12, k_rerank: int = 5) -> str:
        """Execute RAG query via MCP server."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.mcp_client.rag_query(query, k_retrieve, k_rerank)
            )
            
            if result.get("status") == "success":
                return result.get("answer", "No answer generated")
            else:
                return f"RAG query failed: {result.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"Error calling MCP RAG query: {str(e)}"
        finally:
            loop.close()


class MCPEntityExtractionTool(BaseTool):
    """CrewAI tool wrapper for MCP entity extraction."""
    
    name: str = "MCP Entity Extraction"
    description: str = "Extract named entities from documents using MCP server"
    args_schema: Type[BaseModel] = MCPToolInput

    def __init__(self, mcp_client: CrewAIMCPClient, **data):
        super().__init__(**data)
        self.mcp_client = mcp_client

    def _run(self, query: str) -> str:
        """Execute entity extraction via MCP server."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.mcp_client.extract_entities(query)
            )
            
            if result.get("status") == "success":
                entities = result.get("entities", [])
                return json.dumps(entities, indent=2)
            else:
                return f"Entity extraction failed: {result.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"Error calling MCP entity extraction: {str(e)}"
        finally:
            loop.close()


class MCPCodeDocsTool(BaseTool):
    """CrewAI tool wrapper for MCP CrewAI docs search."""
    
    name: str = "MCP CrewAI Docs Search"
    description: str = "Search CrewAI documentation using MCP server"
    args_schema: Type[BaseModel] = MCPToolInput

    def __init__(self, mcp_client: CrewAIMCPClient, **data):
        super().__init__(**data)
        self.mcp_client = mcp_client

    def _run(self, query: str) -> str:
        """Execute docs search via MCP server."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.mcp_client.search_crewai_docs(query)
            )
            
            if result.get("status") == "success":
                return json.dumps(result.get("results", []), indent=2)
            else:
                return f"Docs search failed: {result.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"Error calling MCP docs search: {str(e)}"
        finally:
            loop.close()
