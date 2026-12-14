# Qwen4-35B-A3B on a 16 GB Apple Silicon Mac with NVSpool

This repository packages a reproducible way to download and run the same Qwen4-35B-A3B 4-bit MLX checkpoint tested on a Mac mini M1 with **16 GB unified memory**. It includes the upstream NVSpool v0.1.1 source, the recovered interactive thinking wrapper, pinned runtime dependencies, model download and launch scripts, and a repeatable benchmark harness.

The inference engine and HTTP/web server are upstream NVSpool. This repository does not claim a new engine or NVSpool patch. The custom contribution is a small terminal wrapper plus setup and measurement scripts. The source and ownership details are in [Third-party notices](THIRD_PARTY_NOTICES.md) and [Patch inventory](PATCHES.md).

## Requirements

- Apple Silicon Mac (tested on Mac mini M1, Macmini9,1, 16 GB).
- macOS 15.8.2 was used for the recorded test. Other macOS versions are not yet validated here.
- Python 3.13.17 (the installer asks `uv` to provision it if needed) and `uv`. If `uv` is missing, the installer uses the official Astral installer for uv 0.13.5.
- About 35 GB free disk space for the pinned 31.3 GB checkpoint and NVSpool's shared index/core files. Keep the downloaded checkpoint on local storage for the tested configuration.
- Network access to GitHub, PyPI, and Hugging Face for installation and model download. No Hugging Face account or token is needed for this public checkpoint.

16 GB is the tested machine's installed unified memory, not a promise that every context length, cap, workload, or background-memory condition will fit safely.

## Install

```bash
git clone https://github.com/L3PS3/qwen4-nvspool-m1.git
cd qwen4-nvspool-m1
bash scripts/install.sh
```

The installer creates a project-local `.venv`, installs the dependency versions in `requirements.lock.txt`, downloads the pinned 31.3 GB checkpoint and builds the NVSpool shared index. Model files and the index live outside the repository by default:

- checkpoint: `~/.cache/q4-nvspool/Qwen4-35B-A3B-4bit-text-a273992c`
- NVSpool data: `~/.cache/q4-nvspool/nvspool-home`

Already have the checkpoint? Set `Q4_NVSPOOL_MODEL_DIR` to its folder. The installer will check the pinned index hash and the seven shard sizes and reuse the files without downloading weights. Keep the variable set when starting the server or chat. `NVSPOOL_HOME` optionally changes where the shared index is stored.

```bash
export Q4_NVSPOOL_MODEL_DIR="$HOME/Models/Qwen4-35B-A3B-4bit-text"
bash scripts/install.sh
```

## Use the server and web chat

```bash
bash scripts/start-server.sh
```

Open <http://127.0.0.1:11500/> for the NVSpool web interface. The server also exposes the NVSpool OpenAI-compatible API at `http://127.0.0.1:11500/v1`. It binds to localhost by default. To try the API from another terminal:

```bash
curl http://127.0.0.1:11500/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen4-35b:top4","messages":[{"role":"user","content":"Ciao!"}],"max_tokens":64}'
```

The launch script uses shared storage, `qwen4-35b:top4`, cap 35, and configured context limit 8192, matching the test setup. The configured context limit does not mean an 8,192-token prompt has been validated.

## Use the recovered interactive wrapper

```bash
bash scripts/start-chat.sh
```

The wrapper starts with thinking enabled. During a session use `/set thinking off` or `/set thinking on`; `/stats`, `/clear`, and `/bye` are also available. To start with thinking off:

```bash
bash scripts/start-chat.sh --thinking off
```

This is an in-process NVSpool client, not a separate inference engine or a replacement for the upstream HTTP server.

## Repeatable measurements

After installation, run:

```bash
mkdir -p benchmark-results
bash scripts/benchmark.sh --warmup 1 --runs 5 --max-tokens 64 \
  > benchmark-results/m1-$(date -u +%Y%m%dT%H%M%SZ).json
```

The script uses a fixed prompt, fixed seed, thinking off, sequential calls in one process, and the same model/strategy/storage/cap/context settings. It reports prompt input tokens separately from generated output tokens and shows prompt prefill speed separately from generation speed. The rate is written as **generated tokens per second**; a token is a text fragment and is not necessarily a whole word. It emits per-run measurements and the median generation rate. Repeated prompt prefix reuse is possible and is explicitly recorded as part of the protocol. Save the JSON with any public result so another person can compare a rerun under the same settings. The script does not monitor system-wide memory pressure or swap.

## Recorded M1 result

The original short test is documented in [NVSpool issue #20](https://github.com/jhdcho/nvspool/issues/20). It used:

- Mac mini M1 (Macmini9,1), 16 GB, macOS 15.8.2 (24H232).
- NVSpool 0.1.1, MLX 0.32.5, mlx-lm fork 0.1.dev1007+g7b35ab571 at commit `7b35ab57159442082a64f0a8282ea61b4940cd17`, FastAPI 0.168.0, Uvicorn 0.56.0.
- `mlx-community/Qwen4-35B-A3B-4bit-text` at revision `a273992c21ffb7ce7fdfd67c360a6497d5bb364f`; shared storage; `top4`; cap 35; configured context 8192; MLX/Metal.
- Seven sequential requests. The second session reported a peak process `phys_footprint` of 5.08 GB and an MLX memory reading of 4.53 GB. The last response generated 20 output tokens at **7.3 generated tokens per second**. That speed describes generation for one response, excluding prompt preparation. The prompt had 105 input tokens. NVSpool reused 44 from the prefix and processed the remaining 61 in 4.0 seconds.

This was a short, uncontrolled compatibility/use test, not an extended benchmark. The included benchmark script provides a repeatable procedure; its results must be run on the target machine and reported separately from the original seven-request observation.

## Limitations

- No output-quality comparison of `top4` and `exact` was performed.
- Cap 35 is the setting used in the short test; general safety at that cap is not established.
- The 8192 context limit was configured, not exercised end to end. Prompts and generations in the original run were short.
- Process `phys_footprint` is not total system memory. The original test did not monitor swap or overall memory pressure.
- The performance observation is from a brief, uncontrolled run on one M1 machine. It is not a general benchmark or a guarantee for other Macs.
- The package uses the same pinned revision as the original test. Local verification uses the existing checkpoint. The full download of all seven shards into an empty cache was not repeated.

## License and attribution

The wrapper and packaging are distributed under Apache-2.0. Vendored NVSpool retains its Apache-2.0 `LICENSE` and `NOTICE`. Dependencies and model files retain their upstream licenses. See [Third-party notices](THIRD_PARTY_NOTICES.md).
