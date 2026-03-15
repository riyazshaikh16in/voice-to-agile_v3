"""
Pipeline Runner for Voice-to-Agile MVP.
Clean API for Team 2 UI to trigger and manage pipeline execution.
"""
import uuid
import time
from typing import Dict, Any, Optional, Callable
from models.state import AgentState, create_initial_state, get_state_summary
from orchestration.graph_builder import compile_pipeline


class PipelineRunner:
    """
    Manages pipeline execution with step-by-step control.
    
    Usage (auto-approve all gates):
        runner = PipelineRunner()
        result = runner.run("Build a hospital management system")
    
    Usage (step-by-step with UI):
        runner = PipelineRunner()
        runner.initialize("Build a hospital management system")
        state = runner.run_until_gate()  # Runs until gate_1
        runner.approve_gate(1, feedback="Looks good")
        state = runner.run_until_gate()  # Runs until gate_2
        ...
    """

    def __init__(self):
        self._compiled = None
        self._state: Optional[AgentState] = None
        self._session_id: str = ""

    @property
    def compiled_graph(self):
        if self._compiled is None:
            self._compiled = compile_pipeline()
        return self._compiled

    @property
    def state(self) -> Optional[AgentState]:
        return self._state

    def initialize(self, raw_input: str, input_type: str = "text", session_id: str = None) -> AgentState:
        """Initialize a new pipeline run."""
        self._session_id = session_id or str(uuid.uuid4())
        self._state = create_initial_state(self._session_id, raw_input, input_type)
        return self._state

    def run(self, raw_input: str, input_type: str = "text", session_id: str = None) -> AgentState:
        """Run the full pipeline with auto-approved gates."""
        state = self.initialize(raw_input, input_type, session_id)
        
        # Pre-set all gates to approve for auto-run
        state["gate_1_decision"] = "approve"
        state["gate_2_decision"] = "approve"
        state["gate_3_decision"] = "approve"

        start_time = time.time()
        try:
            result = self.compiled_graph.invoke(state)
            self._state = result
        except Exception as e:
            if self._state:
                self._state["errors"] = self._state.get("errors", []) + [f"Pipeline error: {str(e)}"]
            raise

        return self._state

    def run_until_gate(self, callback: Optional[Callable] = None) -> AgentState:
        """Run pipeline until next human gate is reached."""
        if not self._state:
            raise RuntimeError("Pipeline not initialized. Call initialize() first.")
        
        try:
            result = self.compiled_graph.invoke(self._state)
            self._state = result
        except Exception as e:
            if self._state:
                self._state["errors"] = self._state.get("errors", []) + [str(e)]

        return self._state

    def approve_gate(self, gate_number: int, feedback: str = ""):
        """Approve a human gate."""
        if not self._state:
            raise RuntimeError("Pipeline not initialized")
        self._state[f"gate_{gate_number}_decision"] = "approve"
        self._state[f"gate_{gate_number}_feedback"] = feedback

    def reject_gate(self, gate_number: int, feedback: str = ""):
        """Reject a human gate (triggers re-run of previous agent)."""
        if not self._state:
            raise RuntimeError("Pipeline not initialized")
        self._state[f"gate_{gate_number}_decision"] = "reject"
        self._state[f"gate_{gate_number}_feedback"] = feedback

    def get_summary(self) -> Dict[str, Any]:
        """Get current pipeline state summary."""
        if not self._state:
            return {"status": "not_initialized"}
        return get_state_summary(self._state)

    def run_single_agent(self, agent_name: str) -> AgentState:
        """Run a single agent for testing/debugging."""
        agent_map = {
            "intake": "agents.intake",
            "rag_retrieval": "agents.rag_retrieval",
            "elicitation": "agents.elicitation",
            "skeleton": "agents.skeleton",
            "expansion": "agents.expansion",
            "compliance": "agents.compliance",
            "dependencies": "agents.dependencies",
        }
        
        if agent_name not in agent_map:
            raise ValueError(f"Unknown agent: {agent_name}")
        
        import importlib
        module = importlib.import_module(agent_map[agent_name])
        self._state = module.run(self._state)
        return self._state


__all__ = ["PipelineRunner"]
