from crewai import Agent, Task

from src.tools.code_docs_tool import crewai_docs_tool
from src.models.agent_models import AgentAndTaskSpecModel


def create_builder_agent():
    """
    Create the Builder Agent responsible for generating both Agent and Task 
    definitions from subtask specifications by consulting CrewAI documentation.
    """
    return Agent(
        role="Builder Agent",
        goal="Generate both Agent and Task definitions from a single subtask spec",
        backstory=(
            "I consult CrewAI's docs to output Python code for an Agent(...) and its Task(...) "
            "based on the subtask inputs."
        ),
        tools=[crewai_docs_tool],
        verbose=True,
        output_pydantic=AgentAndTaskSpecModel
    )


def create_builder_task(agent):
    """
    Create the task for the builder agent to generate agent and task code.
    """
    return Task(
        description=(
            "If you need to Research on agent and task structure of crew ai you use tool.\n"
            
            "When using the tool, make sure to:\n"
            "1. Use the search_query parameter explicitly\n"
            "2. Format your query as: search_query=\"your search term\"\n"
            
            "Inputs:\n"
            "  • agent_name             = Python identifier for the new Agent\n"
            "  • agent_role             = role parameter for Agent(...)\n"
            "  • agent_goal             = goal parameter for Agent(...)\n"
            "  • agent_backstory        = backstory parameter for Agent(...)\n"
            "  • tools_required         = list of tool names for the Agent\n\n"
            "  • task_name              = Python identifier for the new Task\n"
            "  • task_description       = description parameter for Task(...)\n"
            "  • task_expected_output   = expected_output parameter for Task(...)\n"
            "  • task_output_pydantic   = name of the Pydantic model for Task.output_pydantic\n\n"
            "Generate two code snippets:\n"
            "1) agent_code = {agent_name} = Agent(\n"
            "       role={agent_role},\n"
            "       goal={agent_goal},\n"
            "       backstory={agent_backstory},\n"
            "       tools={tools_required},\n"
            "       verbose=True\n"
            "   )\n\n"
            "2) task_code  = {task_name} = Task(\n"
            "       description={task_description},\n"
            "       expected_output={task_expected_output},\n"
            "       agent={agent_name},\n"
            "       output_pydantic={task_output_pydantic}\n"
            "   )\n\n"
            "Return a JSON matching the AgentAndTaskSpecModel schema."
        ),
        expected_output=(
            "A dict with keys 'agent_name', 'agent_role', 'agent_goal', "
            "'agent_backstory', 'tools_required', 'task_name', 'task_description', "
            "'task_expected_output', 'task_output_pydantic', 'agent_code', 'task_code'."
        ),
        agent=agent,
        output_pydantic=AgentAndTaskSpecModel
    )
