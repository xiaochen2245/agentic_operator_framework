"""
Obsidian Wiki 适配器

通过文件系统接口访问 Obsidian vault，实现与框架的解耦。
"""

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from agentic_operator_framework.config import get_config, resolve_path


@dataclass
class WikiSearchResult:
    """搜索结果"""
    title: str
    path: str
    content_preview: str
    score: float = 0.0


class ObsidianWikiAdapter:
    """
    适配器：访问 Obsidian vault

    解耦设计：vault 作为外部知识库，框架通过此适配器查询。
    """

    def __init__(self, vault_path: Optional[str] = None):
        """
        初始化适配器

        Args:
            vault_path: Vault 路径，默认从配置读取
        """
        config = get_config()
        resolved = resolve_path(vault_path or config.llm_wiki_vault_path)

        if resolved is None:
            raise ValueError(
                "LLM Wiki Vault 路径未设置。"
                "请通过 init() 设置或设置 AOF_LLM_WIKI_PATH 环境变量。"
            )

        if not resolved.exists():
            raise FileNotFoundError(f"LLM Wiki Vault 路径不存在: {resolved}")

        self.vault_path = resolved
        self.wiki_path = self.vault_path / "wiki"
        self.index_path = self.wiki_path / "index.md"

    def _read_file(self, path: Path) -> str:
        """读取文件内容"""
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    def _get_all_pages(self) -> list[tuple[str, Path]]:
        """获取所有 wiki 页面"""
        pages = []
        if not self.wiki_path.exists():
            return pages

        for md_file in self.wiki_path.rglob("*.md"):
            if md_file.name == "index.md":
                continue
            rel_path = md_file.relative_to(self.wiki_path)
            title = md_file.stem.replace("-", " ").replace("_", " ")
            pages.append((title, md_file))
        return pages

    def query(self, question: str, max_results: int = 5) -> list[WikiSearchResult]:
        """
        查询 wiki 知识库

        Args:
            question: 用户问题
            max_results: 最大返回结果数

        Returns:
            WikiSearchResult 列表
        """
        results: list[WikiSearchResult] = []
        question_lower = question.lower()

        # 1. 优先搜索 index.md 中的相关条目
        index_content = self._read_file(self.index_path)
        if index_content:
            # 提取 [[页面名称]] 链接
            links = re.findall(r'\[\[([^\]]+)\]\]', index_content)
            for link in links:
                link_lower = link.lower()
                if any(kw in link_lower for kw in question_lower.split()):
                    # 找到了相关页面，尝试读取内容
                    for page_title, page_path in self._get_all_pages():
                        if link.lower().replace(" ", "") in page_title.lower().replace(" ", ""):
                            content = self._read_file(page_path)
                            results.append(WikiSearchResult(
                                title=page_title,
                                path=str(page_path.relative_to(self.vault_path)),
                                content_preview=content[:500] if content else "",
                                score=1.0
                            ))
                            break

        # 2. 如果 index 匹配不够，进行全文搜索
        if len(results) < max_results:
            for page_title, page_path in self._get_all_pages():
                # 跳过已添加的
                if any(r.path == str(page_path.relative_to(self.vault_path)) for r in results):
                    continue

                content = self._read_file(page_path)
                content_lower = content.lower()

                # 计算匹配分数
                score = 0.0
                keywords = question_lower.split()
                for kw in keywords:
                    if kw in page_title.lower():
                        score += 2.0
                    if kw in content_lower:
                        score += 1.0

                if score > 0:
                    # 找到内容预览
                    preview_start = content_lower.find(keywords[0]) if keywords else 0
                    preview = content[max(0, preview_start-50):preview_start+200] if preview_start >= 0 else content[:250]

                    results.append(WikiSearchResult(
                        title=page_title,
                        path=str(page_path.relative_to(self.vault_path)),
                        content_preview=preview,
                        score=score
                    ))

        # 3. 按分数排序并返回
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:max_results]

    def read_page(self, page_path: str) -> str:
        """
        读取指定页面内容

        Args:
            page_path: 相对于 vault 的路径，如 "concepts/tiling.md"

        Returns:
            页面完整内容
        """
        full_path = self.vault_path / page_path
        return self._read_file(full_path)

    def search_by_tag(self, tag: str) -> list[WikiSearchResult]:
        """
        按标签搜索页面

        Args:
            tag: 标签名（如 "ascendc", "matmul"）

        Returns:
            匹配的页面列表
        """
        results = []
        for page_title, page_path in self._get_all_pages():
            content = self._read_file(page_path)
            # 匹配 tags: [...] 或 #tag
            if f"#{tag}" in content.lower() or f"tags: [{tag}]" in content.lower():
                results.append(WikiSearchResult(
                    title=page_title,
                    path=str(page_path.relative_to(self.vault_path)),
                    content_preview=content[:500],
                    score=1.0
                ))
        return results

    def get_index_summary(self) -> str:
        """获取 index.md 的摘要"""
        return self._read_file(self.index_path)[:1000] if self._read_file(self.index_path) else ""

    def write_q_value_entry(
        self,
        agent_id: str,
        stage: str,
        experience_id: str,
        q_value: float,
        op_type: Optional[str] = None,
    ) -> str:
        """
        写入 Q 值元数据到 Wiki（供后续 /ingest 整理使用）

        注意：Q 值作为经验索引，写入 raw/ 供后续整理。
        后续由知识库的 /ingest skill 整理到 wiki/ 各层。

        Args:
            agent_id: Agent ID
            stage: 阶段
            experience_id: 经验 ID
            q_value: Q 值
            op_type: 算子类型

        Returns:
            写入的文件路径
        """
        from datetime import datetime

        # 写入 raw/09-archive/（已归档的经验）
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        slug = f"q-value-{experience_id}-{op_type or 'general'}-{timestamp}"
        slug = slug.replace("_", "-").replace(" ", "-")
        raw_path = self.vault_path / "raw" / "09-archive"
        file_path = raw_path / f"{slug}.md"

        # 确保目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # 构建内容（原始经验记录，供后续 /ingest 整理）
        content = f"""---
type: experience
agent: {agent_id}
stage: {stage}
experience_id: {experience_id}
op_type: {op_type or 'general'}
q_value: {q_value:.4f}
timestamp: {timestamp}
---

# Experience: {experience_id}

## 元信息

| 字段 | 值 |
|------|-----|
| Agent | {agent_id} |
| Stage | {stage} |
| Experience | {experience_id} |
| Q-Value | {q_value:.4f} |
| Op-Type | {op_type or 'general'} |
| 时间 | {timestamp} |

## 经验内容

（此处由 Agent 填写具体的经验描述、成功/失败因素等）

---

**备注**：此文件由 Agentic Operator Framework 自动生成。
后续通过知识库的 /ingest skill 整理到 wiki/ 结构中。
"""

        file_path.write_text(content, encoding="utf-8")
        return str(file_path.relative_to(self.vault_path))

    def append_to_log(self, entry: str):
        """
        追加日志到 wiki/log.md

        Args:
            entry: 日志内容（不含时间戳前缀）
        """
        from datetime import datetime

        log_path = self.wiki_path / "log.md"
        timestamp = datetime.now().strftime("%Y-%m-%d")

        log_entry = f"\n## [{timestamp}] {entry}"
        log_path.write_text(log_entry + "\n", encoding="utf-8")