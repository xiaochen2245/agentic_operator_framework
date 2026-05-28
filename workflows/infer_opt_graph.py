from langgraph.graph import StateGraph
from agentic_operator_framework.core.state import AgenticState

def build_infer_opt_graph() -> StateGraph:
    """构建推理优化子图"""
    graph = StateGraph(AgenticState)

    def analyze_node(state: AgenticState) -> AgenticState:
        state.subgraph_results["infer_opt_analyzed"] = True
        return state

    def optimize_node(state: AgenticState) -> AgenticState:
        state.subgraph_results["infer_opt_optimized"] = True
        return state

    def verify_node(state: AgenticState) -> AgenticState:
        state.subgraph_results["infer_opt_verified"] = True
        return state

    graph.add_node("analyze", analyze_node)
    graph.add_node("optimize", optimize_node)
    graph.add_node("verify", verify_node)

    graph.set_entry_point("analyze")
    graph.add_edge("analyze", "optimize")
    graph.add_edge("optimize", "verify")
    graph.add_edge("verify", "completed")

    return graph.compile()
