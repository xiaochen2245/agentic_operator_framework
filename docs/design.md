# Agentic Operator Framework 设计文档

## 概述

本文档记录 Agentic Operator Framework 的设计理念和架构更改。

---

## 一、设计理念

### 1.1 解耦设计

本框架采用**解耦设计**，将协调层与外部模块分离：

```
┌─────────────────────────────────────────────────────────┐
│           agentic_operator_framework (协调层)              │
│  负责：LangGraph 状态机、Q 值记忆、工作流编排              │
└───────────────────────┬─────────────────────────────────┘
                        │ 适配器接口
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
┌───────────────┐ ┌───────────┐ ┌───────────────┐
│   CANNbot    │ │  llm-wiki │ │  其他模块...   │
│   Skills     │ │   Vault   │ │               │
└───────────────┘ └───────────┘ └───────────────┘
```

**优点**：
- 各模块可独立迭代
- 用户可选择使用哪些外部模块
- 便于复用和替换

### 1.2 分层架构

| 层级 | 职责 | 位置 |
|------|------|------|
| 协调层 | LangGraph 工作流编排 | 框架核心 |
| 适配器层 | 外部模块接口转换 | `adapters/` |
| 记忆层 | 内存/KV 存储 | `memory/` |
| 外部模块 | 独立运行的服务 | 外部项目 |

### 1.3 配置驱动

通过配置管理外部模块路径，支持两种方式：

1. **代码初始化**：`init(cannbot_skills_path=...)`
2. **环境变量**：`AOF_CANNBOT_SKILLS_PATH=...`

---

## 二、架构更改记录

### 2.1 目录结构修复

**问题**：原项目使用双层嵌套结构，导致安装复杂。

```
# 原结构（错误）
agentic_operator_framework/
└── agentic_operator_framework/
    ├── agents/
    └── ...

# 修复后（正确）
agentic_operator_framework/
├── agents/
├── core/
├── adapters/
└── ...
```

**修复内容**：
- 移除双层嵌套
- 目录结构与包名一致

### 2.2 依赖声明修正

**问题**：`pyproject.toml` 声明了不存在的依赖。

```toml
# 原 pyproject.toml（错误）
[project]
dependencies = [
    "langgraph>=0.0.20",
    "autoloop-ai>=0.1.0",   # 不存在
    "llm-wiki>=0.4.1",      # 不存在
]

# 修复后
[project]
dependencies = [
    "langgraph>=0.0.20",
]
```

**说明**：
- `autoloop-ai` 和 `llm-wiki` 是外部服务，不是 pip 包
- 框架内部已有内存版本的 `LLMWiki` 实现

### 2.3 新增适配器模块

新增 `adapters/` 目录，实现外部模块的解耦接入：

```
adapters/
├── __init__.py
├── cannbot_adapter.py        # CANNbot Skills 适配器
└── obsidian_wiki_adapter.py  # Obsidian Wiki 适配器
```

#### CANNbotAdapter

通过 Claude Code CLI 调用 CANNbot Subagent：

```python
from agentic_operator_framework.adapters import CANNbotAdapter, SubagentType

adapter = CANNbotAdapter()
result = adapter.invoke(
    subagent_type=SubagentType.DEVELOPER,
    task="实现 sger 算子",
    context={"op_type": "sger"}
)
```

#### ObsidianWikiAdapter

直接读取 Obsidian vault 文件系统：

```python
from agentic_operator_framework.adapters import ObsidianWikiAdapter

wiki = ObsidianWikiAdapter()
results = wiki.query("ascend c tiling 优化")
```

### 2.4 配置模块

新增 `config.py`，统一管理外部模块配置：

```python
from agentic_operator_framework import init, get_config

# 初始化
init(
    cannbot_skills_path="/path/to/cannbot-skills",
    llm_wiki_path="/path/to/llm-wiki",
    work_dir="/path/to/work"
)

# 使用
config = get_config()
```

**环境变量**：
- `AOF_CANNBOT_SKILLS_PATH` - CANNbot Skills 路径
- `AOF_LLM_WIKI_PATH` - llm-wiki Vault 路径
- `AOF_WORK_DIR` - 工作目录
- `AOF_CLAUDE_PATH` - Claude Code CLI 路径

---

## 三、模块说明

### 3.1 核心模块 (`core/`)

| 文件 | 职责 |
|------|------|
| `state.py` | AgenticState 状态定义 |
| `master_graph.py` | LangGraph 主图构建 |

### 3.2 适配器 (`adapters/`)

| 文件 | 职责 |
|------|------|
| `cannbot_adapter.py` | 调用 Claude Code CLI 执行 Subagent |
| `obsidian_wiki_adapter.py` | 读取 Obsidian vault 文件 |

### 3.3 记忆模块 (`memory/`)

| 文件 | 职责 |
|------|------|
| `llm_wiki.py` | 内存版 Wiki 实现 |
| `q_matrix.py` | Q 值矩阵 |
| `q_value_engine.py` | Q 值计算引擎（支持 Wiki 持久化） |

### 3.4 Q 值与 Wiki 联动

`QValueEngine` 支持与 Obsidian Wiki 联动，实现经验的持久化：

```python
from agentic_operator_framework.adapters import ObsidianWikiAdapter
from agentic_operator_framework.memory.q_value_engine import QValueEngine

# 创建关联
wiki = ObsidianWikiAdapter()
q_engine = QValueEngine(wiki_adapter=wiki, sync_to_wiki=True)

# 记录经验时自动写入 raw/（供后续 /ingest 整理）
q_engine.record_experience(
    agent_id="implementer",
    stage="phase_1",
    experience_id="tiling_optimization",
    result={"success": True},
    op_type="sger"
)
```

**写入位置**：`raw/09-archive/q-value-{experience_id}-{op_type}-{timestamp}.md`

**流程**：经验写入 raw/ → 后续执行 /ingest → 整理到 wiki/sources/、wiki/concepts/ 等

### 3.5 工作流 (`workflows/`)

| 文件 | 职责 |
|------|------|
| `subgraphs.py` | 阶段执行器 |
| `operator_gen_graph.py` | 算子生成子图 |
| `verification_gates.py` | 多门验证系统 |

---

## 四、待接入模块

### 4.1 CANNbot Skills

**路径**：外部配置
**接口**：Claude Code CLI

```python
adapter = CANNbotAdapter()
result = adapter.invoke(SubagentType.DEVELOPER, task="...", context={})
```

### 4.2 llm-wiki Vault

**路径**：外部配置（Obsidian vault）
**接口**：文件系统 + Claude Code `/query`

```python
wiki = ObsidianWikiAdapter()
results = wiki.query("问题")
```

---

## 五、设计决策

### 5.1 为什么选择解耦？

1. **复用性**：CANNbot Skills 可被其他框架使用
2. **独立性**：llm-wiki 可独立维护和迭代
3. **灵活性**：用户可选择替换任意外部模块

### 5.2 为什么保留内存版 LLMWiki？

- 快速原型验证
- 无需外部依赖
- 测试和开发环境友好

### 5.3 为什么用适配器模式？

适配器模式提供：
- 统一接口
- 协议转换
- 错误处理

---

## 六、未来规划

1. 支持更多外部模块适配器
2. 完善 Q 值矩阵与外部 Wiki 的联动
3. 优化 CANNbotAdapter 的调用效率
4. 添加更多验证门类型

---

## 七、版本历史

| 版本 | 日期 | 更改 |
|------|------|------|
| 0.1.0 | 2026-05-28 | 初始版本 + 解耦改造 |
