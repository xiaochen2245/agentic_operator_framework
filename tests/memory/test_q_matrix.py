import pytest
from agentic_operator_framework.memory.q_matrix import QMatrix, QMatrixConfig

def test_q_matrix_initialization():
    config = QMatrixConfig(learning_rate=0.1)
    matrix = QMatrix(config)
    assert matrix.config.learning_rate == 0.1

def test_q_matrix_update():
    matrix = QMatrix(QMatrixConfig())
    matrix.update("implementer", "phase_1", "exp_001", reward=1.0)
    q = matrix.get("implementer", "phase_1", "exp_001")
    assert q > 0.0

def test_q_matrix_generalization():
    """Q值应按op_type共享"""
    matrix = QMatrix(QMatrixConfig())
    matrix.update("implementer", "phase_1", "exp_001", reward=1.0, op_type="matmul")
    q = matrix.get("implementer", "phase_1", "exp_001", op_type="matmul")
    assert q > 0.0

def test_q_value_engine_monte_carlo_update():
    from agentic_operator_framework.memory.q_value_engine import QValueEngine
    engine = QValueEngine(learning_rate=0.1)
    new_q = engine.monte_carlo_update(
        current_q=0.5, reward=0.2
    )
    assert abs(new_q - (0.5 + 0.1 * (0.2 - 0.5))) < 0.001