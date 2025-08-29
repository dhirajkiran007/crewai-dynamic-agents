# #!/usr/bin/env python3
# """
# CrewAI Dynamic Agent Creation System
# Main entry point for the application.
# """

# import os
# import sys
# from pathlib import Path

# # Add src to Python path for imports
# project_root = Path(__file__).parent
# sys.path.insert(0, str(project_root / "src"))
# sys.path.insert(0, str(project_root))

# # Set up environment
# from dotenv import load_dotenv
# load_dotenv()  # Load .env file if present

# from crewai import Crew, Process
# from langchain.llms import OpenAI

# from config.settings import OPENAI_API_KEY
# from src.core.vector_db import VectorDBSystem
# from src.core.dynamic_crew import agent_task_crew_code
# from src.agents.principal_agent import create_principal_agent, create_assistant_task
# from src.agents.builder_agent import create_builder_agent, create_builder_task
# from src.tools.rag_reranker_tool import RAGRerankerTool
# from src.tools.entity_extraction_tool import EntityExtractionTool


# def setup_environment():
#     """Ensure OpenAI API key is properly set."""
#     api_key = os.getenv("OPENAI_API_KEY") or OPENAI_API_KEY
    
#     if not api_key or api_key == "your_openai_api_key_here":
#         print("❌ OpenAI API Key not found!")
#         print("Please set OPENAI_API_KEY in one of the following ways:")
#         print("1. Create a .env file with: OPENAI_API_KEY=your_key_here")
#         print("2. Set environment variable: export OPENAI_API_KEY=your_key_here")
#         print("3. Update config/settings.py")
#         raise ValueError("OpenAI API Key is required")
    
#     # Ensure OpenAI API key is set in environment
#     os.environ["OPENAI_API_KEY"] = api_key
#     return api_key


# def initialize_system():
#     """Initialize all system components."""
#     print("🔧 Initializing system components...")
    
#     # Setup environment and API key
#     setup_environment()
    
#     # Initialize vector database
#     print("🔧 Initializing Vector Database...")
#     vector_db = VectorDBSystem()
    
#     # Initialize LLM
#     print("🔧 Initializing LLM...")
#     llm = OpenAI(temperature=0)
    
#     # Initialize tools with dependencies
#     print("🔧 Initializing RAG Tools...")
#     reranker_tools = RAGRerankerTool(llm=llm, vector_db=vector_db)
#     ner_tools = EntityExtractionTool(llm=llm, vector_db=vector_db)
    
#     # Make tools available globally for dynamic agent creation
#     # This is crucial for the exec() call in dynamic_crew.py
#     import builtins
#     builtins.reranker_tools = reranker_tools
#     builtins.ner_tools = ner_tools
    
#     # Create summary crew (principal agent)
#     print("🔧 Creating Summary Crew...")
#     principal_agent = create_principal_agent()
#     summary_crew = Crew(
#         agents=[principal_agent],
#         tasks=[create_assistant_task(principal_agent)],
#         process=Process.sequential,
#         verbose=True
#     )
    
#     # Create builder crew
#     print("🔧 Creating Builder Crew...")
#     builder_agent = create_builder_agent()
#     builder_crew = Crew(
#         agents=[builder_agent],
#         tasks=[create_builder_task(builder_agent)],
#         process=Process.sequential,
#         verbose=True
#     )
    
#     return vector_db, summary_crew, builder_crew


# def add_document_to_system(vector_db, file_path):
#     """Add a document to the vector database."""
#     if not Path(file_path).exists():
#         print(f"❌ File not found: {file_path}")
#         return False
    
#     try:
#         print(f"📄 Adding document: {file_path}")
#         vector_db.add_document(file_path)
#         print("✅ Document added successfully!")
#         return True
#     except Exception as e:
#         print(f"❌ Error adding document: {str(e)}")
#         return False


# def interactive_mode(vector_db, summary_crew, builder_crew):
#     """Run the system in interactive mode."""
#     print("\n" + "="*60)
#     print("  CrewAI Dynamic Agent Creation System")
#     print("="*60)
#     print("Commands:")
#     print("  - Enter your query to create dynamic agents")
#     print("  - 'add <file_path>' to add a document to the knowledge base")
#     print("  - 'quit' or 'exit' to stop")
#     print("="*60)
    
