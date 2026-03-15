"""
Agent 7: Dependencies - Build dependency graph with critical path.
"""
import json
import time
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import OPENAI_API_KEY, LLM_MODEL
from models.schemas import DependencyEdge, DependencyGraph
from models.state import AgentState, update_stage, log_error

DEPENDENCY_PROMPT = """You are a technical architect analyzing dependencies between user stories and modules.

Modules and Stories:
{backlog_json}

Identify dependencies:
- requires: Story A must be done before Story B
- blocks: Story A blocks Story B
- related_to: Stories are related

Also identify the critical path (sequence of dependent stories that determines minimum timeline).

Respond ONLY with JSON:
{{
  "edges": [
    {{"from_id": "US-001", "to_id": "US-003", "dependency_type": "requires", "description": "..."}}
  ],
  "critical_path": ["US-001", "US-003", "US-005"]
}}"""


def run(state: AgentState) -> AgentState:
    """Agent 7: Build dependency graph."""
    start_time = time.time()
    state = update_stage(state, "dependencies")

    skeleton = state.get("backlog_skeleton")
    if not skeleton:
        state = log_error(state, "Agent 7: No backlog skeleton")
        return state

    try:
        # Build summary for LLM
        backlog_summary = []
        for module in skeleton.modules:
            mod_info = {"module": module.name, "stories": []}
            for epic in module.epics:
                for story in epic.stories:
                    mod_info["stories"].append({
                        "id": story.story_id,
                        "title": story.title,
                        "description": f"As a {story.as_a}, I want {story.i_want}"
                    })
            backlog_summary.append(mod_info)

        llm = ChatOpenAI(model=LLM_MODEL, temperature=0.2, api_key=OPENAI_API_KEY)
        prompt = ChatPromptTemplate.from_messages([("human", DEPENDENCY_PROMPT)])
        chain = prompt | llm

        response = chain.invoke({
            "backlog_json": json.dumps(backlog_summary, indent=2)
        })

        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        data = json.loads(content)
        edges = [DependencyEdge(**e) for e in data.get("edges", [])]
        critical_path = data.get("critical_path", [])

        dep_graph = DependencyGraph(
            edges=edges,
            critical_path=critical_path,
            generated_at=datetime.now()
        )
        state["dependency_graph"] = dep_graph

    except Exception as e:
        state = log_error(state, f"Agent 7 error: {str(e)}")

    duration = time.time() - start_time
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["dependencies"] = duration
    return state


__all__ = ["run"]
