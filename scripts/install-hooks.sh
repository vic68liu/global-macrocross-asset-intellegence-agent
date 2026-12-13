#!/usr/bin/env bash
# 启用仓库内 Git hooks（提交前质量门禁）
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git config core.hooksPath .githooks
chmod +x .githooks/* scripts/*.sh 2>/dev/null || true
echo "✅ Git hooks 已启用 (core.hooksPath=.githooks)"
echo "   - pre-commit : 冲突标记 / 密钥扫描 / ruff(Python) / sqlfluff(SQL)"
echo "   - commit-msg : Conventional Commits 校验"
echo "   如工具缺失会自动跳过对应项；安装后即生效。"