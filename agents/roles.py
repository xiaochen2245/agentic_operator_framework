from enum import Enum
from dataclasses import dataclass
from typing import Optional

class AgentRole(Enum):
    MASTER = "master"
    ANALYZER = "analyzer"
    IMPLEMENTER = "implementer"
    REVIEWER = "reviewer"

@dataclass
class AgentConfig:
    role: AgentRole
    name: str
    q_value_dimension: str
    capabilities: list[str] = None
    llm_backend: Optional[str] = "claude"

    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []

@dataclass
class Agent:
    config: AgentConfig
    current_task: Optional[str] = None

    def execute(self, task: str, context: dict) -> dict:
        raise NotImplementedError("Subclasses must implement execute()")
