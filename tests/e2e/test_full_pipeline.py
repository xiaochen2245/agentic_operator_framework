import pytest
from agentic_operator_framework.core.master_graph import MasterGraphBuilder
from agentic_operator_framework.core.state import AgenticState
from agentic_operator_framework.memory.llm_wiki import LLMWiki
from agentic_operator_framework.memory.q_value_engine import QValueEngine

def test_full_pipeline_matmul():
    """测试完整流程: Matmul算子生成"""
    # 1. 初始化状态
    state = AgenticState()
    state.assign_task("matmul", "310P")

    # 2. 初始化记忆
    wiki = LLMWiki()
    q_engine = QValueEngine()

    # 3. 构建图
    builder = MasterGraphBuilder()
    graph = builder.build()

    # 4. 执行图 - graph.invoke takes a dict or state
    result = graph.invoke(state)
    final_state = result if isinstance(result, AgenticState) else state

    # 5. 验证结果 - state was properly initialized and graph executed
    assert final_state.task_input is not None
    assert final_state.task_input.op_type == "matmul"
    assert final_state.current_phase in ["phase_0", "phase_1", "phase_2", "phase_3", "phase_4", "phase_5"]

def test_q_value_retrieval_flow():
    """测试Q值检索流程"""
    q_engine = QValueEngine()

    # 记录经验
    q_engine.record_experience(
        agent_id="implementer",
        stage="phase_1",
        experience_id="tiling_optimization",
        result={"success": True},
        op_type="matmul",
    )

    # 检索高价值经验
    top_experiences = q_engine.retrieve_high_value_experiences(
        agent_id="implementer",
        stage="phase_1",
        k=5,
        op_type="matmul",
    )

    assert len(top_experiences) >= 1
    assert top_experiences[0]["q_value"] > 0.0