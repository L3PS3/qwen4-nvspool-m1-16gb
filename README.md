# Qwen4 on a Mac mini M1 with 16 GB

Run **Qwen4-35B-A3B 4-bit** on a Mac with **16 GB of RAM**. **NVSpool streams model weights from the SSD** as it needs them, so the 31 GB model does not have to fit in RAM. Chat in your browser, use the terminal with thinking on or off, or connect an app to the local chat API.

## How fast was it?

In an interactive chat on the same Mac, generation reached **8.8 tokens per second**.

### `exact` vs `top4`

We gave both modes the **same request** on the Mac mini M1. These are the generation speeds reported by NVSpool.

| Mode | Runs | Generated tokens per second |
| --- | ---: | ---: |
| `exact` | 2 | **4.4 and 4.6** |
| `top4` | 1 | **6.3** |

A token is a small piece of text. Each run processed 2,741 input tokens and generated 128 output tokens. The speeds in the table cover generation after the prompt was processed.

For each new token, `exact` uses all the experts the model selects. `top4` uses the four highest-ranked picks. This package starts in `top4` mode. We measured speed and did not compare answer quality.

## Install

You need an Apple Silicon Mac, about **35 GB of free disk space**, and an internet connection for setup. We tested on macOS 15.8.2. The first install downloads about **31 GB** of model files. A Hugging Face account is optional for this public checkpoint.

```bash
git clone https://github.com/L3PS3/qwen4-nvspool-m1-16gb.git
cd qwen4-nvspool-m1-16gb
bash scripts/install.sh
bash scripts/start-server.sh
```

[Open the chat on your Mac](http://127.0.0.1:11500/). Apps that support the OpenAI API can use `http://127.0.0.1:11500/v1` as the base URL and `qwen4-35b:top4` as the model.

### Already have the model?

Set `Q4_NVSPOOL_MODEL_DIR` to the folder containing the [pinned checkpoint](config/model.toml). The installer checks your existing files and skips the model download. Keep the variable set when starting the server or chat.

```bash
export Q4_NVSPOOL_MODEL_DIR="$HOME/Models/Qwen4-35B-A3B-4bit-text"
bash scripts/install.sh
bash scripts/start-server.sh
```

## Chat in the terminal

```bash
bash scripts/start-chat.sh
```

Thinking starts on. Type `/set thinking off` to turn it off, or `/set thinking on` to turn it back on. Use `/stats` to see the last request, `/clear` to clear the conversation, and `/bye` to exit.

<details>
<summary>API example, benchmark, and test notes</summary>

### Call the local chat API

With the server running, open a second terminal and run:

```bash
curl http://127.0.0.1:11500/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen4-35b:top4","messages":[{"role":"user","content":"Hi!"}],"max_tokens":64}'
```

### Repeat the benchmark

```bash
mkdir -p benchmark-results
bash scripts/benchmark.sh --warmup 1 --runs 5 --max-tokens 64 > benchmark-results/m1.json
```

This script repeats a fixed prompt in `top4` mode with thinking off. The JSON reports prompt preparation, generation speed, and prompt reuse separately.

### Test and install details

- Tested on a Mac mini M1 (Macmini9,1), 16 GB, macOS 15.8.2 (24H232). NVSpool 0.1.1 and MLX 0.32.5 ran on Metal. The [checkpoint and test settings](config/model.toml) and [Python dependency versions](requirements.lock.txt) are pinned.
- Both modes used cap 35, shared storage, path C, and no prompt reuse. Prompt preparation took 25.5 and 25.1 seconds with `exact`, and 24.8 seconds with `top4`. We kept cap 35 after seeing new swap-outs at cap 40 and none in the cap 35 comparison. See [NVSpool issue #20](https://github.com/jhdcho/nvspool/issues/20).
- The comparison used a 4,096-token context setting. The packaged chat uses a separate 8,192-token setting.
- The installer uses `uv` to set up Python 3.13.17 and a local `.venv`. Model files and the NVSpool index live under `~/.cache/q4-nvspool/` by default. Local verification reused the existing model files.

</details>

## Credits and license

[Jason Cho's NVSpool](https://github.com/jhdcho/nvspool) provides inference, the web interface, and the API server. This repository adds the installation and launch scripts, the terminal thinking toggle, and a repeatable benchmark. The wrapper and packaging are Apache-2.0. See the [license](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md).
