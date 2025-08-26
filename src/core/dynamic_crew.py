import json
import re
import textwrap
from typing import Dict, List

from crewai import Crew, Process

from config.settings import JSON_DIR, PYTHON_DIR
from src.models.task_models import AgenticOutputModel


def _sanitise_str_assignment(line: str) -> str:
    """
    Ensure the RHS of role= / goal= / backstory= is a valid Python string
    literal by rebuilding it with repr() to safely escape quotes.
    """
    # Match lines like "role=Something," (quotes optional, trailing comma required)
    str_assign_re = re.compile(r"^\s*(role|goal|backstory)\s*=\s*(?P<value>.*?),\s*$")
    
    m = str_assign_re.match(line)
    if not m:
        return line  # not one of the assignments we care about

    raw_value: str = m.group("value").strip()

    # Remove one pair of surrounding quotes if present so we can rebuild
    if (raw_value.startswith("\"") and raw_value.endswith("\"")) or (
        raw_value.startswith("'") and raw_value.endswith("'")):
        raw_value = raw_value[1:-1]

    safe_literal = repr(raw_value)  # e.g. "story's" → '"story\'s"'
    key = m.group(1)
    return f"{key}={safe_literal},"


def agent_task_crew_code(query: str, summary_crew, builder_crew) -> None:
    """
    Build a specialized Crew to answer query and save artifacts.
    
    Pipeline:
    1. Summarize the overall request with summary_crew
    2. Generate agent/task code for every sub-task with builder_crew
    3. Assemble that code into a temporary module, exec() it to obtain Agent/Task objects
    4. Run a new Crew with the generated agents and tasks
    5. Persist all artifacts (summary, crew output JSON, and standalone .py)
    """
    
    # 1️⃣ Summarize the overall query
    summary = summary_crew.kickoff(inputs={"query": query}).pydantic
    (JSON_DIR / "summary.json").write_text(
        json.dumps(summary.dict(), indent=2), encoding="utf-8"
    )

    agent_blocks: List[str] = []
    task_blocks: List[str] = []
    agent_names: List[str] = []
    task_names: List[str] = []

    # 2️⃣ Generate the agent/task source code for each sub-task
    for st in summary.subtasks:
        spec = builder_crew.kickoff(
            inputs={
                "agent_name": st.assigned_to,
                "agent_role": st.role_of_agent,
                "agent_goal": st.task,
                "agent_backstory": st.backstory_of_agent,
                "tools_required": st.assigned_tools,
                "task_name": f"{st.assigned_to}_task",
                "task_description": st.task,
                "task_expected_output": st.output_format,
                "task_output_pydantic": "AgenticOutputModel",
            }
        ).pydantic

        # Post-process agent code
        empty_tools = not st.assigned_tools or all(
            t.lower() == "none" for t in st.assigned_tools
        )
        processed_agent_lines: List[str] = []
        for ln in spec.agent_code.splitlines():
            if "tools=" in ln:
                processed_agent_lines.append(
                    f"# {ln}" if empty_tools else re.sub(r"([\'\"])([\w\.]+)\1", r"\2", ln)
                )
            else:
                processed_agent_lines.append(_sanitise_str_assignment(ln))
        agent_blocks.append("\n".join(processed_agent_lines))

        # Post-process task code (strip quotes around output model)
        processed_task_code = "\n".join(
            re.sub(
                r"output_pydantic\s*=\s*[\'\"]([\w\.]+)[\'\"]", r"output_pydantic=\1", ln
            )
            if "output_pydantic=" in ln else ln
            for ln in spec.task_code.splitlines()
        )
        task_blocks.append(processed_task_code)

        agent_names.append(spec.agent_name)
        task_names.append(spec.task_name)

    # 3️⃣ Assemble a runnable source string
    combined_src = "\n\n".join(
        textwrap.dedent(a) + "\n\n" + textwrap.dedent(t)
        for a, t in zip(agent_blocks, task_blocks)
    )

    # Optional: write the assembled code for debugging
    (PYTHON_DIR / "debug_combined_src.py").write_text(combined_src, encoding="utf-8")

    # 4️⃣ Execute the assembled code - materialize Agent/Task objects
    exec_ns: Dict[str, object] = globals().copy()  # expose all globals
    exec_ns["AgenticOutputModel"] = AgenticOutputModel  # ensure model in scope
    exec(combined_src, exec_ns)

    agents = [exec_ns[name] for name in agent_names]
    tasks = [exec_ns[name] for name in task_names]

    crew = Crew(
        agents=agents,
        tasks=tasks,
        process=Process.sequential,
        verbose=True,
    )

    crew_output = crew.kickoff(inputs={"query": query})
    (JSON_DIR / "all_agents_crew_output.json").write_text(
        json.dumps(crew_output.dict(), indent=2), encoding="utf-8"
    )

    # 5️⃣ Persist a standalone .py that can be reused independently
    final_src = (
        "from __future__ import annotations\n"
        "from typing import Any, Dict, List\n\n"
        "from crewai import Agent, Task, Crew, Process\n"
        "from pydantic import BaseModel\n\n"
        "# === Shared output schema for all tasks ===\n"
        "class AgenticOutputModel(BaseModel):\n"
        "    query: str\n"
        "    output: List[Dict[str, Any]]\n\n"
        + combined_src
        + "\n# === Ready-to-run crew ===\n"
        + "crew = Crew(\n"
        + f"    agents=[{', '.join(agent_names)}],\n"
        + f"    tasks=[{', '.join(task_names)}],\n"
        + "    process=Process.sequential,\n"
        + "    verbose=True,\n"
        + ")\n\n"
        + "if __name__ == '__main__':\n"
        + "    query = input('🔍 Enter your query: ')\n"
        + "    print(crew.kickoff(inputs={'query': query}).model_dump())\n"
    )
    (PYTHON_DIR / "all_agents_tasks.py").write_text(final_src, encoding="utf-8")

    print("✅ Crew executed; artifacts saved to", JSON_DIR, "and", PYTHON_DIR)
