"""
Crew Builder Utility Module

This module provides alternative utility functions for building CrewAI crews 
from specifications. These functions are currently NOT used in the main 
application workflow but are kept for:

1. Future enhancements and refactoring
2. Alternative implementation approaches  
3. Testing and experimentation
4. Documentation of different crew creation patterns

Current Workflow:
    main.py → dynamic_crew.py (uses exec() approach)

Future/Alternative Workflow:
    main.py → crew_builder.py → structured crew creation

Note: The main application uses the exec() approach in dynamic_crew.py 
for maximum flexibility in dynamically generated agent code.
"""

from typing import List, Dict, Any, Optional
from crewai import Agent, Task, Crew, Process

from src.models.task_models import AgenticOutputModel


def create_crew_from_specs(
    agent_specs: List[Dict[str, Any]], 
    task_specs: List[Dict[str, Any]]
) -> Crew:
    """
    Create a Crew instance from agent and task specifications.
    
    This is an alternative approach to the exec() method used in dynamic_crew.py.
    Could be useful for more structured crew creation in future versions.
    
    Args:
        agent_specs: List of dictionaries containing agent specifications
                    Expected keys: role, goal, backstory, tools (optional)
        task_specs: List of dictionaries containing task specifications  
                   Expected keys: description, expected_output
                   
    Returns:
        Crew: Configured CrewAI Crew instance
        
    Example:
        >>> agent_specs = [{
        ...     'role': 'Data Analyst',
        ...     'goal': 'Analyze data trends',
        ...     'backstory': 'Expert in data analysis',
        ...     'tools': ['search_tool']
        ... }]
        >>> task_specs = [{
        ...     'description': 'Analyze sales data',
        ...     'expected_output': 'Sales analysis report'
        ... }]
        >>> crew = create_crew_from_specs(agent_specs, task_specs)
    """
    if len(agent_specs) != len(task_specs):
        raise ValueError("Number of agent specs must match number of task specs")
    
    agents = []
    tasks = []
    
    # Create agents from specifications
    for spec in agent_specs:
        agent = Agent(
            role=spec['role'],
            goal=spec['goal'], 
            backstory=spec['backstory'],
            tools=spec.get('tools', []),
            verbose=True
        )
        agents.append(agent)
    
    # Create tasks from specifications  
    for i, spec in enumerate(task_specs):
        task = Task(
            description=spec['description'],
            expected_output=spec['expected_output'],
            agent=agents[i],  # Assign corresponding agent
            output_pydantic=AgenticOutputModel
        )
        tasks.append(task)
    
    # Create and return crew
    return Crew(
        agents=agents,
        tasks=tasks, 
        process=Process.sequential,
        verbose=True
    )


def validate_crew_configuration(agents: List[Agent], tasks: List[Task]) -> bool:
    """
    Validate that the crew configuration is correct.
    
    Performs basic validation checks on agent-task relationships.
    Could be extended for more sophisticated validation in future versions.
    
    Args:
        agents: List of Agent instances
        tasks: List of Task instances
        
    Returns:
        bool: True if configuration is valid, False otherwise
        
    Validation checks:
        - Both agents and tasks lists are non-empty
        - Equal number of agents and tasks  
        - Each task has a corresponding agent
    """
    if not agents or not tasks:
        return False
    
    if len(agents) != len(tasks):
        return False
    
    # Check that each task has a corresponding agent
    for task in tasks:
        if task.agent not in agents:
            return False
    
    return True


def execute_crew_with_error_handling(
    crew: Crew, 
    inputs: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Execute a crew with proper error handling and logging.
    
    Wraps crew execution with comprehensive error handling.
    Useful for batch processing or automated crew execution.
    
    Args:
        crew: The Crew instance to execute
        inputs: Input parameters for the crew
        
    Returns:
        Dict containing execution results:
            - success (bool): Whether execution succeeded
            - result (Any): Crew output if successful, None if failed
            - error (str): Error message if failed, None if successful
            
    Example:
        >>> result = execute_crew_with_error_handling(crew, {"query": "test"})
        >>> if result["success"]:
        ...     print("Success:", result["result"])
        ... else:
        ...     print("Error:", result["error"])
    """
    try:
        result = crew.kickoff(inputs=inputs)
        return {
            "success": True,
            "result": result.dict() if hasattr(result, 'dict') else result,
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "result": None, 
            "error": str(e)
        }


def create_agent_from_dict(agent_spec: Dict[str, Any]) -> Agent:
    """
    Create a single Agent from a specification dictionary.
    
    Utility function for creating individual agents.
    Could be useful for agent factories or dynamic agent creation patterns.
    
    Args:
        agent_spec: Dictionary with agent configuration
                   Required: role, goal, backstory
                   Optional: tools, verbose
                   
    Returns:
        Agent: Configured CrewAI Agent instance
    """
    return Agent(
        role=agent_spec['role'],
        goal=agent_spec['goal'],
        backstory=agent_spec['backstory'],
        tools=agent_spec.get('tools', []),
        verbose=agent_spec.get('verbose', True)
    )


def create_task_from_dict(
    task_spec: Dict[str, Any], 
    agent: Agent
) -> Task:
    """
    Create a single Task from a specification dictionary.
    
    Utility function for creating individual tasks.
    Pairs with create_agent_from_dict for structured creation patterns.
    
    Args:
        task_spec: Dictionary with task configuration
                  Required: description, expected_output
                  Optional: output_pydantic
        agent: Agent instance to assign to this task
        
    Returns:
        Task: Configured CrewAI Task instance
    """
    return Task(
        description=task_spec['description'],
        expected_output=task_spec['expected_output'],
        agent=agent,
        output_pydantic=task_spec.get('output_pydantic', AgenticOutputModel)
    )


# Future Enhancement Ideas (for documentation):
"""
Potential future enhancements for this utility module:

1. Agent Templates:
   - Pre-defined agent configurations for common roles
   - Template inheritance and customization

2. Advanced Validation:  
   - Tool compatibility checking
   - Resource requirement validation
   - Circular dependency detection

3. Crew Optimization:
   - Agent-task assignment optimization
   - Load balancing across agents
   - Performance monitoring

4. Configuration Management:
   - YAML/JSON configuration file support
   - Environment-specific configurations
   - Version control for crew configurations

5. Testing Utilities:
   - Mock agent/task creation for testing
   - Crew behavior simulation
   - Performance benchmarking tools
"""
