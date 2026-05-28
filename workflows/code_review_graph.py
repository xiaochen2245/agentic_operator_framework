from langgraph.graph import StateGraph
from agentic_operator_framework.core.state import AgenticState

def build_code_review_graph() -> StateGraph:
    """构建代码检视子图"""
    graph = StateGraph(AgenticState)

    def review_node(state: AgenticState) -> AgenticState:
        state.subgraph_results["code_reviewed"] = True
        state.subgraph_results["review_passes"] = True
        return state

    graph.add_node("review", review_node)
    graph.set_entry_point("review")
    graph.add_edge("review", "completed")

    return graph.compile()
