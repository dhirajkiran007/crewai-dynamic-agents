import os
from pathlib import Path

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your_openai_api_key_here")

# Model Configuration
DEFAULT_LLM = "gpt-4o-mini"
EMBEDDING_MODEL = "text-embedding-ada-002"

# Vector DB Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
CHROMA_PERSIST_DIR = "./chroma_db"
CHROMA_COLLECTION_NAME = "documents"

# Output Directories
PROJECT_ROOT = Path(__file__).parent.parent
JSON_DIR = PROJECT_ROOT / "output" / "json"
PYTHON_DIR = PROJECT_ROOT / "output" / "python"
DATA_DIR = PROJECT_ROOT / "data"

# Create directories if they don't exist
JSON_DIR.mkdir(parents=True, exist_ok=True)
PYTHON_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Tools Configuration
AVAILABLE_TOOLS = {
    # Agent-specific tools
    "search_tool": "Useful for search-based queries. Used by principal agent to find current information about markets, companies, and trends.",
    "code_docs_tool": "CrewAI documentation search tool. Used by builder agent to research agent and task structure.",
    
    # Dynamic assignment tools (for subtasks)
    "reranker_tools": "Improves Retrieval-Augmented Generation (RAG) by re-ranking retrieved document chunks based on relevance to the user's query. Activate only when generating an answer to a specific user question using the documents.",
    "ner_tools": "This tool helps in getting the entity asked in the query from the relevant chunk."
}

# Agent Tool Assignments
AGENT_TOOL_MAPPING = {
    "principal_agent": ["search_tool"],
    "builder_agent": ["code_docs_tool"],
    "dynamic_agents": ["reranker_tools", "ner_tools"]  # Available for dynamic assignment
}

# MCP Configuration
MCP_ENABLED = os.getenv("MCP_ENABLED", "false").lower() == "true"
MCP_SERVER_ENDPOINT = os.getenv("MCP_SERVER_ENDPOINT", "http://localhost:8000")
MCP_SERVER_PORT = int(os.getenv("MCP_SERVER_PORT", "8000"))

# Tool Selection Mode
TOOL_MODE = os.getenv("TOOL_MODE", "embedded")  # "embedded" or "mcp" or "auto"

# Fallback Options
MCP_FALLBACK_TO_EMBEDDED = os.getenv("MCP_FALLBACK_TO_EMBEDDED", "true").lower() == "true"
