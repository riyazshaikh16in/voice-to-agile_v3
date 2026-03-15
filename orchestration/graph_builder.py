"""
LangGraph Pipeline Builder for Voice-to-Agile MVP.
7-agent pipeline with 3 human approval gates.
"""
from langgraph.graph import StateGraph, END
from models.state import AgentState

# Import all agents
from agents.intake import run as intake_run
from agents.rag_retrieval import run as rag_retrieval_run
from agents.elicitation import run as elicitation_run
from agents.skeleton import run as skeleton_run
from agents.expansion import run as expansion_run
from agents.compliance import run as compliance_run
from agents.dependencies import run as dependencies_run

# Import human gates
from orchestration.human_gates import (
    gate_elicitation, gate_skeleton, gate_expansion,
    route_after_gate_1, route_after_gate_2, route_after_gate_3
)


def build_pipeline() -> StateGraph:
    """
    Build the complete Voice-to-Agile pipeline.
    
    Flow:
    START -> intake -> rag_retrieval -> elicitation -> gate_1
        -> (approve) skeleton -> gate_2
        -> (approve) expansion -> gate_3
        -> (approve) compliance -> dependencies -> END
    """
    graph = StateGraph(AgentState)

    # ============== ADD AGENT NODES ==============
    graph.add_node("intake", intake_run)
    graph.add_node("rag_retrieval", rag_retrieval_run)
    graph.add_node("elicitation", elicitation_run)
    graph.add_node("skeleton", skeleton_run)
    graph.add_node("expansion", expansion_run)
    graph.add_node("compliance", compliance_run)
    graph.add_node("dependencies", dependencies_run)

    # ============== ADD GATE NODES ==============
    graph.add_node("gate_1", gate_elicitation)
    graph.add_node("gate_2", gate_skeleton)
    graph.add_node("gate_3", gate_expansion)

    # ============== LINEAR EDGES ==============
    graph.set_entry_point("intake")
    graph.add_edge("intake", "rag_retrieval")
    graph.add_edge("rag_retrieval", "elicitation")
    graph.add_edge("elicitation", "gate_1")

    # ============== CONDITIONAL EDGES (Gates) ==============
    graph.add_conditional_edges("gate_1", route_after_gate_1, {
        "skeleton": "skeleton",
        "elicitation": "elicitation",
    })

    graph.add_edge("skeleton", "gate_2")
    graph.add_conditional_edges("gate_2", route_after_gate_2, {
        "expansion": "expansion",
        "skeleton": "skeleton",
    })

    graph.add_edge("expansion", "gate_3")
    graph.add_conditional_edges("gate_3", route_after_gate_3, {
        "compliance": "compliance",
        "expansion": "expansion",
    })

    # ============== FINAL EDGES ==============
    graph.add_edge("compliance", "dependencies")
    graph.add_edge("dependencies", END)

    return graph


def compile_pipeline():
    """Build and compile the pipeline for execution."""
    graph = build_pipeline()
    return graph.compile()


__all__ = ["build_pipeline", "compile_pipeline"]
