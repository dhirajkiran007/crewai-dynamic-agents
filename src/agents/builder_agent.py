# from crewai import Agent, Task

# from src.tools.code_docs_tool import crewai_docs_tool
# from src.models.agent_models import AgentAndTaskSpecModel


# def create_builder_agent():
#     """
#     Create the Builder Agent responsible for generating both Agent and Task 
#     definitions from subtask specifications by consulting CrewAI documentation.
#     """
#     return Agent(
#         role="Builder Agent",
#         goal="Generate both Agent and Task definitions from a single subtask spec",
#         backstory=(
#             "I consult CrewAI's docs to output Python code for an Agent(...) and its Task(...) "
#             "based on the subtask inputs."
#         ),
#         tools=[crewai_docs_tool],
#         verbose=True,
#         output_pydantic=AgentAndTaskSpecModel
#     )


# def create_builder_task(agent):
#     """
#     Create the task for the builder agent to generate agent and task code.
#     """
#     return Task(
#         description=(
#             "If you need to Research on agent and task structure of crew ai you use tool.\n"
            
#             "When using the tool, make sure to:\n"
#             "1. Use the search_query parameter explicitly\n"
#             "2. Format your query as: search_query=\"your search term\"\n"
            
#             "Inputs:\n"
#             "  • agent_name             = Python identifier for the new Agent\n"
#             "  • agent_role             = role parameter for Agent(...)\n"
#             "  • agent_goal             = goal parameter for Agent(...)\n"
#             "  • agent_backstory        = backstory parameter for Agent(...)\n"
#             "  • tools_required         = list of tool names for the Agent\n\n"
#             "  • task_name              = Python identifier for the new Task\n"
#             "  • task_description       = description parameter for Task(...)\n"
#             "  • task_expected_output   = expected_output parameter for Task(...)\n"
#             "  • task_output_pydantic   = name of the Pydantic model for Task.output_pydantic\n\n"
#             "Generate two code snippets:\n"
#             "1) agent_code = {agent_name} = Agent(\n"
#             "       role={agent_role},\n"
#             "       goal={agent_goal},\n"
#             "       backstory={agent_backstory},\n"
#             "       tools={tools_required},\n"
#             "       verbose=True\n"
#             "   )\n\n"
#             "2) task_code  = {task_name} = Task(\n"
#             "       description={task_description},\n"
#             "       expected_output={task_expected_output},\n"
#             "       agent={agent_name},\n"
#             "       output_pydantic={task_output_pydantic}\n"
#             "   )\n\n"
#             "Return a JSON matching the AgentAndTaskSpecModel schema."
#         ),
#         expected_output=(
#             "A dict with keys 'agent_name', 'agent_role', 'agent_goal', "
#             "'agent_backstory', 'tools_required', 'task_name', 'task_description', "
#             "'task_expected_output', 'task_output_pydantic', 'agent_code', 'task_code'."
#         ),
#         agent=agent,
#         output_pydantic=AgentAndTaskSpecModel
#     )


from crewai import Agent, Task
from typing import Optional

# Import original embedded tools
from src.tools.code_docs_tool import crewai_docs_tool

# Import MCP components (with error handling)
try:
    from mcp_client import SyncCrewAIMCPManager
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False

from src.models.agent_models import AgentAndTaskSpecModel


def create_builder_agent(use_mcp: bool = False, mcp_endpoint: str = "http://localhost:8000") -> Agent:
    """
    Create the Builder Agent with conditional tool selection.
    
    Args:
        use_mcp: If True, use MCP-hosted tools. If False, use embedded tools.
        mcp_endpoint: MCP server endpoint (only used if use_mcp=True)
        
    Returns:
        Agent: Configured CrewAI Agent
    """
    tools = []
    
    if use_mcp and MCP_AVAILABLE:
        try:
            print("🔗 Initializing MCP-powered tools for builder...")
            mcp_manager = SyncCrewAIMCPManager(mcp_endpoint)
            mcp_manager.initialize()
            
            # Get only the docs search tool
            all_tools = mcp_manager.get_crewai_tools()
            tools = [tool for tool in all_tools if "docs" in tool.name.lower() or "crewai" in tool.name.lower()]
            
            if tools:
                print(f"✅ MCP docs tools loaded: {len(tools)} tools available")
            else:
                print("⚠️  No MCP docs tools found, falling back to embedded...")
                use_mcp = False
        except Exception as e:
            print(f"❌ MCP initialization failed: {e}")
            print("🔄 Falling back to embedded tools...")
            use_mcp = False
    
    if not use_mcp:
        print("🔧 Using embedded docs tool...")
        tools = [crewai_docs_tool]
    
    return Agent(
        role="Builder Agent",
        goal="Generate both Agent and Task definitions from a single subtask spec",
        backstory=(
            f"I consult CrewAI's docs to output Python code for an Agent(...) and its Task(...) "
            f"based on the subtask inputs. I'm using {'MCP-hosted' if use_mcp else 'embedded'} documentation tools."
        ),
        tools=tools,
        verbose=True,
        output_pydantic=AgentAndTaskSpecModel
    )


def create_builder_task(agent: Agent) -> Task:
    """Create the task for the builder agent (unchanged)."""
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
