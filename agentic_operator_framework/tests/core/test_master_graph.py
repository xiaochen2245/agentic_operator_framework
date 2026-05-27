import pytest
from langgraph.graph import StateGraph
from langgraph.graph.state import CompiledStateGraph
from agentic_operator_framework.core.master_graph import (
    MasterGraphBuilder,
    task_decomposition_node,
    agent_dispatch_node,
    _get_next_node,
)
from agentic_operator_framework.core.state import AgenticState

def test_master_graph_builder_creates_graph():
    builder = MasterGraphBuilder()
    graph = builder.build()
    assert isinstance(graph, CompiledStateGraph)
    assert "task_decomposition" in graph.nodes
    assert "agent_dispatch" in graph.nodes
    assert "operator_gen_subgraph" in graph.nodes

def test_task_decomposition_node():
    state = AgenticState()
    state.task_input = {"op_type": "matmul", "hardware": "310P"}
    result_state = task_decomposition_node(state)
    assert result_state.current_phase == "phase_0"

def test_get_next_node_routes_to_operator_gen():
    state = AgenticState()
    state.current_phase = "phase_0"
    next_node = _get_next_node(state)
    assert next_node == "operator_gen_subgraph"

def test_get_next_node_routes_to_completed():
    state = AgenticState()
    state.current_phase = "completed"
    next_node = _get_next_node(state)
    assert next_node == "completed"