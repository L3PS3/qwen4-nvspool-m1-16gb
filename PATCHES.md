# Patch inventory

- No changes to the NVSpool engine were made for the reported run. The vendored NVSpool source is unchanged from upstream tag `v0.1.1`.
- The tested Qwen4 support came from the pinned `jundot/mlx-lm` commit documented in `requirements.lock.txt`, not from a local patch authored in this repository.
- The recovered terminal wrapper only calls the public NVSpool `storage`, `profile`, and `chat` interfaces. It adds an interactive thinking toggle and accepts a checkpoint path from the environment rather than a local absolute path.
