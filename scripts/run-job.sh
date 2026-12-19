#!/usr/bin/env bash
set -euo pipefail
JOB="${1:-}"
case "$JOB" in
  intelligence|content|community|review) ;;
  *) echo "Usage: $0 {intelligence|content|community|review}"; exit 2 ;;
esac
echo "[$(date -Is)] Job requested: $JOB"
echo "请将此脚本连接到你实际可用的 Grok Bot 任务触发方式。"
echo "对应提示词见 scheduler/job-prompts.md；本脚本不会操作 X 网站。"
