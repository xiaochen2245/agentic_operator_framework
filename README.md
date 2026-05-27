# Agentic Operator Framework

自进化算子生成与推理优化系统。融合 LangGraph 多智能体编排、AutoLoop 自主迭代优化、CANNbot 专家工作流、EvoKernel 价值驱动记忆与 llm-wiki 三层持久化存储的自进化 Agent 框架。

**版本**: v0.1.0 | **Python**: 3.10+

---

## 目录

- [特性](#特性)
- [快速开始](#快速开始)
- [项目结构](#项目结构)
- [文档](#文档)
- [测试](#测试)
- [许可证](#许可证)

---

## 特性

- **LangGraph 多智能体编排**: 基于状态图的复杂工作流编排
- **CANNbot 6 阶段工作流**: 成熟的算子生成专家流程
- **EvoKernel Q 值矩阵**: Agent×Experience 差异化价值评估
- **llm-wiki 三层记忆**: L1 原始资料 / L2 维基页面 / L3 模式约束
- **AutoLoop 自主优化**: Phase 5 阶段自动迭代调优
- **多门验证系统**: 反作弊 / 编译 / 正确性 / 性能四重验证

---

## 快速开始

### 安装

```bash
cd agentic_operator_framework
pip install -e ".[dev]"
```

### 基本使用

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

### Q 值记忆

```python
from agentic_operator_framework.memory.q_value_engine import QValueEngine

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
```

---

## 项目结构

```
agentic_operator_framework/
├── core/                          # 核心组件
│   ├── state.py                   # AgenticState, Phase, TaskInput
│   └── master_graph.py           # LangGraph Master Graph
├── agents/                       # Agent 角色
│   ├── roles.py                  # AgentRole, AgentConfig
│   ├── scheduler.py              # AgentScheduler (phase 路由)
│   ├── master_agent.py           # MasterAgentImpl
│   ├── analyzer_agent.py         # AnalyzerAgentImpl
│   ├── implementer_agent.py      # ImplementerAgentImpl
│   └── reviewer_agent.py         # ReviewerAgentImpl
├── memory/                       # 记忆子系统
│   ├── llm_wiki.py              # LLMWiki, MemoryEntry
│   ├── layers/                  # 三层存储
│   │   ├── raw_layer.py         # L1: 原始资料层
│   │   ├── wiki_layer.py        # L2: 维基页面层
│   │   └── schema_layer.py      # L3: 模式约束层
│   ├── q_matrix.py              # QMatrix, QMatrixConfig
│   └── q_value_engine.py        # QValueEngine (Monte Carlo 更新)
├── workflows/                    # 工作流
│   ├── subgraphs.py             # CANNbotPhaseRunner, PhaseConfig
│   ├── operator_gen_graph.py    # 算子生成子图 (6阶段)
│   ├── infer_opt_graph.py       # 推理优化子图
│   ├── code_review_graph.py     # 代码检视子图
│   ├── autoloop_integration.py  # AutoLoop 集成
│   └── verification_gates.py    # 多门验证系统
├── scripts/                      # 脚本
│   ├── install.sh               # 安装脚本
│   ├── run.sh                   # 运行脚本
│   └── verify.sh                # 验证脚本
├── tests/                       # 测试 (24 tests)
└── pyproject.toml               # 项目配置
```

---

## 核心概念

### Phase (阶段)

| Phase | Agent | 描述 |
|-------|-------|------|
| `phase_0` | Analyzer | 模型分析与基线建立 |
| `phase_1` | Implementer | 并行化改造 (多卡场景) |
| `phase_2` | Implementer | KVCache + Flash Attention 改造 |
| `phase_3` | Implementer | 融合算子替换 |
| `phase_4` | Reviewer | 图模式适配 (CANN GE) |
| `phase_5` | Master | 性能优化与总结 (AutoLoop) |

### Q 值矩阵

核心创新：**每条经验对不同 Agent 在不同阶段具有差异化价值评分**。

```
Q[agent_id][stage][experience_id] = 经验 e 对 Agent a 在阶段 s 下的预期价值
```

---

## 文档

完整文档位于 `agentic_operator_framework/README.md`

设计文档位于 `docs/superpowers/specs/`

---

## 测试

```bash
# 运行所有测试
pytest agentic_operator_framework/tests/ -v

# 验证安装
./agentic_operator_framework/scripts/verify.sh
```

---

## 许可证

本项目仅供研究和学习使用。
