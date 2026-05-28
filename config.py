"""
配置管理 - 解耦外部模块路径

通过环境变量或配置文件指定外部模块位置，实现框架与模块的解耦。
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class FrameworkConfig:
    """框架配置"""

    # CANNbot Skills 路径
    cannbot_skills_path: Optional[str] = None

    # LLM Wiki (Obsidian Vault) 路径
    llm_wiki_vault_path: Optional[str] = None

    # Claude Code CLI 路径（默认使用系统 PATH 中的）
    claude_path: str = "claude"

    # 工作目录（算子代码所在目录）
    work_dir: str = os.getcwd()

    # 内部状态
    _llm_wiki_experience_raw_path_override: Optional[str] = field(default=None, repr=False)

    @property
    def llm_wiki_experience_raw_path(self) -> Optional[str]:
        """经验持久化目录，根据 llm_wiki_vault_path 动态构建"""
        if self._llm_wiki_experience_raw_path_override:
            return self._llm_wiki_experience_raw_path_override
        if self.llm_wiki_vault_path:
            return str(Path(self.llm_wiki_vault_path) / "raw" / "01-articles")
        return None


def load_config() -> FrameworkConfig:
    """
    从环境变量加载配置

    环境变量:
        AOF_CANNBOT_SKILLS_PATH: CANNbot Skills 路径
        AOF_LLM_WIKI_PATH: LLM Wiki Vault 路径
        AOF_LLM_WIKI_EXPERIENCE_RAW_PATH: LLM Wiki 经验持久化目录（可选，会覆盖动态计算）
        AOF_CLAUDE_PATH: Claude Code CLI 路径
        AOF_WORK_DIR: 工作目录
    """
    experience_override = os.environ.get("AOF_LLM_WIKI_EXPERIENCE_RAW_PATH")
    config = FrameworkConfig(
        cannbot_skills_path=os.environ.get("AOF_CANNBOT_SKILLS_PATH"),
        llm_wiki_vault_path=os.environ.get("AOF_LLM_WIKI_PATH"),
        claude_path=os.environ.get("AOF_CLAUDE_PATH", "claude"),
        work_dir=os.environ.get("AOF_WORK_DIR", os.getcwd()),
    )
    if experience_override:
        config._llm_wiki_experience_raw_path_override = experience_override
    return config


def resolve_path(path: Optional[str], default: Optional[str] = None) -> Optional[Path]:
    """解析路径，支持 ~ 扩展"""
    if path is None:
        return Path(default) if default else None
    return Path(os.path.expanduser(path))


# 全局配置实例
_config: Optional[FrameworkConfig] = None


def get_config() -> FrameworkConfig:
    """获取全局配置（单例）"""
    global _config
    if _config is None:
        _config = load_config()
    return _config


def set_config(config: FrameworkConfig):
    """设置全局配置"""
    global _config
    _config = config


def init(
    cannbot_skills_path: Optional[str] = None,
    llm_wiki_path: Optional[str] = None,
    llm_wiki_experience_raw_path: Optional[str] = None,
    work_dir: Optional[str] = None,
):
    """
    初始化框架配置

    Args:
        cannbot_skills_path: CANNbot Skills 目录路径
        llm_wiki_path: LLM Wiki Vault 路径
        llm_wiki_experience_raw_path: LLM Wiki 经验持久化目录（可选，会覆盖基于 vault_path 的动态计算）
        work_dir: 工作目录（算子代码所在目录）
    """
    global _config
    _config = FrameworkConfig(
        cannbot_skills_path=cannbot_skills_path,
        llm_wiki_vault_path=llm_wiki_path,
        work_dir=work_dir or os.getcwd(),
    )
    if llm_wiki_experience_raw_path:
        _config._llm_wiki_experience_raw_path_override = llm_wiki_experience_raw_path
