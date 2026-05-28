#!/bin/bash
# run.sh - 启动自进化算子生成系统

# 启动 llm-wiki MCP 服务
llm-wiki serve --path ./wiki-repo --port 3000 &
WIKI_PID=$!

# 启动 Claude Code (自动加载所有 Skills 和 Agents)
claude code

# 退出时清理
kill $WIKI_PID 2>/dev/null || true
