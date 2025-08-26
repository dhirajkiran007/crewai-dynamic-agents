from typing import List, Dict, Any
from pydantic import BaseModel


class AgenticOutputModel(BaseModel):
    """
    Shared schema for every Task's output_pydantic.
    
    This model is used by all dynamically created agents to ensure
    consistent output format across the entire system.
    
    Attributes:
        query: The original user request that initiated the task
        output: List of results where each item contains agent_name and their output
    """
    query: str
    output: List[Dict[str, Any]]
