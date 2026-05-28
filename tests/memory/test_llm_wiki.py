# agentic_operator_framework/tests/memory/test_llm_wiki.py
import pytest
from agentic_operator_framework.memory.llm_wiki import LLMWiki, MemoryEntry

def test_memory_entry_creation():
    entry = MemoryEntry(
        content="Matmul optimization with Tiling",
        layer="L2",
        metadata={"op_type": "matmul", "hardware": "310P"},
    )
    assert entry.content == "Matmul optimization with Tiling"
    assert entry.layer == "L2"

def test_llm_wiki_write_and_read():
    wiki = LLMWiki()
    entry_id = wiki.write(
        content="RMSNorm kernel implementation",
        layer="L2",
        metadata={"op_type": "rmsnorm"},
    )
    entry = wiki.read(entry_id)
    assert entry.content == "RMSNorm kernel implementation"

def test_llm_wiki_search():
    wiki = LLMWiki()
    wiki.write("Flash Attention for transformer", layer="L2", metadata={"op_type": "attention"})
    results = wiki.search("Flash Attention", layer="L2")
    assert len(results) >= 1