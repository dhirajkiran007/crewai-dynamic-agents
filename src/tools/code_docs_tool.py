from crewai_tools import CodeDocsSearchTool


def create_code_docs_tool(docs_url: str = 'https://docs.crewai.com/'):
    """
    Create a CodeDocsSearchTool instance for searching CrewAI documentation.
    
    This tool is used by the builder agent to research agent and task structure
    when generating code for new agents and tasks.
    
    Args:
        docs_url: URL to the CrewAI documentation (default: https://docs.crewai.com/)
        
    Returns:
        CodeDocsSearchTool: Configured tool instance
    """
    return CodeDocsSearchTool(docs_url=docs_url)


# Pre-configured instance for easy import
crewai_docs_tool = create_code_docs_tool()
