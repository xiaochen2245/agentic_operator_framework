import pytest
from agentic_operator_framework.workflows.autoloop_integration import AutoLoopConfig, AutoLoopIntegrator

def test_autoloop_config_creation():
    config = AutoLoopConfig(
        target_file="operator.py",
        metric_fn="performance_metric",
        directives=["reduce_latency"],
        budget_seconds=300,
    )
    assert config.target_file == "operator.py"
    assert config.budget_seconds == 300

def test_autoloop_integrator_phase5_only():
    integrator = AutoLoopIntegrator()
    assert integrator.should_enable("phase_5") == True
    assert integrator.should_enable("phase_0") == False