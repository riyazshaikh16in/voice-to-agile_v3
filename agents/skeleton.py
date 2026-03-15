"""
Agent 4: Skeleton - Generate BacklogSkeleton with Modules/Epics/Stories.
"""
import json
import time
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import OPENAI_API_KEY, LLM_MODEL, LLM_TEMPERATURE
from models.schemas import (
    BacklogSkeleton, Module, Epic, StoryStub, IDGenerator
)
from models.state import AgentState, update_stage, log_error

SKELETON_PROMPT = """You are a senior agile product owner. Create a complete backlog skeleton.

Problem Brief:
Domain: {domain_name}
Entities: {entities}
Personas: {personas}
Functional Areas: {areas}
Constraints: {constraints}
Compliance: {compliance}

Gate 1 Feedback: {gate_feedback}

Generate a backlog with 2-4 modules, each with 1-3 epics, each with 2-4 user stories.
Use format: As a [persona], I want [action], so that [value]

Respond ONLY with JSON:
{{
  "modules": [
    {{
      "module_id": "MOD-001",
      "name": "Module Name",
      "description": "...",
      "epics": [
        {{
          "epic_id": "EPIC-001",
          "title": "Epic Title",
          "description": "...",
          "stories": [
            {{
              "story_id": "US-001",
              "title": "Story Title",
              "as_a": "role",
              "i_want": "action",
              "so_that": "value"
            }}
          ]
        }}
      ]
    }}
  ]
}}"""


def run(state: AgentState) -> AgentState:
    """Agent 4: Generate BacklogSkeleton."""
    start_time = time.time()
    state = update_stage(state, "skeleton")

    pb = state.get("problem_brief")
    if not pb:
        state = log_error(state, "Agent 4: No problem brief")
        return state

    try:
        llm = ChatOpenAI(model=LLM_MODEL, temperature=0.3, api_key=OPENAI_API_KEY)
        prompt = ChatPromptTemplate.from_messages([("human", SKELETON_PROMPT)])
        chain = prompt | llm

        gate_feedback = state.get("gate_1_feedback", "No additional feedback")
        response = chain.invoke({
            "domain_name": pb.domain_name,
            "entities": ", ".join(pb.business_entities),
            "personas": ", ".join(pb.user_personas),
            "areas": ", ".join(pb.functional_areas),
            "constraints": ", ".join(pb.constraints) or "None",
            "compliance": ", ".join(pb.compliance_hints) or "None",
            "gate_feedback": gate_feedback,
        })

        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        data = json.loads(content)
        
        # Build BacklogSkeleton from parsed data
        modules = []
        total_stories = 0
        for mod_data in data.get("modules", []):
            epics = []
            for epic_data in mod_data.get("epics", []):
                stories = []
                for story_data in epic_data.get("stories", []):
                    stories.append(StoryStub(**story_data))
                    total_stories += 1
                epics.append(Epic(
                    epic_id=epic_data["epic_id"],
                    title=epic_data["title"],
                    description=epic_data.get("description", ""),
                    stories=stories
                ))
            modules.append(Module(
                module_id=mod_data["module_id"],
                name=mod_data["name"],
                description=mod_data.get("description", ""),
                epics=epics
            ))

        skeleton = BacklogSkeleton(
            modules=modules,
            total_stories=total_stories,
            generated_at=datetime.now()
        )
        state["backlog_skeleton"] = skeleton

    except Exception as e:
        state = log_error(state, f"Agent 4 error: {str(e)}")

    duration = time.time() - start_time
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["skeleton"] = duration
    return state


__all__ = ["run"]
