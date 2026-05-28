import pytest
from agentic_operator_framework.core.state import AgenticState

def test_agentic_state_initialization():
    state = AgenticState()
    assert state.task_input is None
    assert state.current_phase == "init"
    assert len(state.execution_history) == 0

def test_agentic_state_task_assignment():
    state = AgenticState()
    state = state.assign_task("matmul_op", "310P")
    assert state.task_input.op_type == "matmul_op"
    assert state.task_input.hardware == "310P"
    assert state.current_phase == "phase_0"