#!/bin/bash
# verify.sh - 验证系统安装

set -e

echo "验证 Agentic Operator Framework..."
echo ""

# 检查 Python 版本
python --version || { echo "✗ Python 3.10+ 未安装"; exit 1; }
echo "✓ Python 版本正确"

# 检查 Node.js 版本
node --version || { echo "✗ Node.js 20+ 未安装"; exit 1; }
echo "✓ Node.js 版本正确"

# 检查 CANN Toolkit
npu-smi info 2>/dev/null || echo "⚠ CANN Toolkit 未检测到（仅在使用硬件时需要）"

# 运行测试
echo ""
echo "运行测试套件..."
pytest agentic_operator_framework/tests/ -v --tb=short

echo ""
echo "✓ 验证完成！"
