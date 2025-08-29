#!/usr/bin/env python3
"""
Core MCP Client for CrewAI Dynamic Agent System
Handles connection and communication with the unified MCP server
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from pathlib import Path

# MCP Framework
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

logger = logging.getLogger(__name__)


class CrewAIMCPClient:
    """Async MCP client for CrewAI unified server."""
    
    def __init__(self, endpoint: str = "http://localhost:8000"):
        self.endpoint = endpoint
        self.client_session: Optional[ClientSession] = None
        self.connected = False
        
    async def connect(self):
        """Connect to MCP server."""
        if self.connected:
            return
            
        try:
            # For SSE connection (HTTP-based)
            if self.endpoint.startswith("http"):
                from mcp.client.sse import sse_client
                
                read, write = await sse_client(f"{self.endpoint}/sse")
                self.client_session = ClientSession(read, write)
                
            # For STDIO connection (local process)
            else:
                server_params = StdioServerParameters(
                    command="python",
                    args=["server.py", "config.json", "8000"],
                    cwd=self.endpoint
                )
                
                read, write = await stdio_client(server_params)
                self.client_session = ClientSession(read, write)
            
            # Initialize the session
            await self.client_session.initialize()
            self.connected = True
            logger.info(f"Connected to MCP server: {self.endpoint}")
            
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            raise

    async def disconnect(self):
        """Disconnect from MCP server."""
        if self.client_session and self.connected:
            await self.client_session.close()
            self.connected = False
            logger.info("Disconnected from MCP server")

    async def ensure_connected(self):
        """Ensure connection is established."""
        if not self.connected:
            await self.connect()

    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools on the server."""
        await self.ensure_connected()
        
        try:
            tools = await self.client_session.list_tools()
            return [tool.model_dump() for tool in tools.tools]
        except Exception as e:
            logger.error(f"Failed to list tools: {e}")
            raise

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool on the MCP server."""
        await self.ensure_connected()
        
        try:
            result = await self.client_session.call_tool(tool_name, arguments)
            
            # Extract text content from MCP response
            if result.content:
                content = result.content[0]
                if hasattr(content, 'text'):
                    return json.loads(content.text)
                    
            return {"error": "No content returned from tool"}
            
        except Exception as e:
            logger.error(f"Failed to call tool {tool_name}: {e}")
            return {"error": str(e)}

    # ==================== HIGH-LEVEL TOOL METHODS ====================
    
    async def web_search(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """Search the web using DuckDuckGo."""
        return await self.call_tool("web_search", {
            "query": query,
            "max_results": max_results
        })

    async def rag_query(self, query: str, k_retrieve: int = 12, k_rerank: int = 5) -> Dict[str, Any]:
        """Query documents with RAG reranking."""
        return await self.call_tool("rag_query", {
            "query": query,
            "k_retrieve": k_retrieve,
            "k_rerank": k_rerank
        })

    async def add_document(self, file_path: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Add document to vector database."""
        return await self.call_tool("add_document", {
            "file_path": file_path,
            "metadata": metadata or {}
        })

    async def query_documents(self, query: str, k: int = 5) -> Dict[str, Any]:
        """Simple document query."""
        return await self.call_tool("query_documents", {
            "query": query,
            "k": k
        })

    async def extract_entities(self, query: str, k_retrieve: int = 10) -> Dict[str, Any]:
        """Extract named entities from documents."""
        return await self.call_tool("extract_entities", {
            "query": query,
            "k_retrieve": k_retrieve
        })

    async def search_crewai_docs(self, query: str) -> Dict[str, Any]:
        """Search CrewAI documentation."""
        return await self.call_tool("search_crewai_docs", {
            "query": query
        })

    async def get_server_status(self) -> Dict[str, Any]:
        """Get server status and statistics."""
        return await self.call_tool("get_server_status", {})

    # ==================== CONTEXT MANAGER SUPPORT ====================
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.disconnect()
