from crewai.tools import BaseTool
from langchain_community.tools import DuckDuckGoSearchResults
from pydantic import Field


class SearchTool(BaseTool):
    """
    Search tool for finding current information about markets, companies, and trends.
    Used by the principal agent for research and information gathering.
    """
    name: str = "Search"
    description: str = "Useful for search-based queries. Use this to find current information about markets, companies, and trends."
    search: DuckDuckGoSearchResults = Field(default_factory=DuckDuckGoSearchResults)

    def _run(self, query: str) -> str:
        """Execute the search query and return results"""
        try:
            return self.search.run(query)
        except Exception as e:
            return f"Error performing search: {str(e)}"
