import pytest
from agentic_operator_framework.agents.roles import AgentRole, AgentConfig
from agentic_operator_framework.agents.scheduler import AgentScheduler

def test_agent_config_creation():
    config = AgentConfig(
        role=AgentRole.MASTER,
        name="MasterAgent",
        q_value_dimension="decision_value",
    )
    assert config.role == AgentRole.MASTER
    assert config.name == "MasterAgent"

def test_agent_scheduler_routes_correctly():
    scheduler = AgentScheduler()
    agent_id = scheduler.route("phase_0")
    assert agent_id == "analyzer"

    agent_id = scheduler.route("phase_1")
    assert agent_id == "implementer"

    agent_id = scheduler.route("phase_5")
    assert agent_id == "master"