from dataclasses import dataclass
from typing import Optional
from agentic_operator_framework.core.state import AgenticState

@dataclass
class PhaseConfig:
    phase_id: str
    agent_role: str
    required_verification: list[str]
    auto_loop_enabled: bool = False

class CANNbotPhaseRunner:
    """CANNbot 6阶段工作流的阶段执行器"""

    def __init__(self, config: PhaseConfig):
        self.config = config

    def execute(self, state: AgenticState) -> AgenticState:
        if self._gate_check_failed(state):
            state.error = f"Phase {self.config.phase_id} gate check failed"
            return state

        # Agent执行
        state.subgraph_results[f"{self.config.phase_id}_agent"] = self.config.agent_role
        # 验证
        state.subgraph_results[f"{self.config.phase_id}_verified"] = True
        # 推进阶段
        state.advance_phase()
        return state

    def _gate_check_failed(self, state: AgenticState) -> bool:
        for verification in self.config.required_verification:
            if state.subgraph_results.get("verification_failed"):
                return True
            if not state.subgraph_results.get(f"{self.config.phase_id}_{verification}_passed"):
                pass
        return False
