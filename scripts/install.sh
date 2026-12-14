#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ "$(uname -s)" != "Darwin" || "$(uname -m)" != "arm64" ]]; then
  echo "This project requires an Apple Silicon Mac running macOS." >&2
  exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
  if ! command -v curl >/dev/null 2>&1; then
    echo "Install uv 0.13.5 and retry (curl is also required for the model download)." >&2
    exit 1
  fi
  installer="$(mktemp)"
  trap 'rm -f "$installer"' EXIT
  curl -fsSL https://astral.sh/uv/0.13.5/install.sh -o "$installer"
  sh "$installer"
  export PATH="$HOME/.local/bin:$PATH"
fi

if ! command -v uv >/dev/null 2>&1; then
  echo "uv installation did not make the uv command available in PATH." >&2
  exit 1
fi

if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  uv venv --python 3.13.17 "$ROOT/.venv"
fi
uv pip install --python "$ROOT/.venv/bin/python" --no-deps -r "$ROOT/requirements.lock.txt"

export PYTHONPATH="$ROOT/src:$ROOT/third_party/nvspool/src"
bash "$ROOT/scripts/verify-install.sh"
if [[ -z "${Q4_NVSPOOL_MODEL_DIR:-}" ]]; then
  echo "Downloading the pinned Qwen4 checkpoint (31.3 GB) from Hugging Face."
  bash "$ROOT/scripts/download-model.sh"
fi
"$ROOT/.venv/bin/python" -m qwen4_nvspool.launcher prepare

echo
echo "Installation complete. Start the upstream NVSpool web/API server with:"
echo "  bash $ROOT/scripts/start-server.sh"
echo "Or start the recovered interactive thinking wrapper with:"
echo "  bash $ROOT/scripts/start-chat.sh"
