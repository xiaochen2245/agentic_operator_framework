# agentic_operator_framework/memory/llm_wiki.py
from dataclasses import dataclass, field
from typing import Optional
import uuid

@dataclass
class MemoryEntry:
    entry_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    content: str = ""
    layer: str = "L2"  # L1, L2, L3
    metadata: dict = field(default_factory=dict)
    q_values: dict = field(default_factory=dict)  # {agent_stage: q_value}
    created_at: float = 0
    updated_at: float = 0

class LLMWiki:
    """llm-wiki 三层持久化存储接口"""

    def __init__(self):
        self._storage: dict[str, MemoryEntry] = {}

    def write(self, content: str, layer: str, metadata: dict) -> str:
        entry = MemoryEntry(content=content, layer=layer, metadata=metadata)
        self._storage[entry.entry_id] = entry
        return entry.entry_id

    def read(self, entry_id: str) -> Optional[MemoryEntry]:
        return self._storage.get(entry_id)

    def search(self, query: str, layer: Optional[str] = None, limit: int = 10) -> list[MemoryEntry]:
        results = []
        for entry in self._storage.values():
            if layer and entry.layer != layer:
                continue
            if query.lower() in entry.content.lower():
                results.append(entry)
        return results[:limit]

    def update_q_value(self, entry_id: str, agent_stage: str, q_value: float):
        if entry_id in self._storage:
            self._storage[entry_id].q_values[agent_stage] = q_value

    def get_q_value(self, entry_id: str, agent_stage: str) -> float:
        entry = self._storage.get(entry_id)
        return entry.q_values.get(agent_stage, 0.0) if entry else 0.0