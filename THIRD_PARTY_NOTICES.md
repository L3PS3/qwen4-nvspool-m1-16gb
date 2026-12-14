# Third-party components and attribution

## NVSpool

The complete `nvspool` Python package under `third_party/nvspool/src/nvspool/` is copied unchanged from Jason Cho's upstream [`jhdcho/nvspool`](https://github.com/jhdcho/nvspool), tag `v0.1.1`, peeled commit `626aedd2819e61704968c3c469f5d34cfe5bde9a`. The upstream `LICENSE` and `NOTICE` are preserved alongside it. NVSpool is Apache-2.0 licensed. The upstream server, web interface, model storage, streaming engine and CLI are NVSpool code; they are not original L3PS3 code.

## mlx-lm fork

The environment pins [`jundot/mlx-lm`](https://github.com/jundot/mlx-lm) commit `7b35ab57159442082a64f0a8282ea61b4940cd17` (`Add Qwen4 MoE`). It is installed as a dependency, not copied into this repository. mlx-lm is MIT licensed. That commit adds Qwen4 MoE support in four files; this repository does not claim that patch as its own.

## MLX and Python dependencies

The pinned runtime dependency license declarations were checked against installed package metadata or the upstream license files. They are permissive licenses, except that `tqdm` declares MPL-2.0 and MIT by component; it is installed as an unmodified dependency and is not copied into this repository. No dependency source is vendored beyond NVSpool.

| Package(s) | Declared license(s) |
| --- | --- |
| `annotated-doc`, `annotated-types`, `anyio`, `fastapi`, `filelock`, `h11`, `markdown-it-py`, `mdurl`, `mlx`, `mlx-lm`, `mlx-metal`, `pydantic`, `pydantic-core`, `pyyaml`, `rich`, `tomlkit`, `truststore`, `typer`, `typing-inspection` | MIT |
| `click`, `fsspec`, `httpcore2`, `httpx2`, `idna`, `markupsafe`, `protobuf`, `starlette`, `uvicorn` | BSD-3-Clause |
| `jinja2` | BSD-3-Clause |
| `hf-xet`, `huggingface-hub`, `kernels`, `opentelemetry-api`, `safetensors`, `sentencepiece`, `tokenizers` | Apache-2.0 |
| `transformers` | Apache 2.0 License |
| `numpy` | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| `packaging` | Apache-2.0 OR BSD-2-Clause |
| `pillow` | MIT-CMU |
| `pygments` | BSD-2-Clause |
| `regex` | Apache-2.0 AND CNRI-Python |
| `shellingham` | ISC |
| `tqdm` | MPL-2.0 AND MIT |
| `typing-extensions` | PSF-2.0 |

Upstream references: [MLX](https://github.com/ml-explore/mlx), [mlx-lm](https://github.com/ml-explore/mlx-lm), [FastAPI](https://github.com/fastapi/fastapi), [Uvicorn](https://github.com/encode/uvicorn), [NumPy](https://github.com/numpy/numpy), [Jinja](https://jinja.palletsprojects.com/en/stable/license/), [markdown-it-py](https://pypi.org/project/markdown-it-py/), [safetensors](https://github.com/safetensors/safetensors/blob/main/LICENSE), [tokenizers](https://github.com/huggingface/tokenizers/blob/main/LICENSE).

## Model files

Model weights are not redistributed. `scripts/download-model.sh` downloads `mlx-community/Qwen4-35B-A3B-4bit-text` at the pinned Hugging Face revision in `config/model.toml`. The model card declares Apache-2.0 and credits its conversion from Alibaba Cloud's Qwen4-35B-A3B. The user downloads the weights directly and remains subject to those model terms. See the [MLX checkpoint card](https://huggingface.co/mlx-community/Qwen4-35B-A3B-4bit-text) and [base model card](https://huggingface.co/Qwen/Qwen4-35B-A3B).

## Original contribution

The original project contribution is the recovered terminal chat harness in `src/qwen4_nvspool/chat.py`, the pinned M1-oriented configuration, installer/model-download/server launch scripts, and the repeatable measurement harness. The chat harness is based on the temporary local script used in the test; its inference calls and engine remain NVSpool APIs.
