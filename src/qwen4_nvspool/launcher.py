import argparse

from .settings import CAP, CHECKPOINT, CONFIG, CONTEXT, MODEL, STORAGE
from .settings import configure_storage, prepare_store, verify_checkpoint


def main():
    parser = argparse.ArgumentParser(description="Set up and serve the pinned Qwen4 checkpoint.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("download")
    commands.add_parser("prepare")
    server = commands.add_parser("serve")
    server.add_argument("--port", type=int, default=11500)
    args = parser.parse_args()

    if args.command == "download":
        from huggingface_hub import snapshot_download

        snapshot_download(CONFIG["model_id"], revision=CONFIG["revision"], local_dir=CHECKPOINT, token=False)
        verify_checkpoint()
    elif args.command == "prepare":
        prepare_store()
    else:
        from nvspool.serve import main as serve

        configure_storage()
        verify_checkpoint()
        serve([MODEL, "--storage", STORAGE, "--from", str(CHECKPOINT), "--cap", str(CAP),
               "--context", str(CONTEXT), "--host", "127.0.0.1", "--port", str(args.port)])


if __name__ == "__main__":
    main()