#     while True:
#         try:
#             query = input("\n🔍 Enter your query: ").strip()
            
#             if query.lower() in ['quit', 'exit', 'q']:
#                 print("👋 Goodbye!")
#                 break
                
#             if not query:
#                 print("❌ Please enter a valid query.")
#                 continue
            
#             # Handle document addition
#             if query.lower().startswith('add '):
#                 file_path = query[4:].strip()
#                 add_document_to_system(vector_db, file_path)
#                 continue
                
#             # Process regular queries
#             try:
#                 print(f"\n🚀 Processing query: {query}")
#                 print("🔄 This may take a moment...")
#                 agent_task_crew_code(query, summary_crew, builder_crew)
#                 print("✅ Query processed successfully!")
#                 print(f"📁 Check output/ folder for generated artifacts")
                
#             except Exception as e:
#                 print(f"❌ Error processing query: {str(e)}")
#                 print("Please try again with a different query.")
                
#         except KeyboardInterrupt:
#             print("\n👋 Goodbye!")
#             break
#         except EOFError:
#             print("\n👋 Goodbye!")
#             break


# def main():
#     """Main application entry point."""
#     try:
#         print("🚀 Starting CrewAI Dynamic Agent Creation System...")
        
#         # Initialize system
#         vector_db, summary_crew, builder_crew = initialize_system()
#         print("✅ System initialized successfully!\n")
        
#         # Check if we have any documents in the knowledge base
#         try:
#             test_query_results = vector_db.query("test", k=1)
#             if not test_query_results:
#                 print("⚠️  Knowledge base is empty. Consider adding documents with 'add <file_path>'")
#         except:
#             print("⚠️  Knowledge base appears to be empty.")
        
#         # Run interactive mode
#         interactive_mode(vector_db, summary_crew, builder_crew)
        
#     except Exception as e:
#         print(f"❌ System initialization failed: {str(e)}")
#         print("\nTroubleshooting:")
#         print("1. Ensure OpenAI API key is set correctly")
#         print("2. Check that all dependencies are installed: pip install -r requirements.txt")
#         print("3. Verify the project structure is correct")
#         sys.exit(1)


# if __name__ == "__main__":
#     main()

#!/usr/bin/env python3
"""
CrewAI Dynamic Agent Creation System
Main entry point with conditional MCP/embedded tool support
"""

import os
import sys
from pathlib import Path
import argparse

# Add src to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root))

from crewai import Crew, Process
from src.agents.principal_agent import create_principal_agent, create_assistant_task
from src.agents.builder_agent import create_builder_agent, create_builder_task
from src.core.dynamic_crew import agent_task_crew_code
from config.settings import MCP_ENABLED, MCP_SERVER_ENDPOINT, TOOL_MODE


def get_user_tool_preference() -> tuple[bool, str]:
    """Get user preference for tool selection."""
    
    # Check environment/config first
    if TOOL_MODE == "mcp":
        return True, MCP_SERVER_ENDPOINT
    elif TOOL_MODE == "embedded":
        return False, ""
    
    # Interactive mode
    print("🔧 Tool Selection Mode")
    print("=" * 40)
    print("1. 🏠 Embedded Tools (Local, No MCP server needed)")
    print("2. 🌐 MCP Tools (Requires MCP server running)")
    print("3. 🔄 Auto (Try MCP, fallback to embedded)")
    
    while True:
        choice = input("\nSelect tool mode (1-3): ").strip()
        
        if choice == "1":
            return False, ""
        elif choice == "2":
            endpoint = input(f"MCP server endpoint [{MCP_SERVER_ENDPOINT}]: ").strip()
            return True, endpoint or MCP_SERVER_ENDPOINT
        elif choice == "3":
            return "auto", MCP_SERVER_ENDPOINT
        else:
            print("❌ Invalid choice. Please select 1, 2, or 3.")


