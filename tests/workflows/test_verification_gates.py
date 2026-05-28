import pytest
from agentic_operator_framework.workflows.verification_gates import (
    VerificationGate,
    GateResult,
    MultiGateVerifier,
)

def test_gate_result_creation():
    result = GateResult(gate="compile", passed=True, message="OK")
    assert result.passed == True

def test_multi_gate_verifier_all_pass():
    verifier = MultiGateVerifier()
    verifier.add_gate(VerificationGate("compile", lambda: GateResult("compile", True, "")))
    verifier.add_gate(VerificationGate("correctness", lambda: GateResult("correctness", True, "")))

    results = verifier.run_all()
    assert verifier.all_passed(results) == True

def test_multi_gate_verifier_one_fails():
    verifier = MultiGateVerifier()
    verifier.add_gate(VerificationGate("compile", lambda: GateResult("compile", True, "")))
    verifier.add_gate(VerificationGate("correctness", lambda: GateResult("correctness", False, "Mismatch")))

    results = verifier.run_all()
    assert verifier.all_passed(results) == False