from dataclasses import dataclass
from typing import Optional

@dataclass
class QMatrixConfig:
    learning_rate: float = 0.1
    discount_factor: float = 0.9
    exploration_rate: float = 0.1

class QMatrix:
    """
    Agent×Experience Q值矩阵

    Q[agent_id][stage][experience_id] = 经验e对Agent a在阶段s下的预期价值
    """

    def __init__(self, config: QMatrixConfig):
        self.config = config
        self._matrix: dict[str, dict[str, dict[str, float]]] = {}

    def get(self, agent_id: str, stage: str, experience_id: str, op_type: Optional[str] = None) -> float:
        if agent_id not in self._matrix:
            return 0.0
        if stage not in self._matrix[agent_id]:
            return 0.0
        if experience_id in self._matrix[agent_id][stage]:
            return self._matrix[agent_id][stage][experience_id]
        if op_type:
            generalized_key = f"{experience_id}_{op_type}"
            if generalized_key in self._matrix[agent_id][stage]:
                return self._matrix[agent_id][stage][generalized_key]
        return 0.0

    def update(self, agent_id: str, stage: str, experience_id: str, reward: float, op_type: Optional[str] = None) -> float:
        if agent_id not in self._matrix:
            self._matrix[agent_id] = {}
        if stage not in self._matrix[agent_id]:
            self._matrix[agent_id][stage] = {}

        current_q = self.get(agent_id, stage, experience_id, op_type)
        new_q = current_q + self.config.learning_rate * (reward - current_q)

        storage_key = f"{experience_id}_{op_type}" if op_type else experience_id
        self._matrix[agent_id][stage][storage_key] = new_q
        return new_q

    def get_top_k(self, agent_id: str, stage: str, k: int = 5, op_type: Optional[str] = None) -> list[tuple[str, float]]:
        if agent_id not in self._matrix or stage not in self._matrix[agent_id]:
            return []
        entries = self._matrix[agent_id][stage].items()
        if op_type:
            entries = [(k, v) for k, v in entries if op_type in k]
        sorted_entries = sorted(entries, key=lambda x: x[1], reverse=True)
        return sorted_entries[:k]
