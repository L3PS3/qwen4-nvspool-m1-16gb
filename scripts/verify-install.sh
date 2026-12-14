#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/third_party/nvspool/src${PYTHONPATH:+:$PYTHONPATH}"
"$ROOT/.venv/bin/python" - <<'PY'
import importlib.metadata as metadata
import mlx.core as mx
import mlx_lm
import nvspool

print(f"NVSpool source: {nvspool.__file__} (vendored upstream v0.1.1)")
for name in ("mlx", "mlx-lm", "fastapi", "uvicorn", "numpy", "huggingface-hub"):
    print(f"{name}=={metadata.version(name)}")
print(f"MLX default device: {mx.default_device()}")
print(f"Metal available: {mx.metal.is_available()}")
if not mx.metal.is_available():
    raise SystemExit("MLX does not report Metal support on this machine")
PY
"$ROOT/.venv/bin/python" -m nvspool --help >/dev/null
echo "Imports, Metal check, and upstream NVSpool CLI check passed."
