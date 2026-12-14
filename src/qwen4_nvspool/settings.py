import hashlib
import json
import os
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = tomllib.loads((ROOT / "config" / "model.toml").read_text())
MODEL = CONFIG["profile"]
CAP = CONFIG["cap"]
CONTEXT = CONFIG["context"]
STORAGE = CONFIG["storage"]

data_dir = Path.home() / ".cache" / "q4-nvspool"
default_checkpoint = data_dir / f"{CONFIG['model_id'].split('/')[-1]}-{CONFIG['revision'][:7]}"
CHECKPOINT = Path(os.environ.get("Q4_NVSPOOL_MODEL_DIR", default_checkpoint)).expanduser().resolve()


def configure_storage():
    os.environ.setdefault("NVSPOOL_HOME", str(data_dir / "nvspool-home"))


def verify_checkpoint():
    try:
        index_bytes = (CHECKPOINT / "model.safetensors.index.json").read_bytes()
        if hashlib.sha256(index_bytes).hexdigest() != CONFIG["index_sha256"]:
            raise ValueError("checkpoint index does not match the pinned revision")
        shards = sorted(set(json.loads(index_bytes)["weight_map"].values()))
        for shard, expected_bytes in zip(shards, CONFIG["shard_sizes"], strict=True):
            if (CHECKPOINT / shard).stat().st_size != expected_bytes:
                raise ValueError(f"incorrect file size for {shard}")
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Checkpoint check failed: {exc}. See the install instructions.") from exc


def prepare_store(*, log=print):
    from nvspool import storage
    from nvspool.profile import resolve

    configure_storage()
    verify_checkpoint()
    profile = resolve(MODEL, cap=CAP, context=CONTEXT)
    return storage.ensure(profile, STORAGE, str(CHECKPOINT), log=log)
