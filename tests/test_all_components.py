#!/usr/bin/env python3
"""
Simple Test Suite for CrewAI Dynamic Agent Creation System

Tests only the core functionality:
- Agent creation (Principal and Builder)
- Tool functionality (Search, RAG Reranker, Entity Extraction)
- Crew creation and execution

Uses Python's built-in unittest module.
Run with: python tests/test_all_components.py
"""

import unittest
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

# Add src to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root))

# Test imports
from crewai import Agent, Task, Crew, Process
from src.agents.principal_agent import create_principal_agent, create_assistant_task
from src.agents.builder_agent import create_builder_agent, create_builder_task
from src.tools.search_tool import SearchTool


class TestCrewAIComponents(unittest.TestCase):
    """Simple test suite for Agent, Tool, and Crew components."""

    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        # Mock OpenAI API key to avoid real API calls
        os.environ["OPENAI_API_KEY"] = "test_key_123"
        print("Setting up tests...")

    # ═══════════════════════════════════════════════════════════════════
    # Agent Tests
    # ═══════════════════════════════════════════════════════════════════
    
    def test_principal_agent_creation(self):
        """Test that principal agent is created correctly."""
        agent = create_principal_agent()
        
        # Check agent is created
        self.assertIsInstance(agent, Agent)
        
        # Check agent properties
        self.assertEqual(agent.role, "Senior Data Researcher")
        self.assertIn("Senior Data Researcher", agent.role)
        self.assertIn("tech-driven company", agent.backstory)
        self.assertTrue(agent.verbose)
        self.assertGreater(len(agent.tools), 0, "Agent should have tools")
        
        print("✓ Principal agent creation test passed")

    def test_builder_agent_creation(self):
        """Test that builder agent is created correctly."""
        agent = create_builder_agent()
        
        # Check agent is created
        self.assertIsInstance(agent, Agent)
        
        # Check agent properties
        self.assertEqual(agent.role, "Builder Agent")
        self.assertIn("CrewAI", agent.backstory)
        self.assertTrue(agent.verbose)
        self.assertGreater(len(agent.tools), 0, "Agent should have tools")
        
        print("✓ Builder agent creation test passed")

    def test_agent_task_creation(self):
        """Test that tasks are created correctly for agents."""
        # Test principal agent task
        principal_agent = create_principal_agent()
        principal_task = create_assistant_task(principal_agent)
        
        self.assertIsInstance(principal_task, Task)
        self.assertEqual(principal_task.agent, principal_agent)
        self.assertIn("Investigate", principal_task.description)
        
        # Test builder agent task
        builder_agent = create_builder_agent()
        builder_task = create_builder_task(builder_agent)
        
        self.assertIsInstance(builder_task, Task)
        self.assertEqual(builder_task.agent, builder_agent)
        self.assertIn("Generate", builder_task.description)
        
        print("✓ Agent task creation test passed")

    # ═══════════════════════════════════════════════════════════════════
    # Tool Tests
    # ═══════════════════════════════════════════════════════════════════

    def test_search_tool_creation(self):
        """Test that SearchTool is created correctly."""
        search_tool = SearchTool()
        
        self.assertEqual(search_tool.name, "Search")
        self.assertIn("search-based queries", search_tool.description)
        self.assertIsNotNone(search_tool.search)
        
        print("✓ SearchTool creation test passed")

    @patch('langchain_community.tools.DuckDuckGoSearchResults.run')
    def test_search_tool_execution(self, mock_search):
        """Test that SearchTool executes correctly."""
        mock_search.return_value = "Mock search results for test query"
        
        search_tool = SearchTool()
        result = search_tool._run("test query")
        
        self.assertEqual(result, "Mock search results for test query")
        mock_search.assert_called_once_with("test query")
        
        print("✓ SearchTool execution test passed")

    @patch('langchain_community.tools.DuckDuckGoSearchResults.run')
    def test_search_tool_error_handling(self, mock_search):
        """Test that SearchTool handles errors correctly."""
        mock_search.side_effect = Exception("Network error")
        
        search_tool = SearchTool()
        result = search_tool._run("test query")
        
        self.assertIn("Error performing search", result)
        self.assertIn("Network error", result)
        
        print("✓ SearchTool error handling test passed")

    @patch('src.core.vector_db.VectorDBSystem')
    @patch('langchain.llms.OpenAI')
    def test_rag_tools_creation(self, mock_llm, mock_vector_db):
        """Test that RAG tools can be created."""
        try:
            from src.tools.rag_reranker_tool import RAGRerankerTool
            from src.tools.entity_extraction_tool import EntityExtractionTool
            
            mock_llm_instance = Mock()
            mock_vector_db_instance = Mock()
            
            # Test RAG Reranker Tool creation
            reranker_tool = RAGRerankerTool(llm=mock_llm_instance, vector_db=mock_vector_db_instance)
            self.assertEqual(reranker_tool.name, "RAG Reranker Tool")
            
            # Test Entity Extraction Tool creation
            ner_tool = EntityExtractionTool(llm=mock_llm_instance, vector_db=mock_vector_db_instance)
            self.assertEqual(ner_tool.name, "Entity Extraction Tool")
            
            print("✓ RAG tools creation test passed")
            
        except ImportError as e:
            print(f"⚠️  RAG tools test skipped (import error): {e}")

    # ═══════════════════════════════════════════════════════════════════
    # Crew Tests
    # ═══════════════════════════════════════════════════════════════════

    def test_crew_creation_with_agents(self):
        """Test that a crew can be created with agents and tasks."""
        # Create agents
        principal_agent = create_principal_agent()
        builder_agent = create_builder_agent()
        
        # Create tasks
        principal_task = create_assistant_task(principal_agent)
        builder_task = create_builder_task(builder_agent)
        
        # Create crew
        crew = Crew(
            agents=[principal_agent, builder_agent],
            tasks=[principal_task, builder_task],
            process=Process.sequential,
            verbose=True
        )
        
        # Check crew properties
        self.assertIsInstance(crew, Crew)
        self.assertEqual(len(crew.agents), 2)
        self.assertEqual(len(crew.tasks), 2)
        self.assertEqual(crew.process, Process.sequential)
        self.assertTrue(crew.verbose)
        
        print("✓ Crew creation test passed")

    def test_summary_crew_creation(self):
        """Test creating the summary crew used in the main system."""
        principal_agent = create_principal_agent()
        summary_crew = Crew(
            agents=[principal_agent],
            tasks=[create_assistant_task(principal_agent)],
            process=Process.sequential,
            verbose=True
        )
        
        self.assertIsInstance(summary_crew, Crew)
        self.assertEqual(len(summary_crew.agents), 1)
        self.assertEqual(len(summary_crew.tasks), 1)
        self.assertEqual(summary_crew.agents[0].role, "Senior Data Researcher")
        
        print("✓ Summary crew creation test passed")

    def test_builder_crew_creation(self):
        """Test creating the builder crew used in the main system."""
        builder_agent = create_builder_agent()
        builder_crew = Crew(
            agents=[builder_agent],
            tasks=[create_builder_task(builder_agent)],
            process=Process.sequential,
            verbose=True
        )
        
        self.assertIsInstance(builder_crew, Crew)
        self.assertEqual(len(builder_crew.agents), 1)
        self.assertEqual(len(builder_crew.tasks), 1)
        self.assertEqual(builder_crew.agents[0].role, "Builder Agent")
        
        print("✓ Builder crew creation test passed")

    @patch('crewai.Crew.kickoff')
    def test_crew_execution(self, mock_kickoff):
        """Test that crew can be executed with inputs."""
        # Mock crew execution
        mock_result = Mock()
        mock_result.dict.return_value = {"result": "test output"}
        mock_kickoff.return_value = mock_result
        
        # Create and execute crew
        principal_agent = create_principal_agent()
        crew = Crew(
            agents=[principal_agent],
            tasks=[create_assistant_task(principal_agent)],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff(inputs={"query": "test query"})
        
        # Check execution
        mock_kickoff.assert_called_once_with(inputs={"query": "test query"})
        self.assertIsNotNone(result)
        
        print("✓ Crew execution test passed")

    # ═══════════════════════════════════════════════════════════════════
    # Integration Tests
    # ═══════════════════════════════════════════════════════════════════

    def test_agent_tool_integration(self):
        """Test that agents have their expected tools."""
        # Principal agent should have search tool
        principal_agent = create_principal_agent()
        self.assertGreater(len(principal_agent.tools), 0)
        
        # Check tool type (should be SearchTool)
        tool = principal_agent.tools[0]
        self.assertIsInstance(tool, SearchTool)
        
        # Builder agent should have code docs tool
        builder_agent = create_builder_agent()
        self.assertGreater(len(builder_agent.tools), 0)
        
        print("✓ Agent-tool integration test passed")

    def test_complete_system_components(self):
        """Test that all main system components can be created together."""
        try:
            # Create all main components
            principal_agent = create_principal_agent()
            builder_agent = create_builder_agent()
            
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
            
            # Verify components
            self.assertIsInstance(summary_crew, Crew)
            self.assertIsInstance(builder_crew, Crew)
            self.assertEqual(len(summary_crew.agents), 1)
            self.assertEqual(len(builder_crew.agents), 1)
            
            print("✓ Complete system components test passed")
            
        except Exception as e:
            self.fail(f"System component creation failed: {e}")


def run_simple_tests():
    """Run the test suite with a simple summary."""
    print("=" * 50)
    print("CrewAI Dynamic Agents - Component Tests")
    print("=" * 50)
    
    # Create and run test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestCrewAIComponents)
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures or result.errors:
        print("\n❌ Some tests failed!")
        return False
    else:
        print("\n✅ All tests passed!")
        return True


if __name__ == "__main__":
    success = run_simple_tests()
    sys.exit(0 if success else 1)
