#!/usr/bin/env python3
"""Run a small, repeatable NVSpool decode benchmark and emit JSON."""

import argparse
import json
import platform
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import version

from nvspool.chat import open_engine

from qwen4_nvspool.settings import CAP, CONTEXT, MODEL, STORAGE, prepare_store

DEFAULT_PROMPT = "In una frase, spiega che cos'è una cache."


def mac_model():
    try:
        return subprocess.check_output(
            ["/usr/sbin/sysctl", "-n", "hw.model"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--max-tokens", type=int, default=64)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    args = parser.parse_args()
    if args.warmup < 0 or args.runs < 1 or args.max_tokens < 1:
        parser.error("warmup must be >= 0; runs and max-tokens must be >= 1")

    store = prepare_store(log=lambda message: print(message, file=sys.stderr))
    engine = open_engine(MODEL, cap=CAP, store=store, context=CONTEXT)
    measured = []
    try:
        for index in range(args.warmup + args.runs):
            result = engine.complete(
                [{"role": "user", "content": args.prompt}],
                max_tokens=args.max_tokens,
                thinking=False,
                seed=0,
            )
            if index >= args.warmup:
                stats = result["stats"]
                measured.append({
                    "prompt_tokens": stats["prompt_tokens"],
                    "reused_prompt_tokens": stats["reused_tokens"],
                    "prefilled_prompt_tokens": stats["prefilled_tokens"],
                    "prompt_prefill_seconds": stats["prefill_seconds"],
                    "prompt_prefill_tokens_per_second": stats["prefill_tok_s"],
                    "generated_output_tokens": stats["completion_tokens"],
                    "generation_tokens_per_second": stats["decode_tok_s"],
                    "time_to_first_generated_token_seconds": stats["time_to_first_token"],
                    "disk_read_mb_per_generated_token": stats["mb_per_reply_token"],
                    "waiting_layers_per_generated_token": stats["waiting_layers_per_token"],
                    "process_phys_footprint_gb": stats["phys_footprint_gb"],
                    "mlx_active_gb": stats["mx_active_gb"],
                    "finish_reason": stats["finish_reason"],
                })
        final_status = engine.status()
    finally:
        engine.close()

    decodes = [float(run["generation_tokens_per_second"]) for run in measured if run["generation_tokens_per_second"]]
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "machine": {"model": mac_model(), "architecture": platform.machine(), "macos": platform.mac_ver()[0]},
        "software": {
            "nvspool": "0.1.1 (vendored upstream tag v0.1.1)",
            "mlx": version("mlx"),
            "mlx_lm": version("mlx-lm"),
            "fastapi": version("fastapi"),
            "uvicorn": version("uvicorn"),
        },
        "configuration": {"model": MODEL, "strategy": MODEL.split(":", 1)[1], "storage": STORAGE, "cap": CAP, "context_limit": CONTEXT},
        "protocol": {
            "warmup_runs": args.warmup,
            "measured_runs": args.runs,
            "max_new_tokens": args.max_tokens,
            "thinking": False,
            "seed": 0,
            "prompt": args.prompt,
            "note": "Sequential calls in one process/session. Repeated prompt may benefit from NVSpool prefix reuse.",
        },
        "runs": measured,
        "summary": {
            "median_generated_tokens_per_second": statistics.median(decodes) if decodes else None,
            "generated_tokens_per_second_values": decodes,
            "last_process_peak_phys_footprint_gb": final_status.get("peak_phys_footprint_gb"),
            "last_mlx_active_gb": final_status.get("mx_active_gb"),
            "note": "Process phys_footprint is not total system memory. This script does not monitor swap or system memory pressure.",
        },
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
