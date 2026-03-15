"""
Agent 3: Elicitation - Generate clarification questions from ProblemBrief + RAG context.
"""
import json
import time
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import OPENAI_API_KEY, LLM_MODEL, LLM_TEMPERATURE
from models.schemas import ClarificationQuestion
from models.state import AgentState, update_stage, log_error

ELICITATION_PROMPT = """You are a senior requirements analyst. Given a problem brief and context, generate 5-8 clarification questions.

Categories: scope, technical, compliance, user, integration
Priorities: high, medium, low

Problem Brief:
Domain: {domain_name}
Entities: {entities}
Personas: {personas}
Areas: {areas}
Constraints: {constraints}
Compliance: {compliance}

Additional Context:
{rag_context}

Generate questions as JSON array:
[{{"question_id": "Q-001", "question": "...", "category": "scope", "priority": "high", "default_answer": "..."}}]

Respond ONLY with the JSON array."""


def run(state: AgentState) -> AgentState:
    """Agent 3: Generate clarification questions."""
    start_time = time.time()
    state = update_stage(state, "elicitation")

    pb = state.get("problem_brief")
    if not pb:
        state = log_error(state, "Agent 3: No problem brief")
        return state

    try:
        # Gather RAG context
        rag_context = ""
        chunks = state.get("retrieved_chunks", [])
        if chunks:
            rag_context = "\n".join(
                c.get("content", c.content if hasattr(c, "content") else str(c))
                for c in chunks[:5]
            )

        llm = ChatOpenAI(model=LLM_MODEL, temperature=LLM_TEMPERATURE, api_key=OPENAI_API_KEY)
        prompt = ChatPromptTemplate.from_messages([
            ("human", ELICITATION_PROMPT)
        ])

        chain = prompt | llm
        response = chain.invoke({
            "domain_name": pb.domain_name,
            "entities": ", ".join(pb.business_entities),
            "personas": ", ".join(pb.user_personas),
            "areas": ", ".join(pb.functional_areas),
            "constraints": ", ".join(pb.constraints) or "None specified",
            "compliance": ", ".join(pb.compliance_hints) or "None specified",
            "rag_context": rag_context or "No additional context available."
        })

        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        questions_data = json.loads(content)
        questions = [ClarificationQuestion(**q) for q in questions_data]
        state["clarification_questions"] = questions

    except Exception as e:
        state = log_error(state, f"Agent 3 error: {str(e)}")

    duration = time.time() - start_time
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["elicitation"] = duration
    return state


__all__ = ["run"]
