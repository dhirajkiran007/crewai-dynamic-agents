"""
MCP Client Manager
High-level interface for managing MCP client and creating CrewAI tools
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from .client import CrewAIMCPClient
from .tool_wrappers import (
    MCPWebSearchTool,
    MCPRAGTool, 
    MCPEntityExtractionTool,
    MCPCodeDocsTool
)

logger = logging.getLogger(__name__)


class CrewAIMCPManager:
    """High-level manager for MCP client and CrewAI integration."""
    
    def __init__(self, server_endpoint: str = "http://localhost:8000"):
        self.server_endpoint = server_endpoint
        self.client = CrewAIMCPClient(server_endpoint)
        self.tools = {}
        self._initialized = False

    async def initialize(self):
        """Initialize the MCP client and create tools."""
        if self._initialized:
            return
            
        try:
            await self.client.connect()
            await self._create_tools()
            self._initialized = True
            logger.info("MCP Manager initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize MCP Manager: {e}")
            raise

    async def _create_tools(self):
        """Create CrewAI tool wrappers."""
        self.tools = {
            "web_search": MCPWebSearchTool(self.client),
            "rag_query": MCPRAGTool(self.client),
            "entity_extraction": MCPEntityExtractionTool(self.client),
            "crewai_docs": MCPCodeDocsTool(self.client)
        }
        logger.info(f"Created {len(self.tools)} MCP tools")

    async def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools from MCP server."""
        if not self._initialized:
            await self.initialize()
            
        return await self.client.list_tools()

    def get_crewai_tools(self) -> List:
        """Get CrewAI-compatible tools for agent initialization."""
        if not self._initialized:
            raise RuntimeError("Manager not initialized. Call initialize() first.")
            
        return list(self.tools.values())

    def get_tool(self, tool_name: str):
        """Get specific tool by name."""
        return self.tools.get(tool_name)

    async def test_connection(self) -> Dict[str, Any]:
        """Test connection to MCP server."""
        try:
            if not self._initialized:
                await self.initialize()
                
            status = await self.client.get_server_status()
            return {
                "connected": True,
                "server_status": status,
                "available_tools": len(self.tools)
            }
        except Exception as e:
            return {
                "connected": False,
                "error": str(e)
            }

    async def add_document_to_knowledge_base(self, file_path: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Add document to the vector database via MCP server."""
        if not self._initialized:
            await self.initialize()
            
        return await self.client.add_document(file_path, metadata)

    async def close(self):
        """Close the MCP client connection."""
        if self.client:
            await self.client.disconnect()


# ==================== SYNCHRONOUS WRAPPER ====================

class SyncCrewAIMCPManager:
    """Synchronous wrapper for CrewAIMCPManager."""
    
    def __init__(self, server_endpoint: str = "http://localhost:8000"):
        self.async_manager = CrewAIMCPManager(server_endpoint)
        self._loop = None

    def _get_loop(self):
        """Get or create event loop."""
        try:
            return asyncio.get_event_loop()
        except RuntimeError:
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            return self._loop

    def initialize(self):
        """Initialize synchronously."""
        loop = self._get_loop()
        return loop.run_until_complete(self.async_manager.initialize())

    def get_crewai_tools(self):
        """Get CrewAI tools synchronously."""
        if not self.async_manager._initialized:
            self.initialize()
        return self.async_manager.get_crewai_tools()

    def test_connection(self):
        """Test connection synchronously."""
        loop = self._get_loop()
        return loop.run_until_complete(self.async_manager.test_connection())

    def add_document(self, file_path: str, metadata: Dict[str, Any] = None):
        """Add document synchronously."""
        loop = self._get_loop()
        return loop.run_until_complete(
            self.async_manager.add_document_to_knowledge_base(file_path, metadata)
        )

    def close(self):
        """Close synchronously."""
        if self.async_manager:
            loop = self._get_loop()
            loop.run_until_complete(self.async_manager.close())
