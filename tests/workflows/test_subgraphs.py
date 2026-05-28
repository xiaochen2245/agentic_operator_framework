import pytest
from agentic_operator_framework.workflows.subgraphs import (
    CANNbotPhaseRunner,
    PhaseConfig,
)
from agentic_operator_framework.core.state import AgenticState

def test_cannbot_phase_runner_phase_0():
    config = PhaseConfig(
        phase_id="phase_0",
        agent_role="analyzer",
        required_verification=["baseline_established"],
    )
    runner = CANNbotPhaseRunner(config)
    state = AgenticState()
    state.current_phase = "phase_0"
    result = runner.execute(state)
    assert result.subgraph_results.get("phase_0_verified") == True

def test_cannbot_phase_runner_enforces_gate():
    config = PhaseConfig(
        phase_id="phase_1",
        agent_role="implementer",
        required_verification=["correctness_check"],
    )
    runner = CANNbotPhaseRunner(config)
    state = AgenticState()
    state.current_phase = "phase_1"
    state.subgraph_results["verification_failed"] = True
    result = runner.execute(state)
    assert result.error is not None