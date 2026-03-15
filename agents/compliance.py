"""
Agent 6: Compliance - Map stories to HIPAA/SOC2/GDPR/ISO27001 controls.
"""
import json
import time
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import OPENAI_API_KEY, LLM_MODEL
from models.schemas import ComplianceMapping
from models.state import AgentState, update_stage, log_error

COMPLIANCE_PROMPT = """You are a compliance expert. Map user stories to regulatory controls.

Frameworks to check: {frameworks}

Stories:
{stories_json}

For each relevant control, create a mapping with REAL control IDs:
- HIPAA: 164.312(a)(1), 164.312(b), 164.312(c)(1), 164.312(e)(1), 164.308(a)(1)
- SOC2: CC6.1, CC6.6, CC7.1, CC7.2, CC8.1
- GDPR: Art.5, Art.6, Art.7, Art.25, Art.32, Art.33
- ISO27001: A.5, A.6, A.8, A.9, A.12, A.14

Respond ONLY with JSON array:
[{{
  "control_id": "164.312(a)(1)",
  "control_name": "Access Control",
  "framework": "HIPAA",
  "control_description": "Implement technical policies for electronic access",
  "coverage_level": "full",
  "linked_story_ids": ["US-001", "US-003"],
  "rationale": "Story implements role-based access control"
}}]"""


def run(state: AgentState) -> AgentState:
    """Agent 6: Map stories to compliance controls."""
    start_time = time.time()
    state = update_stage(state, "compliance")

    pb = state.get("problem_brief")
    expanded = state.get("expanded_stories", [])
    
    if not expanded:
        state = log_error(state, "Agent 6: No expanded stories")
        return state

    frameworks = pb.compliance_hints if pb else ["HIPAA", "SOC2"]
    if not frameworks:
        frameworks = ["HIPAA", "SOC2"]

    try:
        stories_summary = []
        for es in expanded:
            stories_summary.append({
                "story_id": es.story_stub.story_id,
                "title": es.story_stub.title,
                "description": es.full_description[:200],
            })

        llm = ChatOpenAI(model=LLM_MODEL, temperature=0.2, api_key=OPENAI_API_KEY)
        prompt = ChatPromptTemplate.from_messages([("human", COMPLIANCE_PROMPT)])
        chain = prompt | llm

        response = chain.invoke({
            "frameworks": ", ".join(frameworks),
            "stories_json": json.dumps(stories_summary, indent=2),
        })

        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        mappings_data = json.loads(content)
        mappings = [ComplianceMapping(**m) for m in mappings_data]
        state["compliance_mappings"] = mappings

    except Exception as e:
        state = log_error(state, f"Agent 6 error: {str(e)}")

    duration = time.time() - start_time
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["compliance"] = duration
    return state


__all__ = ["run"]
