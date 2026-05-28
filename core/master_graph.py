from langgraph.graph import StateGraph, END
from agentic_operator_framework.core.state import AgenticState

def task_decomposition_node(state: AgenticState) -> AgenticState:
    """将用户任务分解为子图执行计划"""
    if state.task_input is None:
        raise ValueError("No task input provided")
    # 初始化子图执行计划
    state.subgraph_results["execution_plan"] = {
        "phases": ["phase_0", "phase_1", "phase_2", "phase_3", "phase_4", "phase_5"],
        "current_phase_idx": 0,
    }
    state.current_phase = "phase_0"
    return state

def agent_dispatch_node(state: AgenticState) -> AgenticState:
    """根据当前阶段调度合适的Agent"""
    phase = state.current_phase
    state.subgraph_results["dispatched_agent"] = _get_agent_for_phase(phase)
    return state

def _get_agent_for_phase(phase: str) -> str:
    phase_agent_map = {
        "phase_0": "analyzer",
        "phase_1": "implementer",
        "phase_2": "implementer",
        "phase_3": "implementer",
        "phase_4": "reviewer",
        "phase_5": "master",
    }
    return phase_agent_map.get(phase, "master")

def _get_next_node(state: AgenticState) -> str:
    """路由函数：返回下一个节点的名称"""
    phase = state.current_phase
    if phase in ["phase_0", "phase_1", "phase_2", "phase_3", "phase_4", "phase_5"]:
        return "operator_gen_subgraph"
    return "completed"

class MasterGraphBuilder:
    def __init__(self):
        self.graph = StateGraph(AgenticState)

    def build(self) -> StateGraph:
        self.graph.add_node("task_decomposition", task_decomposition_node)
        self.graph.add_node("agent_dispatch", agent_dispatch_node)
        self.graph.add_node("operator_gen_subgraph", self._operator_gen_subgraph_node)
        self.graph.add_node("completed", self._completed_node)

        self.graph.set_entry_point("task_decomposition")
        self.graph.add_edge("task_decomposition", "agent_dispatch")
        self.graph.add_edge("agent_dispatch", "operator_gen_subgraph")
        self.graph.add_edge("operator_gen_subgraph", "completed")
        self.graph.add_edge("completed", END)

        return self.graph.compile()

    def _operator_gen_subgraph_node(self, state: AgenticState) -> AgenticState:
        # 子图节点占位：推进到下一阶段
        state.advance_phase()
        return state

    def _completed_node(self, state: AgenticState) -> AgenticState:
        state.current_phase = "completed"
        return state
