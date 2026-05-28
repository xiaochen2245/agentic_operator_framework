"""EvoKernel Q值计算引擎 - 蒙特卡洛Q值更新"""
from agentic_operator_framework.memory.q_matrix import QMatrix, QMatrixConfig
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from agentic_operator_framework.adapters.obsidian_wiki_adapter import ObsidianWikiAdapter


class QValueEngine:
    """Q值计算引擎：Agent×Experience矩阵 + 蒙特卡洛更新"""

    def __init__(
        self,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9,
        wiki_adapter: Optional["ObsidianWikiAdapter"] = None,
        sync_to_wiki: bool = True,
    ):
        """
        初始化 Q 值引擎

        Args:
            learning_rate: 学习率
            discount_factor: 折扣因子
            wiki_adapter: Wiki 适配器实例，用于持久化
            sync_to_wiki: 是否同步到 Wiki
        """
        self.matrix = QMatrix(QMatrixConfig(learning_rate=learning_rate, discount_factor=discount_factor))
        self.wiki_adapter = wiki_adapter
        self.sync_to_wiki = sync_to_wiki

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

    def record_experience(
        self,
        agent_id: str,
        stage: str,
        experience_id: str,
        result: dict,
        op_type: Optional[str] = None,
    ):
        """
        记录经验并更新 Q 值

        Args:
            agent_id: Agent ID
            stage: 阶段
            experience_id: 经验 ID
            result: 执行结果
            op_type: 算子类型
        """
        reward = self.calculate_reward(stage, result)
        new_q = self.matrix.update(agent_id, stage, experience_id, reward, op_type)

        # 同步到 Wiki
        if self.sync_to_wiki and self.wiki_adapter:
            try:
                self.wiki_adapter.write_q_value_entry(
                    agent_id=agent_id,
                    stage=stage,
                    experience_id=experience_id,
                    q_value=new_q,
                    op_type=op_type,
                )
                self.wiki_adapter.append_to_log(
                    f"q_value | {agent_id}/{stage}/{experience_id} = {new_q:.4f} (op_type={op_type})"
                )
            except Exception as e:
                # Wiki 写入失败不影响主流程
                print(f"Warning: Failed to sync Q-value to Wiki: {e}")

    def retrieve_high_value_experiences(
        self,
        agent_id: str,
        stage: str,
        k: int = 5,
        op_type: Optional[str] = None,
    ) -> list[dict]:
        top_experiences = self.matrix.get_top_k(agent_id, stage, k, op_type)
        return [{"experience_id": exp_id, "q_value": q} for exp_id, q in top_experiences]

    def set_wiki_adapter(self, wiki_adapter: "ObsidianWikiAdapter"):
        """设置 Wiki 适配器"""
        self.wiki_adapter = wiki_adapter
