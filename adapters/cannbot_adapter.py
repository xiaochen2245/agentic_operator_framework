"""
CANNbot 适配器 - 通过 Claude Code CLI 调用 CANNbot Subagent

解耦设计：CANNbot Skills 作为外部模块，框架通过此适配器调用。
"""

import os
import subprocess
import json
import tempfile
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional

from agentic_operator_framework.config import get_config, resolve_path


class SubagentType(Enum):
    """Subagent 类型"""
    ARCHITECT = "ascendc-kernel-architect"
    DEVELOPER = "ascendc-kernel-developer"
    REVIEWER = "ascendc-kernel-reviewer"


@dataclass
class SubagentResult:
    """Subagent 执行结果"""
    success: bool
    output: str
    error: Optional[str] = None
    artifacts: Optional[dict] = None


class CANNbotAdapter:
    """
    CANNbot Subagent 适配器

    通过 Claude Code CLI 的 /slash command 或直接调用 Subagent。

    使用方式:
        adapter = CANNbotAdapter()
        result = adapter.invoke(
            SubagentType.DEVELOPER,
            operator_name="sger",
            context={"task": "实现 sger 算子"}
        )
    """

    def __init__(
        self,
        skills_path: Optional[str] = None,
        claude_path: str = "claude",
    ):
        """
        初始化适配器

        Args:
            skills_path: CANNbot Skills 路径，默认从配置读取
            claude_path: Claude Code CLI 路径
        """
        config = get_config()
        self.skills_path = resolve_path(skills_path or config.cannbot_skills_path)
        self.claude_path = claude_path or config.claude_path

        if self.skills_path is None:
            raise ValueError(
                "CANNbot Skills 路径未设置。"
                "请通过 init() 设置或设置 AOF_CANNBOT_SKILLS_PATH 环境变量。"
            )

        if not self.skills_path.exists():
            raise FileNotFoundError(f"CANNbot Skills 路径不存在: {self.skills_path}")

    def _read_task_prompt(self, subagent_type: SubagentType, step: int = 1) -> str:
        """
        读取 Subagent 的 prompt 模板

        Args:
            subagent_type: Subagent 类型
            step: 步骤编号 (1, 2, 3...)

        Returns:
            prompt 模板内容
        """
        # 从 workflows/task-prompts.md 读取
        task_prompts_path = self.skills_path / "workflows" / "task-prompts.md"
        if not task_prompts_path.exists():
            return ""

        content = task_prompts_path.read_text(encoding="utf-8")
        # 简单解析：查找对应 step 的 prompt
        # 实际实现应该更复杂，根据 subagent_type 和 step 提取
        return content

    def _build_claude_command(
        self,
        subagent_type: SubagentType,
        task: str,
        context: dict,
    ) -> list[str]:
        """构建 Claude Code 命令"""
        # 构建 prompt
        prompt = self._build_prompt(subagent_type, task, context)

        return [
            self.claude_path,
            "--print",
            prompt,
        ]

    def _build_prompt(
        self,
        subagent_type: SubagentType,
        task: str,
        context: dict,
    ) -> str:
        """构建发送给 Claude Code 的 prompt"""
        # 格式化 context
        context_str = json.dumps(context, ensure_ascii=False, indent=2)

        return f"""\
作为 {subagent_type.value}，请完成以下任务：

任务: {task}

上下文:
{context_str}

请按照 CANNbot 工作流执行。
"""

    def invoke(
        self,
        subagent_type: SubagentType,
        task: str,
        context: Optional[dict] = None,
        timeout: int = 300,
    ) -> SubagentResult:
        """
        调用 Subagent

        Args:
            subagent_type: Subagent 类型
            task: 任务描述
            context: 上下文信息（如算子名称、文件路径等）
            timeout: 超时时间（秒）

        Returns:
            SubagentResult: 执行结果
        """
        context = context or {}

        try:
            cmd = self._build_claude_command(subagent_type, task, context)

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=get_config().work_dir,
            )

            if result.returncode == 0:
                return SubagentResult(
                    success=True,
                    output=result.stdout,
                )
            else:
                return SubagentResult(
                    success=False,
                    output=result.stdout,
                    error=result.stderr,
                )

        except subprocess.TimeoutExpired:
            return SubagentResult(
                success=False,
                output="",
                error=f"执行超时（{timeout}秒）",
            )
        except Exception as e:
            return SubagentResult(
                success=False,
                output="",
                error=str(e),
            )

    def get_available_steps(self) -> list[str]:
        """获取可用的步骤列表"""
        return ["1", "2", "3", "4", "5", "6"]

    def get_skills_info(self) -> dict:
        """获取 Skills 信息"""
        return {
            "skills_path": str(self.skills_path),
            "available_steps": self.get_available_steps(),
            "subagent_types": [e.value for e in SubagentType],
        }


def create_adapter() -> CANNbotAdapter:
    """工厂函数：创建适配器实例"""
    config = get_config()
    return CANNbotAdapter(
        skills_path=config.cannbot_skills_path,
        claude_path=config.claude_path,
    )
