"""
Agent State for Voice-to-Agile MVP.
Shared state that flows through the LangGraph pipeline.
All agents read from and write to this state.
"""
from typing import TypedDict, List, Dict, Optional, Any
from datetime import datetime
from models.schemas import (
    ProblemBrief, EnrichedContext, ClarificationQuestion,
    BacklogSkeleton, ExpandedStory, ComplianceMapping, DependencyGraph
)


class AgentState(TypedDict, total=False):
    """
    Shared state for the Voice-to-Agile pipeline.
    total=False means all fields are optional.
    """
    # Session
    session_id: str
    schema_version: str
    raw_input: str
    input_type: str  # text | voice | document
    current_stage: str

    # Agent 1: Intake
    problem_brief: Optional[ProblemBrief]

    # Agent 2: RAG Retrieval
    retrieved_chunks: List[dict]
    enriched_context: Optional[EnrichedContext]

    # Agent 3: Elicitation
    clarification_questions: List[ClarificationQuestion]

    # Gate 1 results
    gate_1_decision: str  # approve | reject | modify
    gate_1_feedback: str
    gate_1_answers: Dict[str, str]

    # Agent 4: Skeleton
    backlog_skeleton: Optional[BacklogSkeleton]

    # Gate 2 results
    gate_2_decision: str
    gate_2_feedback: str

    # Agent 5: Expansion
    expanded_stories: List[ExpandedStory]

    # Gate 3 results
    gate_3_decision: str
    gate_3_feedback: str

    # Agent 6: Compliance
    compliance_mappings: List[ComplianceMapping]

    # Agent 7: Dependencies
    dependency_graph: Optional[DependencyGraph]

    # Metadata
    stage_timings: Dict[str, float]
    errors: List[str]
    warnings: List[str]


def create_initial_state(
    session_id: str,
    raw_input: str,
    input_type: str = "text"
) -> AgentState:
    """Create a fresh initial state for a new pipeline run."""
    return AgentState(
        session_id=session_id,
        schema_version="1.0",
        raw_input=raw_input,
        input_type=input_type,
        current_stage="initialized",
        problem_brief=None,
        retrieved_chunks=[],
        enriched_context=None,
        clarification_questions=[],
        gate_1_decision="",
        gate_1_feedback="",
        gate_1_answers={},
        backlog_skeleton=None,
        gate_2_decision="",
        gate_2_feedback="",
        expanded_stories=[],
        gate_3_decision="",
        gate_3_feedback="",
        compliance_mappings=[],
        dependency_graph=None,
        stage_timings={},
        errors=[],
        warnings=[],
    )


def update_stage(state: AgentState, stage: str) -> AgentState:
    """Update the current stage."""
    state["current_stage"] = stage
    return state


def log_error(state: AgentState, error: str) -> AgentState:
    """Add an error to the state."""
    if "errors" not in state:
        state["errors"] = []
    state["errors"].append(f"[{datetime.now().isoformat()}] {error}")
    return state


def log_warning(state: AgentState, warning: str) -> AgentState:
    """Add a warning to the state."""
    if "warnings" not in state:
        state["warnings"] = []
    state["warnings"].append(f"[{datetime.now().isoformat()}] {warning}")
    return state


def get_stage_duration(state: AgentState, stage: str) -> float:
    """Get duration for a specific stage."""
    return state.get("stage_timings", {}).get(stage, 0.0)


def get_total_duration(state: AgentState) -> float:
    """Get total pipeline duration."""
    return sum(state.get("stage_timings", {}).values())


def is_stage_complete(state: AgentState, stage: str) -> bool:
    """Check if a stage has completed."""
    return stage in state.get("stage_timings", {})


def get_state_summary(state: AgentState) -> Dict[str, Any]:
    """Get a summary of the current state."""
    return {
        "session_id": state.get("session_id", ""),
        "current_stage": state.get("current_stage", "unknown"),
        "has_problem_brief": state.get("problem_brief") is not None,
        "has_enriched_context": state.get("enriched_context") is not None,
        "num_questions": len(state.get("clarification_questions", [])),
        "has_skeleton": state.get("backlog_skeleton") is not None,
        "num_expanded_stories": len(state.get("expanded_stories", [])),
        "num_compliance_mappings": len(state.get("compliance_mappings", [])),
        "has_dependency_graph": state.get("dependency_graph") is not None,
        "total_duration": get_total_duration(state),
        "num_errors": len(state.get("errors", [])),
        "num_warnings": len(state.get("warnings", [])),
    }


__all__ = [
    "AgentState", "create_initial_state", "update_stage",
    "log_error", "log_warning", "get_stage_duration",
    "get_total_duration", "is_stage_complete", "get_state_summary",
]
