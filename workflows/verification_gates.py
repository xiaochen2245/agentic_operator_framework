from dataclasses import dataclass
from typing import Callable

@dataclass
class GateResult:
    gate: str
    passed: bool
    message: str

class VerificationGate:
    def __init__(self, name: str, check_fn: Callable[[], GateResult]):
        self.name = name
        self.check_fn = check_fn

    def run(self) -> GateResult:
        return self.check_fn()

class MultiGateVerifier:
    """
    多门验证系统:
    - 反作弊验证: 规则审计 + LLM抽查
    - 编译验证: CANN编译器
    - 正确性验证: 输出vs标准实现
    - 性能验证: Profiling工具
    """

    def __init__(self):
        self._gates: list[VerificationGate] = []

    def add_gate(self, gate: VerificationGate):
        self._gates.append(gate)

    def run_all(self) -> list[GateResult]:
        return [gate.run() for gate in self._gates]

    def all_passed(self, results: list[GateResult]) -> bool:
        return all(r.passed for r in results)
