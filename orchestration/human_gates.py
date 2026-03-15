"""
Human Approval Gates for Voice-to-Agile Pipeline.
3 gates with conditional routing for approve/reject.
"""
from typing import Literal
from models.state import AgentState, update_stage


def gate_elicitation(state: AgentState) -> AgentState:
    """Gate 1: Review clarification questions after Agent 3."""
    state = update_stage(state, "gate_1")
    # In Streamlit UI mode, decision is set via session state
    # Default to approve if decision already set
    if not state.get("gate_1_decision"):
        state["gate_1_decision"] = "approve"
    return state


def gate_skeleton(state: AgentState) -> AgentState:
    """Gate 2: Review backlog skeleton after Agent 4."""
    state = update_stage(state, "gate_2")
    if not state.get("gate_2_decision"):
        state["gate_2_decision"] = "approve"
    return state


def gate_expansion(state: AgentState) -> AgentState:
    """Gate 3: Review expanded stories after Agent 5."""
    state = update_stage(state, "gate_3")
    if not state.get("gate_3_decision"):
        state["gate_3_decision"] = "approve"
    return state


def route_after_gate_1(state: AgentState) -> Literal["skeleton", "elicitation"]:
    """Route after Gate 1: approve -> skeleton, reject -> re-elicitation."""
    decision = state.get("gate_1_decision", "approve")
    if decision == "reject":
        return "elicitation"
    return "skeleton"


def route_after_gate_2(state: AgentState) -> Literal["expansion", "skeleton"]:
    """Route after Gate 2: approve -> expansion, reject -> re-skeleton."""
    decision = state.get("gate_2_decision", "approve")
    if decision == "reject":
        return "skeleton"
    return "expansion"


def route_after_gate_3(state: AgentState) -> Literal["compliance", "expansion"]:
    """Route after Gate 3: approve -> compliance, reject -> re-expansion."""
    decision = state.get("gate_3_decision", "approve")
    if decision == "reject":
        return "expansion"
    return "compliance"


__all__ = [
    "gate_elicitation", "gate_skeleton", "gate_expansion",
    "route_after_gate_1", "route_after_gate_2", "route_after_gate_3",
]
