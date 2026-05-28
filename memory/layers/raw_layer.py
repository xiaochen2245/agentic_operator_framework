# agentic_operator_framework/memory/layers/raw_layer.py
"""L1: 原始资料层 - 用户文档/API手册"""
from agentic_operator_framework.memory.llm_wiki import MemoryEntry

class RawLayer:
    """原始资料层：存储CANN官方手册、API文档、论文、用户笔记"""

    def add_raw_document(self, content: str, source: str, metadata: dict) -> str:
        entry = MemoryEntry(
            content=content,
            layer="L1",
            metadata={**metadata, "source": source},
        )
        return entry.entry_id

    def get_documents_by_source(self, source: str) -> list[MemoryEntry]:
        return []