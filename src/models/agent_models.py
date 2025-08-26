from typing import List
from pydantic import BaseModel, Field


class SubtaskModel(BaseModel):
    """Model for individual subtasks within a larger task breakdown."""
    task: str
    assigned_to: str
    assigned_tools: List[str]
    role_of_agent: str
    backstory_of_agent: str
    output_format: str


class AdvancementSummaryModel(BaseModel):
    """Model for the principal agent's analysis and task breakdown."""
    topic: str
    summary: str
    tools: List[str] = Field(
        default_factory=lambda: ["reranker_tools", "ner_tools"]
    )
    subtasks: List[SubtaskModel]
    reason: str


class AgentAndTaskSpecModel(BaseModel):
    """Model for builder agent's output - contains both agent and task specifications."""
    agent_name: str
    agent_role: str
    agent_goal: str
    agent_backstory: str
    tools_required: List[str]
    
    task_name: str
    task_description: str
    task_expected_output: str
    task_output_pydantic: str
    
    agent_code: str
    task_code: str
