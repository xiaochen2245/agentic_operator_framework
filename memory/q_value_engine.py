"""EvoKernel Q值计算引擎 - 蒙特卡洛Q值更新"""
from agentic_operator_framework.memory.q_matrix import QMatrix, QMatrixConfig
from typing import Optional

class QValueEngine:
    """Q值计算引擎：Agent×Experience矩阵 + 蒙特卡洛更新"""

    def __init__(self, learning_rate: float = 0.1, discount_factor: float = 0.9):
        self.matrix = QMatrix(QMatrixConfig(learning_rate=learning_rate, discount_factor=discount_factor))

    def monte_carlo_update(self, current_q: float, reward: float) -> float:
        alpha = self.matrix.config.learning_rate
        return current_q + alpha * (reward - current_q)

    def calculate_reward(self, stage: str, execution_result: dict) -> float:
        if stage in ["phase_0", "phase_1", "phase_2", "phase_3", "phase_4"]:
            if execution_result.get("success"):
                return 1.0
            elif execution_result.get("failed"):
                return -1.0
            return 0.0
        elif stage == "phase_5":
            old_perf = execution_result.get("old_perf", 1.0)
            new_perf = execution_result.get("new_perf", old_perf)
            return (new_perf - old_perf) / old_perf
        return 0.0

    def record_experience(self, agent_id: str, stage: str, experience_id: str, result: dict, op_type: Optional[str] = None):
        reward = self.calculate_reward(stage, result)
        self.matrix.update(agent_id, stage, experience_id, reward, op_type)

    def retrieve_high_value_experiences(self, agent_id: str, stage: str, k: int = 5, op_type: Optional[str] = None) -> list[dict]:
        top_experiences = self.matrix.get_top_k(agent_id, stage, k, op_type)
        return [{"experience_id": exp_id, "q_value": q} for exp_id, q in top_experiences]
