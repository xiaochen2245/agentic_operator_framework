from dataclasses import dataclass
from typing import Optional

@dataclass
class AutoLoopConfig:
    target_file: str
    metric_fn: str
    directives: list[str]
    budget_seconds: int = 300
    correctness_guard: Optional[str] = None

class AutoLoopIntegrator:
    """
    AutoLoop在子图中的定位:
    - 阶段0-4: 使用CANNbot确定性工作流，确保正确性
    - 阶段5: 切换到AutoLoop自由探索
    """

    AUTOLOOP_ENABLED_PHASES = {"phase_5"}

    def __init__(self):
        self.configs: dict[str, AutoLoopConfig] = {}

    def should_enable(self, phase: str) -> bool:
        return phase in self.AUTOLOOP_ENABLED_PHASES

    def configure_for_phase(self, phase: str, config: AutoLoopConfig):
        if self.should_enable(phase):
            self.configs[phase] = config

    def get_config(self, phase: str) -> Optional[AutoLoopConfig]:
        return self.configs.get(phase)