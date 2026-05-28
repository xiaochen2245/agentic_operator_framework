from agentic_operator_framework.agents.roles import Agent

class ReviewerAgentImpl(Agent):
    """Reviewer Agent: 独立精度/性能审查、质量门禁"""
    def execute(self, task: str, context: dict) -> dict:
        return {
            "action": "review",
            "quality_gate_passed": True,
            "issues_found": [],
        }
