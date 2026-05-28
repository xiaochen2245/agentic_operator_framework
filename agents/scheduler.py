from agentic_operator_framework.agents.roles import AgentRole, Agent

class AgentScheduler:
    """根据阶段路由Agent"""
    PHASE_TO_ROLE = {
        "phase_0": "analyzer",
        "phase_1": "implementer",
        "phase_2": "implementer",
        "phase_3": "implementer",
        "phase_4": "reviewer",
        "phase_5": "master",
    }

    def route(self, phase: str) -> str:
        return self.PHASE_TO_ROLE.get(phase, "master")

    def get_agent(self, agent_id: str) -> Agent:
        from agentic_operator_framework.agents.master_agent import MasterAgentImpl
        from agentic_operator_framework.agents.analyzer_agent import AnalyzerAgentImpl
        from agentic_operator_framework.agents.implementer_agent import ImplementerAgentImpl
        from agentic_operator_framework.agents.reviewer_agent import ReviewerAgentImpl

        agents = {
            "master": MasterAgentImpl(),
            "analyzer": AnalyzerAgentImpl(),
            "implementer": ImplementerAgentImpl(),
            "reviewer": ReviewerAgentImpl(),
        }
        return agents.get(agent_id)
