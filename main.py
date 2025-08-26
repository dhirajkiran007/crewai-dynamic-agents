#!/usr/bin/env python3
"""
CrewAI Dynamic Agent Creation System
Main entry point for the application.
"""

import os
import sys
from pathlib import Path

# Add src to Python path for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root))

# Set up environment
from dotenv import load_dotenv
load_dotenv()  # Load .env file if present

from crewai import Crew, Process
from langchain.llms import OpenAI

from config.settings import OPENAI_API_KEY
from src.core.vector_db import VectorDBSystem
from src.core.dynamic_crew import agent_task_crew_code
from src.agents.principal_agent import create_principal_agent, create_assistant_task
from src.agents.builder_agent import create_builder_agent, create_builder_task
from src.tools.rag_reranker_tool import RAGRerankerTool
from src.tools.entity_extraction_tool import EntityExtractionTool


def setup_environment():
    """Ensure OpenAI API key is properly set."""
    api_key = os.getenv("OPENAI_API_KEY") or OPENAI_API_KEY
    
    if not api_key or api_key == "your_openai_api_key_here":
        print("❌ OpenAI API Key not found!")
        print("Please set OPENAI_API_KEY in one of the following ways:")
        print("1. Create a .env file with: OPENAI_API_KEY=your_key_here")
        print("2. Set environment variable: export OPENAI_API_KEY=your_key_here")
        print("3. Update config/settings.py")
        raise ValueError("OpenAI API Key is required")
    
    # Ensure OpenAI API key is set in environment
    os.environ["OPENAI_API_KEY"] = api_key
    return api_key


def initialize_system():
    """Initialize all system components."""
    print("🔧 Initializing system components...")
    
    # Setup environment and API key
    setup_environment()
    
    # Initialize vector database
    print("🔧 Initializing Vector Database...")
    vector_db = VectorDBSystem()
    
    # Initialize LLM
    print("🔧 Initializing LLM...")
    llm = OpenAI(temperature=0)
    
    # Initialize tools with dependencies
    print("🔧 Initializing RAG Tools...")
    reranker_tools = RAGRerankerTool(llm=llm, vector_db=vector_db)
    ner_tools = EntityExtractionTool(llm=llm, vector_db=vector_db)
    
    # Make tools available globally for dynamic agent creation
    # This is crucial for the exec() call in dynamic_crew.py
    import builtins
    builtins.reranker_tools = reranker_tools
    builtins.ner_tools = ner_tools
    
    # Create summary crew (principal agent)
    print("🔧 Creating Summary Crew...")
    principal_agent = create_principal_agent()
    summary_crew = Crew(
        agents=[principal_agent],
        tasks=[create_assistant_task(principal_agent)],
        process=Process.sequential,
        verbose=True
    )
    
    # Create builder crew
    print("🔧 Creating Builder Crew...")
    builder_agent = create_builder_agent()
    builder_crew = Crew(
        agents=[builder_agent],
        tasks=[create_builder_task(builder_agent)],
        process=Process.sequential,
        verbose=True
    )
    
    return vector_db, summary_crew, builder_crew


def add_document_to_system(vector_db, file_path):
    """Add a document to the vector database."""
    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        return False
    
    try:
        print(f"📄 Adding document: {file_path}")
        vector_db.add_document(file_path)
        print("✅ Document added successfully!")
        return True
    except Exception as e:
        print(f"❌ Error adding document: {str(e)}")
        return False


def interactive_mode(vector_db, summary_crew, builder_crew):
    """Run the system in interactive mode."""
    print("\n" + "="*60)
    print("  CrewAI Dynamic Agent Creation System")
    print("="*60)
    print("Commands:")
    print("  - Enter your query to create dynamic agents")
    print("  - 'add <file_path>' to add a document to the knowledge base")
    print("  - 'quit' or 'exit' to stop")
    print("="*60)
    
    while True:
        try:
            query = input("\n🔍 Enter your query: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
                
            if not query:
                print("❌ Please enter a valid query.")
                continue
            
            # Handle document addition
            if query.lower().startswith('add '):
                file_path = query[4:].strip()
                add_document_to_system(vector_db, file_path)
                continue
                
            # Process regular queries
            try:
                print(f"\n🚀 Processing query: {query}")
                print("🔄 This may take a moment...")
                agent_task_crew_code(query, summary_crew, builder_crew)
                print("✅ Query processed successfully!")
                print(f"📁 Check output/ folder for generated artifacts")
                
            except Exception as e:
                print(f"❌ Error processing query: {str(e)}")
                print("Please try again with a different query.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except EOFError:
            print("\n👋 Goodbye!")
            break


def main():
    """Main application entry point."""
    try:
        print("🚀 Starting CrewAI Dynamic Agent Creation System...")
        
        # Initialize system
        vector_db, summary_crew, builder_crew = initialize_system()
        print("✅ System initialized successfully!\n")
        
        # Check if we have any documents in the knowledge base
        try:
            test_query_results = vector_db.query("test", k=1)
            if not test_query_results:
                print("⚠️  Knowledge base is empty. Consider adding documents with 'add <file_path>'")
        except:
            print("⚠️  Knowledge base appears to be empty.")
        
        # Run interactive mode
        interactive_mode(vector_db, summary_crew, builder_crew)
        
    except Exception as e:
        print(f"❌ System initialization failed: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Ensure OpenAI API key is set correctly")
        print("2. Check that all dependencies are installed: pip install -r requirements.txt")
        print("3. Verify the project structure is correct")
        sys.exit(1)


if __name__ == "__main__":
    main()
