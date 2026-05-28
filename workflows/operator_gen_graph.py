from langgraph.graph import StateGraph
from agentic_operator_framework.core.state import AgenticState
from agentic_operator_framework.workflows.subgraphs import CANNbotPhaseRunner, PhaseConfig

def build_operator_gen_graph() -> StateGraph:
    """构建算子生成子图 - 实现CANNbot 6阶段工作流"""
    graph = StateGraph(AgenticState)

    phase_configs = {
        "phase_0": PhaseConfig("phase_0", "analyzer", ["baseline_established"]),
        "phase_1": PhaseConfig("phase_1", "implementer", ["correctness_check"]),
        "phase_2": PhaseConfig("phase_2", "implementer", ["fa_verified"]),
        "phase_3": PhaseConfig("phase_3", "implementer", ["fusion_verified"]),
        "phase_4": PhaseConfig("phase_4", "reviewer", ["ge_verified"]),
        "phase_5": PhaseConfig("phase_5", "master", ["performance_verified"], auto_loop_enabled=True),
    }

    for phase_id, config in phase_configs.items():
        runner = CANNbotPhaseRunner(config)
        graph.add_node(phase_id, runner.execute)

    graph.set_entry_point("phase_0")
    for i, phase_id in enumerate(list(phase_configs.keys())[:-1]):
        next_phase = list(phase_configs.keys())[i + 1]
        graph.add_edge(phase_id, next_phase)
    graph.add_edge("phase_5", "completed")

    return graph.compile()
