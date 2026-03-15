"""
Agent 5: Expansion - Expand StoryStubs into full stories with AC + tests.
"""
import json
import time
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import OPENAI_API_KEY, LLM_MODEL, LLM_TEMPERATURE
from models.schemas import (
    ExpandedStory, AcceptanceCriterion, TestScenario, IDGenerator
)
from models.state import AgentState, update_stage, log_error

EXPANSION_PROMPT = """You are a senior agile analyst. Expand each user story stub into a full story.

For each story, provide:
1. full_description: Detailed description
2. acceptance_criteria: 2-3 Given-When-Then criteria
3. test_scenarios: 1-2 test scenarios
4. priority: must-have, should-have, could-have, or wont-have

Stories to expand:
{stories_json}

Domain context: {domain_name}
Compliance requirements: {compliance}

Respond ONLY with JSON array:
[{{
  "story_id": "US-001",
  "title": "...",
  "as_a": "...",
  "i_want": "...",
  "so_that": "...",
  "full_description": "...",
  "acceptance_criteria": [
    {{"ac_id": "AC-001", "given": "...", "when": "...", "then": "..."}}
  ],
  "test_scenarios": [
    {{"test_id": "TC-001", "name": "...", "type": "functional", "steps": ["..."], "expected_result": "..."}}
  ],
  "priority": "must-have"
}}]"""


def run(state: AgentState) -> AgentState:
    """Agent 5: Expand stories."""
    start_time = time.time()
    state = update_stage(state, "expansion")

    skeleton = state.get("backlog_skeleton")
    if not skeleton:
        state = log_error(state, "Agent 5: No backlog skeleton")
        return state

    pb = state.get("problem_brief")
    try:
        # Collect all story stubs
        all_stubs = []
        for module in skeleton.modules:
            for epic in module.epics:
                for story in epic.stories:
                    all_stubs.append(story.model_dump())

        llm = ChatOpenAI(model=LLM_MODEL, temperature=0.3, api_key=OPENAI_API_KEY)
        prompt = ChatPromptTemplate.from_messages([("human", EXPANSION_PROMPT)])
        chain = prompt | llm

        response = chain.invoke({
            "stories_json": json.dumps(all_stubs, indent=2),
            "domain_name": pb.domain_name if pb else "Unknown",
            "compliance": ", ".join(pb.compliance_hints) if pb else "None",
        })

        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        expanded_data = json.loads(content)
        expanded_stories = []
        
        for item in expanded_data:
            from models.schemas import StoryStub
            stub = StoryStub(
                story_id=item["story_id"],
                title=item["title"],
                as_a=item["as_a"],
                i_want=item["i_want"],
                so_that=item["so_that"]
            )
            acs = [AcceptanceCriterion(**ac) for ac in item.get("acceptance_criteria", [])]
            tests = [TestScenario(**ts) for ts in item.get("test_scenarios", [])]
            
            expanded = ExpandedStory(
                story_stub=stub,
                full_description=item.get("full_description", ""),
                acceptance_criteria=acs,
                test_scenarios=tests,
                priority=item.get("priority", "should-have")
            )
            expanded_stories.append(expanded)

        state["expanded_stories"] = expanded_stories

    except Exception as e:
        state = log_error(state, f"Agent 5 error: {str(e)}")

    duration = time.time() - start_time
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["expansion"] = duration
    return state


__all__ = ["run"]
