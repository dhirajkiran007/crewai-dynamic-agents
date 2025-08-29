"""
CrewAI MCP Client Package
Provides MCP client functionality for CrewAI integration
"""

from .client import CrewAIMCPClient
from .manager import CrewAIMCPManager, SyncCrewAIMCPManager
from .tool_wrappers import (
    MCPWebSearchTool,
    MCPRAGTool,
    MCPEntityExtractionTool,  
    MCPCodeDocsTool
)

__all__ = [
    "CrewAIMCPClient",
    "CrewAIMCPManager", 
    "SyncCrewAIMCPManager",
    "MCPWebSearchTool",
    "MCPRAGTool",
    "MCPEntityExtractionTool",
    "MCPCodeDocsTool"
]
