from dataclasses import dataclass, field
from typing import Optional, Literal
from enum import Enum

class Phase(Enum):
    INIT = "init"
    PHASE_0 = "phase_0"  # 模型分析与基线建立
    PHASE_1 = "phase_1"  # 并行化改造
    PHASE_2 = "phase_2"  # KVCache + FA改造
    PHASE_3 = "phase_3"  # 融合算子替换
    PHASE_4 = "phase_4"  # 图模式适配
    PHASE_5 = "phase_5"  # 性能优化与总结
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class TaskInput:
    op_type: str
    hardware: str
    optimization_goals: Optional[list[str]] = None
    budget_seconds: int = 300

@dataclass
class ExecutionRecord:
    agent_id: str
    phase: str
    action: str
    result: str
    q_value_used: float

@dataclass
class AgenticState:
    task_input: Optional[TaskInput] = None
    current_phase: str = Phase.INIT.value
    execution_history: list[ExecutionRecord] = field(default_factory=list)
    subgraph_results: dict = field(default_factory=dict)
    memory_context: dict = field(default_factory=dict)
    error: Optional[str] = None

    def assign_task(self, op_type: str, hardware: str) -> "AgenticState":
        self.task_input = TaskInput(op_type=op_type, hardware=hardware)
        self.current_phase = Phase.PHASE_0.value
        return self

    def advance_phase(self) -> "AgenticState":
        phase_order = [p.value for p in Phase]
        if self.current_phase in phase_order:
            idx = phase_order.index(self.current_phase)
            if idx < len(phase_order) - 1:
                self.current_phase = phase_order[idx + 1]
        return self