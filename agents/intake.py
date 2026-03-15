"""
Agent 1: Intake - Extract ProblemBrief from raw user input.
Uses GPT-4o-mini with structured output.
"""
import json
import time
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import OPENAI_API_KEY, LLM_MODEL, LLM_TEMPERATURE
from models.schemas import ProblemBrief
from models.state import AgentState, update_stage, log_error

INTAKE_SYSTEM_PROMPT = """You are a senior business analyst expert at extracting structured requirements from natural language.

Given user input describing a software system, extract a structured ProblemBrief with these fields:
- domain_name: The business domain (e.g., "Hospital Management System")
- business_entities: Key data entities (minimum 3)
- user_personas: Types of users (minimum 2)
- functional_areas: Major functional areas (minimum 3)
- constraints: Technical or business constraints mentioned
- compliance_hints: Any regulatory frameworks mentioned (HIPAA, SOC2, GDPR, ISO27001)

Respond ONLY with valid JSON matching this structure. No markdown, no explanation."""

INTAKE_USER_PROMPT = """Extract a structured ProblemBrief from this requirements description:

{raw_input}

Respond with JSON:
{{
  "domain_name": "...",
  "business_entities": ["..."],
  "user_personas": ["..."],
  "functional_areas": ["..."],
  "constraints": ["..."],
  "compliance_hints": ["..."]
}}"""


def run(state: AgentState) -> AgentState:
    """Agent 1: Extract ProblemBrief from raw input."""
    start_time = time.time()
    state = update_stage(state, "intake")
    
    raw_input = state.get("raw_input", "")
    if not raw_input.strip():
        state = log_error(state, "Agent 1: Empty input received")
        return state

    try:
        llm = ChatOpenAI(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            api_key=OPENAI_API_KEY,
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", INTAKE_SYSTEM_PROMPT),
            ("human", INTAKE_USER_PROMPT),
        ])

        chain = prompt | llm
        response = chain.invoke({"raw_input": raw_input})

        # Parse response
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        data = json.loads(content)
        problem_brief = ProblemBrief(**data)
        state["problem_brief"] = problem_brief

    except Exception as e:
        state = log_error(state, f"Agent 1 error: {str(e)}")

    duration = time.time() - start_time
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["intake"] = duration
    return state


__all__ = ["run"]
