#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  echo "Run ./scripts/install.sh first." >&2
  exit 1
fi
export PYTHONPATH="$ROOT/src:$ROOT/third_party/nvspool/src"
exec "$ROOT/.venv/bin/python" -m qwen4_nvspool.launcher serve "$@"