def initialize_system():
    """Initialize system with user-selected tools."""
    print("🚀 CrewAI Dynamic Agent Creation System")
    print("=" * 50)
    
    # Get user preference
    use_mcp, mcp_endpoint = get_user_tool_preference()
    
    # Handle auto mode
    if use_mcp == "auto":
        print("🔄 Auto mode: Testing MCP server availability...")
        try:
            from mcp_client import SyncCrewAIMCPManager
            test_manager = SyncCrewAIMCPManager(mcp_endpoint)
            connection_status = test_manager.test_connection()
            if connection_status["connected"]:
                print("✅ MCP server available - using MCP tools")
                use_mcp = True
            else:
                print("⚠️  MCP server not available - using embedded tools")
                use_mcp = False
        except Exception:
            print("⚠️  MCP client not available - using embedded tools")
            use_mcp = False
    
    print(f"\n🔧 Initializing with {'MCP' if use_mcp else 'embedded'} tools...")
    
    # Create agents with selected tools
    principal_agent = create_principal_agent(use_mcp=use_mcp, mcp_endpoint=mcp_endpoint)
    builder_agent = create_builder_agent(use_mcp=use_mcp, mcp_endpoint=mcp_endpoint)
    
    # Create crews
    summary_crew = Crew(
        agents=[principal_agent],
        tasks=[create_assistant_task(principal_agent)],
        process=Process.sequential,
        verbose=True
    )
    
    builder_crew = Crew(
        agents=[builder_agent],
        tasks=[create_builder_task(builder_agent)],
        process=Process.sequential,
        verbose=True
    )
    
    return summary_crew, builder_crew, use_mcp


def interactive_mode(summary_crew, builder_crew, using_mcp: bool):
    """Run the system in interactive mode."""
    tool_type = "MCP-powered" if using_mcp else "embedded"
    
    print(f"\n🎯 System ready with {tool_type} tools!")
    print("=" * 50)
    print("Commands:")
    print("  - Enter your query to create dynamic agents")
    print("  - 'status' to show system status")
    print("  - 'quit' or 'exit' to stop")
    print("=" * 50)
    
    while True:
        try:
            query = input(f"\n🔍 [{tool_type}] Enter your query: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
                
            if query.lower() == 'status':
                print(f"📊 System Status:")
                print(f"   Tool Mode: {tool_type}")
                print(f"   Agents: Principal + Builder")
                print(f"   Vector DB: Active")
                continue
                
            if not query:
                print("❌ Please enter a valid query.")
                continue
                
            try:
                print(f"\n🚀 Processing query with {tool_type} tools...")
                agent_task_crew_code(query, summary_crew, builder_crew)
                print("✅ Query processed successfully!")
                print("📁 Check output/ folder for generated artifacts")
                
            except Exception as e:
                print(f"❌ Error processing query: {str(e)}")
                print("Please try again with a different query.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except EOFError:
            print("\n👋 Goodbye!")
            break

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="CrewAI Dynamic Agent System")
    parser.add_argument("--tool-mode", choices=["embedded", "mcp", "auto"], 
                       default="auto", help="Tool selection mode")
    parser.add_argument("--mcp-endpoint", default="http://localhost:8000",
                       help="MCP server endpoint")
    parser.add_argument("--no-interactive", action="store_true",
                       help="Skip interactive tool selection")
    return parser.parse_args()

args = parse_arguments()
if args.no_interactive:
    use_mcp = args.tool_mode == "mcp"
    mcp_endpoint = args.mcp_endpoint
else:
    use_mcp, mcp_endpoint = get_user_tool_preference()
    
def main():
    """Main application entry point."""
    try:
        # Initialize system with user choice
        summary_crew, builder_crew, using_mcp = initialize_system()
        print("✅ System initialized successfully!")
        
        # Run interactive mode
        interactive_mode(summary_crew, builder_crew, using_mcp)
        
    except Exception as e:
        print(f"❌ System initialization failed: {str(e)}")
        print("\nTroubleshooting:")
        print("1. For MCP mode: Ensure MCP server is running")
        print("2. For embedded mode: Check that all dependencies are installed")
        print("3. Verify OpenAI API key is set")
        sys.exit(1)


if __name__ == "__main__":
    main()




