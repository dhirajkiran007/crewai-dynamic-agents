# from crewai import Agent, Task

# from src.tools.search_tool import SearchTool
# from src.models.agent_models import AdvancementSummaryModel
# from config.settings import AVAILABLE_TOOLS


# def create_principal_agent():
#     """
#     Create the Senior Data Researcher agent responsible for analyzing queries
#     and breaking them down into subtasks with appropriate tool assignments.
#     """
#     return Agent(
#         role="Senior Data Researcher",
#         goal="To assign the most appropriate tools to agents which need to be created based on their sub tasks and required tasks, ensuring optimal performance and task completion.",
#         backstory=(
#             "You are a Senior Data Researcher in a tech-driven company, responsible for analyzing and categorizing various tools based on their functions. "
#             "Your role involves evaluating tool descriptions, understanding their use cases, and assigning them to specific agents based on their needs. "
#             "You work closely with other departments to ensure that the most appropriate tools are available for each agent, helping them accomplish their tasks effectively. "
#             "You may assign tools like the search tool or database tools depending on the specific requirements of each task, ensuring optimal performance for each agent."
#         ),
#         tools=[SearchTool()],
#         verbose=True,
#         output_pydantic=AdvancementSummaryModel
#     )


# def create_assistant_task(agent):
#     """
#     Create the task for the principal agent to analyze queries and create subtask breakdowns.
#     """
#     available_tools_description = "\n".join([
#         f"       {i+1}. {tool_name}: {description}"
#         for i, (tool_name, description) in enumerate(AVAILABLE_TOOLS.items())
#         if tool_name in ["reranker_tools", "ner_tools"]  # Only dynamic assignment tools
#     ])
    
#     return Task(
#         description=(
#             "Investigate '{query}' and produce a structured summary matching the `AdvancementSummaryModel` schema:\n"
            
#             "  • tools: here are the available tools and their descriptions\n"
#             f"{available_tools_description}\n"
#             "  • subtasks: for each key insight, spawn a unique sub-agent whose name ends in 'Agent',\n"
#             "    assign the insight to the sub-agent and include its name in assigned_to. List the tools that the sub-agent may use in assigned_tools. Specify the output format that sub-agent provides.\n"
#             "DO NOT USE ALL THE TOOLS FOR SUB TASKS, ONLY USE NECESSARY ONES SPECIFICALLY." 
#             "DO NOT USE THE TOOL NOT MENTIONED HERE." 
#             "YOU HAVE TO PROVIDE REASON FOR THE TOOL SELECTION OF THE AGENT"
#             "For each subtask, ensure that the appropriate tool is aligned and used if necessary. If a tool is not required, the subtask may suggest an approach without utilizing any tools, in which case the tools should be marked as None."
#             "Return the full JSON."
#         ),
#         expected_output=(
#             "A dict with keys 'topic', 'summary', 'tools', and 'subtasks'. "
#             "'subtasks' should be a list of {task, assigned_to, assigned_tools, role_of_agent, backstory_of_agent, output_format} entries."
#         ),
#         agent=agent,
#         output_pydantic=AdvancementSummaryModel
#     )

from crewai import Agent, Task
from typing import List, Optional

# Import original embedded tools
from src.tools.search_tool import SearchTool

# Import MCP components (with error handling)
try:
    from mcp_client.manager import SyncCrewAIMCPManager
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("⚠️  MCP client not available. Using embedded tools only.")

from src.models.agent_models import AdvancementSummaryModel
from config.settings import AVAILABLE_TOOLS


def create_principal_agent(use_mcp: bool = False, mcp_endpoint: str = "http://localhost:8000") -> Agent:
    """
    Create the Senior Data Researcher agent with conditional tool selection.
    
    Args:
        use_mcp: If True, use MCP-hosted tools. If False, use embedded tools.
        mcp_endpoint: MCP server endpoint (only used if use_mcp=True)
        
    Returns:
        Agent: Configured CrewAI Agent
    """
    tools = []
    
    if use_mcp and MCP_AVAILABLE:
        try:
            print("🔗 Initializing MCP-powered tools...")
            mcp_manager = SyncCrewAIMCPManager(mcp_endpoint)
            mcp_manager.initialize()
            
            # Test connection
            connection_status = mcp_manager.test_connection()
            if connection_status["connected"]:
                tools = mcp_manager.get_crewai_tools()
                print(f"✅ MCP tools loaded: {len(tools)} tools available")
            else:
                print(f"❌ MCP connection failed: {connection_status['error']}")
                print("🔄 Falling back to embedded tools...")
                use_mcp = False
        except Exception as e:
            print(f"❌ MCP initialization failed: {e}")
            print("🔄 Falling back to embedded tools...")
            use_mcp = False
    
    if not use_mcp:
        print("🔧 Using embedded tools...")
        tools = [SearchTool()]
        print(f"✅ Embedded tools loaded: {len(tools)} tools available")
    
    return Agent(
        role="Senior Data Researcher",
        goal="To assign the most appropriate tools to agents which need to be created based on their sub tasks and required tasks, ensuring optimal performance and task completion.",
        backstory=(
            "You are a Senior Data Researcher in a tech-driven company, responsible for analyzing and categorizing various tools based on their functions. "
            "Your role involves evaluating tool descriptions, understanding their use cases, and assigning them to specific agents based on their needs. "
            "You work closely with other departments to ensure that the most appropriate tools are available for each agent, helping them accomplish their tasks effectively. "
            f"You are currently using {'MCP-hosted' if use_mcp else 'embedded'} tools for optimal performance."
        ),
        tools=tools,
        verbose=True,
        output_pydantic=AdvancementSummaryModel
    )


def create_assistant_task(agent: Agent) -> Task:
    """Create the task for the principal agent (unchanged)."""
    available_tools_description = "\n".join([
        f"       {i+1}. {tool_name}: {description}"
        for i, (tool_name, description) in enumerate(AVAILABLE_TOOLS.items())
        if tool_name in ["reranker_tools", "ner_tools"]
    ])
    
    return Task(
        description=(
            "Investigate '{query}' and produce a structured summary matching the `AdvancementSummaryModel` schema:\n"
            f"  • tools: here are the available tools and their descriptions\n{available_tools_description}\n"
            "  • subtasks: for each key insight, spawn a unique sub-agent whose name ends in 'Agent',\n"
            "    assign the insight to the sub-agent and include its name in assigned_to. List the tools that the sub-agent may use in assigned_tools. Specify the output format that sub-agent provides.\n"
            "DO NOT USE ALL THE TOOLS FOR SUB TASKS, ONLY USE NECESSARY ONES SPECIFICALLY." 
            "DO NOT USE THE TOOL NOT MENTIONED HERE." 
            "YOU HAVE TO PROVIDE REASON FOR THE TOOL SELECTION OF THE AGENT"
            "For each subtask, ensure that the appropriate tool is aligned and used if necessary. If a tool is not required, the subtask may suggest an approach without utilizing any tools, in which case the tools should be marked as None."
            "Return the full JSON."
        ),
        expected_output=(
            "A dict with keys 'topic', 'summary', 'tools', and 'subtasks'. "
            "'subtasks' should be a list of {task, assigned_to, assigned_tools, role_of_agent, backstory_of_agent, output_format} entries."
        ),
        agent=agent,
        output_pydantic=AdvancementSummaryModel
    )
