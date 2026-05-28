# Agentic Operator Framework

自进化算子生成与推理优化系统。融合 LangGraph 多智能体编排、AutoLoop 自主迭代优化、CANNbot 专家工作流、EvoKernel 价值驱动记忆与 llm-wiki 三层持久化存储的自进化 Agent 框架。

**版本**: v0.1.0 | **Python**: 3.10+

---

## 目录

- [特性](#特性)
- [安装](#安装)
- [快速开始](#快速开始)
- [架构](#架构)
- [核心概念](#核心概念)
- [使用示例](#使用示例)
- [API 参考](#api-参考)
- [测试](#测试)

---

## 特性

- **LangGraph 多智能体编排**: 基于状态图的复杂工作流编排
- **CANNbot 6 阶段工作流**: 成熟的算子生成专家流程
- **EvoKernel Q 值矩阵**: Agent×Experience 差异化价值评估
- **llm-wiki 三层记忆**: L1 原始资料 / L2 维基页面 / L3 模式约束
- **AutoLoop 自主优化**: Phase 5 阶段自动迭代调优
- **多门验证系统**: 反作弊 / 编译 / 正确性 / 性能四重验证

---

## 安装

### 依赖

- Python >= 3.10
- langgraph >= 0.0.20

### 安装命令

```bash
pip install -e . --no-deps
pip install langgraph
```

### 外部模块（可选）

本框架采用**解耦设计**，外部模块作为独立项目：

| 模块 | 用途 | 地址 |
|------|------|------|
| CANNbot Skills | 算子开发 Subagent | 昇腾工具链 |
| llm-wiki | Obsidian 知识库 | 个人知识库 |

详细配置见[外部模块配置](#外部模块配置)。

---

## 快速开始

### 1. 基本使用

```python
from agentic_operator_framework.core.master_graph import MasterGraphBuilder
from agentic_operator_framework.core.state import AgenticState

# 1. 创建状态
state = AgenticState()
state.assign_task("matmul", "310P")

# 2. 构建图
builder = MasterGraphBuilder()
graph = builder.build()

# 3. 执行
final_state = graph.invoke(state)

# 4. 检查结果
print(final_state.current_phase)  # "completed"
```

### 2. 使用 Q 值记忆

```python
from agentic_operator_framework.memory.q_value_engine import QValueEngine

# 初始化引擎
q_engine = QValueEngine()

# 记录经验
q_engine.record_experience(
    agent_id="implementer",
    stage="phase_1",
    experience_id="tiling_optimization",
    result={"success": True},
    op_type="matmul",
)

# 检索高价值经验
top = q_engine.retrieve_high_value_experiences(
    agent_id="implementer",
    stage="phase_1",
    k=5,
    op_type="matmul",
)
print(top)
# [{'experience_id': 'tiling_optimization_matmul', 'q_value': 0.1}]
```

### 3. 使用 llm-wiki 记忆

```python
from agentic_operator_framework.memory.llm_wiki import LLMWiki

wiki = LLMWiki()

# 写入记忆
entry_id = wiki.write(
    content="Matmul Tiling 优化经验：分块大小 64x64 效果最佳",
    layer="L2",
    metadata={"op_type": "matmul", "hardware": "310P"},
)

# 搜索记忆
results = wiki.search("Tiling 优化", layer="L2")
print(results[0].content)
```

---

## 外部模块配置

本框架支持连接外部模块，采用解耦设计。

### 方式一：代码初始化

```python
from agentic_operator_framework import init

init(
    cannbot_skills_path="/path/to/cannbot-skills",
    llm_wiki_path="/path/to/llm-wiki-vault",
    work_dir="/path/to/work"
)
```

### 方式二：环境变量

```bash
export AOF_CANNBOT_SKILLS_PATH="/path/to/cannbot-skills"
export AOF_LLM_WIKI_PATH="/path/to/llm-wiki-vault"
export AOF_WORK_DIR="/path/to/work"
```

### 外部适配器使用

```python
from agentic_operator_framework.adapters import CANNbotAdapter, ObsidianWikiAdapter

# CANNbot 适配器
cannbot = CANNbotAdapter()
result = cannbot.invoke(
    subagent_type="ascendc-kernel-developer",
    task="实现 sger 算子",
    context={"op_type": "sger"}
)

# Obsidian Wiki 适配器
wiki = ObsidianWikiAdapter()
results = wiki.query("ascend c tiling 优化")
for r in results:
    print(f"{r.title}: {r.content_preview[:100]}")
```

---

## 架构

### 系统分层

```
┌─────────────────────────────────────────────────────────────┐
│                     用户交互层 (User Input)                   │
└─────────────────────────────┬───────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│              LangGraph 多智能体编排层 (Master Graph)          │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  任务分解 │ 智能体调度 │ 状态管理 │ 条件路由 │ 异常处理   │    │
│  └─────────────────────────────────────────────────────┘    │
└──────┬────────────────────────┬──────────────────┬─────────┘
       │                        │                  │
┌──────▼──────┐   ┌─────────────▼────┐   ┌───────▼───────┐
│  算子生成子图 │   │    推理优化子图    │   │  代码检视子图   │
│ (OperatorGen)│   │   (InferOpt)     │   │(CodeReview)   │
└──────┬──────┘   └─────────────┬────┘   └───────┬───────┘
       └─────────────────────────┼────────────────┘
                                │
┌───────────────────────────────▼───────────────────────────┐
│                      Agent 执行层                           │
│  Master │ Analyzer │ Implementer │ Reviewer               │
└───────────────────────────────┬───────────────────────────┘
                                │
┌───────────────────────────────▼───────────────────────────┐
│                        记忆子系统                          │
│         llm-wiki 三层存储 + EvoKernel Q 值矩阵            │
└───────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼───────────────────────────┐
│                      适配器层 (Adapters)                    │
│  ┌─────────────────┐  ┌─────────────────────────────┐     │
│  │ CANNbotAdapter  │  │ ObsidianWikiAdapter        │     │
│  └────────┬────────┘  └─────────────┬───────────────┘     │
└───────────┼─────────────────────────┼─────────────────────┘
            │                         │
    ┌───────▼────────┐       ┌────────▼────────┐
    │  CANNbot      │       │   llm-wiki     │
    │  Skills (外置)│       │   Vault (外置) │
    └───────────────┘       └────────────────┘
```

### 解耦设计

外部模块作为独立项目，框架通过适配器连接：

| 适配器 | 外部模块 | 协议 |
|--------|----------|------|
| `CANNbotAdapter` | CANNbot Skills | Claude Code CLI |
| `ObsidianWikiAdapter` | llm-wiki Vault | 文件系统 |

### 目录结构

```
agentic_operator_framework/
├── __init__.py
├── config.py                     # 配置管理（外部模块路径）
├── core/                         # 核心组件
│   ├── state.py                  # AgenticState, Phase, TaskInput
│   └── master_graph.py           # LangGraph Master Graph
├── agents/                       # Agent 角色
│   ├── roles.py                 # AgentRole, AgentConfig
│   ├── scheduler.py             # AgentScheduler (phase 路由)
│   ├── master_agent.py          # MasterAgentImpl
│   ├── analyzer_agent.py         # AnalyzerAgentImpl
│   ├── implementer_agent.py      # ImplementerAgentImpl
│   └── reviewer_agent.py        # ReviewerAgentImpl
├── adapters/                     # 外部模块适配器
│   ├── __init__.py
│   ├── cannbot_adapter.py       # CANNbot Subagent 适配器
│   └── obsidian_wiki_adapter.py # Obsidian Wiki 适配器
├── memory/                       # 记忆子系统（内存实现）
│   ├── llm_wiki.py              # LLMWiki, MemoryEntry
│   ├── layers/                  # 三层存储
│   │   ├── raw_layer.py         # L1: 原始资料层
│   │   ├── wiki_layer.py        # L2: 维基页面层
│   │   └── schema_layer.py      # L3: 模式约束层
│   ├── q_matrix.py              # QMatrix, QMatrixConfig
│   └── q_value_engine.py        # QValueEngine (Monte Carlo 更新)
├── workflows/                    # 工作流
│   ├── subgraphs.py             # CANNbotPhaseRunner, PhaseConfig
│   ├── operator_gen_graph.py     # 算子生成子图 (6阶段)
│   ├── infer_opt_graph.py       # 推理优化子图
│   ├── code_review_graph.py      # 代码检视子图
│   ├── autoloop_integration.py   # AutoLoop 集成
│   └── verification_gates.py    # 多门验证系统
├── scripts/                     # 脚本
├── tests/                       # 测试
└── README.md
```

---

## 核心概念

### Phase (阶段)

系统定义了 6 个执行阶段：

| Phase | Agent | 描述 |
|-------|-------|------|
| `phase_0` | Analyzer | 模型分析与基线建立 |
| `phase_1` | Implementer | 并行化改造 (多卡场景) |
| `phase_2` | Implementer | KVCache + Flash Attention 改造 |
| `phase_3` | Implementer | 融合算子替换 |
| `phase_4` | Reviewer | 图模式适配 (CANN GE) |
| `phase_5` | Master | 性能优化与总结 (AutoLoop) |

### Agent 角色

| Agent | 职责 | Q 值维度 |
|-------|------|----------|
| Master | 任务拆解、智能体调度、阶段验收、最终报告生成 | decision_value |
| Analyzer | 模型/算子分析、基线建立、优化方案设计 | analysis_accuracy |
| Implementer | 代码生成、编译调试、自验证检查 | implementation_efficiency |
| Reviewer | 独立精度/性能审查、质量门禁 | review_value |

### Q 值矩阵

核心创新：**每条经验对不同 Agent 在不同阶段具有差异化价值评分**。

```
Q[agent_id][stage][experience_id] = 经验 e 对 Agent a 在阶段 s 下的预期价值
```

更新公式 (蒙特卡洛):
```
Q_new(a, s, e) = Q_old(a, s, e) + α × (r - Q_old(a, s, e))
```

### llm-wiki 三层架构

| 层级 | 内容 | 更新频率 |
|------|------|----------|
| L1 Raw | CANN 官方手册、API 文档、论文、用户笔记 | 手动 |
| L2 Wiki | LLM 生成的 Markdown 知识条目、经验总结 | 每次任务后 |
| L3 Schema | 知识格式规范、质量约束、Q 值阈值 | 定期 |

---

## 使用示例

### 示例 1: 端到端算子生成

```python
import pytest
from agentic_operator_framework.core.master_graph import MasterGraphBuilder
from agentic_operator_framework.core.state import AgenticState
from agentic_operator_framework.memory.llm_wiki import LLMWiki
from agentic_operator_framework.memory.q_value_engine import QValueEngine

def test_full_pipeline_matmul():
    # 1. 初始化
    state = AgenticState()
    state.assign_task("matmul", "310P")
    wiki = LLMWiki()
    q_engine = QValueEngine()

    # 2. 构建并执行
    builder = MasterGraphBuilder()
    graph = builder.build()
    final_state = graph.invoke(state)

    # 3. 验证
    assert final_state.current_phase == "completed"
```

### 示例 2: Q 值驱动的经验检索

```python
from agentic_operator_framework.memory.q_value_engine import QValueEngine

q_engine = QValueEngine()

# 记录多个经验
experiences = [
    ("implementer", "phase_1", "tiling_64x64", {"success": True}),
    ("implementer", "phase_1", "tiling_32x32", {"success": True}),
    ("implementer", "phase_1", "tiling_128x128", {"failed": True}),
]

for agent_id, stage, exp_id, result in experiences:
    q_engine.record_experience(agent_id, stage, exp_id, result, op_type="matmul")

# 检索最佳经验
best = q_engine.retrieve_high_value_experiences(
    agent_id="implementer",
    stage="phase_1",
    k=3,
    op_type="matmul",
)
# 返回按 Q 值排序的经验列表
```

### 示例 3: 多门验证

```python
from agentic_operator_framework.workflows.verification_gates import (
    VerificationGate,
    GateResult,
    MultiGateVerifier,
)

verifier = MultiGateVerifier()

# 添加验证门
verifier.add_gate(VerificationGate("compile", lambda: GateResult("compile", True, "")))
verifier.add_gate(VerificationGate("correctness", lambda: GateResult("correctness", True, "")))
verifier.add_gate(VerificationGate("performance", lambda: GateResult("performance", True, "")))

# 运行所有验证
results = verifier.run_all()

# 检查是否全部通过
if verifier.all_passed(results):
    print("所有验证门通过！")
else:
    failed = [r.gate for r in results if not r.passed]
    print(f"验证失败: {failed}")
```

### 示例 4: 自定义 Phase 配置

```python
from agentic_operator_framework.workflows.subgraphs import PhaseConfig, CANNbotPhaseRunner
from agentic_operator_framework.core.state import AgenticState

config = PhaseConfig(
    phase_id="phase_custom",
    agent_role="implementer",
    required_verification=["custom_check"],
    auto_loop_enabled=True,
)

runner = CANNbotPhaseRunner(config)
state = AgenticState()
state.current_phase = "phase_custom"

result = runner.execute(state)
print(result.subgraph_results)
```

---

## API 参考

### Config

#### `init()`

初始化框架配置。

```python
from agentic_operator_framework import init

init(
    cannbot_skills_path="/path/to/cannbot-skills",
    llm_wiki_path="/path/to/llm-wiki",
    work_dir="/path/to/work"
)
```

#### `get_config()`

获取当前配置。

```python
from agentic_operator_framework import get_config

config = get_config()
print(config.cannbot_skills_path)
```

### Adapters

#### `CANNbotAdapter`

调用 CANNbot Subagent。

```python
from agentic_operator_framework.adapters import CANNbotAdapter, SubagentType

adapter = CANNbotAdapter()
result = adapter.invoke(
    subagent_type=SubagentType.DEVELOPER,
    task="实现 sger 算子",
    context={"op_type": "sger", "soc": "ascend910_93"}
)
print(result.output)
```

#### `ObsidianWikiAdapter`

查询 Obsidian Wiki 知识库。

```python
from agentic_operator_framework.adapters import ObsidianWikiAdapter

wiki = ObsidianWikiAdapter()
results = wiki.query("ascend c tiling 优化")
for r in results:
    print(f"{r.title}: {r.content_preview}")
```

### Core

#### `AgenticState`

主状态类，包含任务输入、执行历史、子图结果和记忆上下文。

```python
@dataclass
class AgenticState:
    task_input: Optional[TaskInput] = None
    current_phase: str = Phase.INIT.value
    execution_history: list[ExecutionRecord] = field(default_factory=list)
    subgraph_results: dict = field(default_factory=dict)
    memory_context: dict = field(default_factory=dict)
    error: Optional[str] = None
```

**方法**:
- `assign_task(op_type, hardware)` - 分配任务并进入 phase_0
- `advance_phase()` - 推进到下一阶段

#### `MasterGraphBuilder`

构建 LangGraph 主图。

```python
builder = MasterGraphBuilder()
graph = builder.build()
final_state = graph.invoke(initial_state)
```

---

### Memory

#### `LLMWiki`

三层持久化存储接口。

```python
wiki = LLMWiki()
entry_id = wiki.write(content, layer, metadata)
entry = wiki.read(entry_id)
results = wiki.search(query, layer=None, limit=10)
wiki.update_q_value(entry_id, agent_stage, q_value)
```

#### `QValueEngine`

Q 值计算引擎，支持与 Obsidian Wiki 联动持久化。

```python
from agentic_operator_framework.adapters import ObsidianWikiAdapter
from agentic_operator_framework.memory.q_value_engine import QValueEngine

# 创建 Wiki 适配器
wiki = ObsidianWikiAdapter()

# 创建 Q 值引擎（关联 Wiki）
engine = QValueEngine(wiki_adapter=wiki, sync_to_wiki=True)

# 记录经验（自动持久化到 Wiki）
engine.record_experience(
    agent_id="implementer",
    stage="phase_1",
    experience_id="tiling_optimization",
    result={"success": True},
    op_type="sger"
)

# 检索高价值经验
top = engine.retrieve_high_value_experiences("implementer", "phase_1", k=5, op_type="sger")
```

**Wiki 持久化**：`record_experience` 会自动将经验写入 vault 的 `raw/09-archive/`，后续由知识库的 `/ingest` skill 整理到 wiki/ 结构中。

---

### Workflows

#### `CANNbotPhaseRunner`

执行单个 CANNbot 阶段。

```python
config = PhaseConfig(phase_id, agent_role, required_verification, auto_loop_enabled)
runner = CANNbotPhaseRunner(config)
result_state = runner.execute(state)
```

#### `MultiGateVerifier`

多门验证系统。

```python
verifier = MultiGateVerifier()
verifier.add_gate(VerificationGate(name, check_fn))
results = verifier.run_all()
verifier.all_passed(results)
```

#### `AutoLoopIntegrator`

AutoLoop 集成器。

```python
integrator = AutoLoopIntegrator()
integrator.should_enable("phase_5")  # True
integrator.should_enable("phase_0")  # False
```

---

## 测试

### 运行所有测试

```bash
cd agentic_operator_framework
pytest tests/ -v
```

### 运行特定模块测试

```bash
# Core tests
pytest tests/core/ -v

# Memory tests
pytest tests/memory/ -v

# Workflows tests
pytest tests/workflows/ -v

# E2E tests
pytest tests/e2e/ -v
```

### 验证安装

```bash
./scripts/verify.sh
```

### 测试覆盖

```
tests/
├── agents/test_roles.py           # Agent 角色测试
├── core/
│   ├── test_state.py              # 状态模型测试
│   └── test_master_graph.py       # 主图测试
├── memory/
│   ├── test_llm_wiki.py          # 记忆存储测试
│   └── test_q_matrix.py          # Q 值矩阵测试
├── workflows/
│   ├── test_subgraphs.py          # 子图测试
│   ├── test_autoloop.py           # AutoLoop 测试
│   └── test_verification_gates.py # 验证门测试
└── e2e/
    └── test_full_pipeline.py      # 端到端测试
```

---

## 开发

### 添加新的 Agent 角色

1. 在 `agents/` 目录创建新的 agent 文件:

```python
# agents/new_agent.py
from agentic_operator_framework.agents.roles import Agent

class NewAgentImpl(Agent):
    def execute(self, task: str, context: dict) -> dict:
        return {"action": "new_action", "result": True}
```

2. 在 `scheduler.py` 的 `get_agent()` 方法中注册:

```python
from agentic_operator_framework.agents.new_agent import NewAgentImpl
agents["new"] = NewAgentImpl()
```

3. 在 `MasterGraphBuilder._get_agent_for_phase()` 中添加路由:

```python
phase_agent_map = {
    # ... existing mappings
    "phase_new": "new",
}
```

### 添加新的验证门

```python
from agentic_operator_framework.workflows.verification_gates import VerificationGate, GateResult

verifier.add_gate(VerificationGate(
    name="custom_gate",
    check_fn=lambda: GateResult("custom_gate", True, "OK")
))
```

---

## 许可证

本项目仅供研究和学习使用。
