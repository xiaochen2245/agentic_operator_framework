#!/bin/bash
# install.sh - 一键安装自进化算子生成系统

set -e
echo "Agentic Operator Framework 安装脚本 v1.0"

# 1. 安装 Claude Code
npm install -g @anthropic-ai/claude-code

# 2. 安装 AutoLoop
pip install autoloop-ai

# 3. 安装 llm-wiki
npm install -g llm-wiki
llm-wiki init --path ./wiki-repo

# 4. 克隆 CANNbot Skills
git submodule add https://gitcode.com/cann/cannbot-skills.git

# 5. 创建软链
mkdir -p .claude/skills
ln -s ../../../custom-skills/evokernel-memory .claude/skills/ 2>/dev/null || true
ln -s ../../../custom-skills/llm-wiki-client .claude/skills/ 2>/dev/null || true

# 6. 配置 MCP
cat > .claude/mcp.json << 'EOF'
{
  "mcpServers": {
    "llm-wiki": {
      "command": "llm-wiki",
      "args": ["serve", "--path", "./wiki-repo"]
    }
  }
}
EOF

echo "✓ 安装完成！运行 ./run.sh 启动系统"
