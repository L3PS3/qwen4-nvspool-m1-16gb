"""Terminal-only NVSpool Qwen4 chat with selectable thinking.

This is the recovered local harness, with the checkpoint location supplied by
the installation scripts instead of a machine-specific absolute path.
"""

import argparse

from nvspool.chat import open_engine, format_stats

from .settings import CAP, CONTEXT, MODEL, prepare_store


parser = argparse.ArgumentParser(description="NVSpool Qwen4 terminal chat")
parser.add_argument("--thinking", choices=("on", "off"), default="on")
args = parser.parse_args()
thinking_enabled = args.thinking == "on"

store = prepare_store()
engine = open_engine(MODEL, cap=CAP, store=store, context=CONTEXT)
messages = []


def ask(prompt):
    messages.append({"role": "user", "content": prompt})
    state = {"thought": False, "answer": False}

    def show_thought(chunk):
        if not state["thought"]:
            print("\n[THINKING]\n", end="")
            state["thought"] = True
        print(chunk, end="", flush=True)

    def show_answer(chunk):
        if not state["answer"]:
            print("\n[RISPOSTA]\n", end="")
            state["answer"] = True
        print(chunk, end="", flush=True)

    result = engine.complete(
        messages,
        max_tokens=1024,
        thinking=thinking_enabled,
        on_reasoning=show_thought,
        on_text=show_answer,
    )
    messages.append({"role": "assistant", "content": result["raw_text"]})
    stats = result["stats"]
    print(
        "\n\n[thinking={}, {} token generati, {:.1f} token generati al secondo]".format(
            stats["thinking"], stats["completion_tokens"], stats["decode_tok_s"]
        )
    )


try:
    print("{} · cap {} · contesto {} · thinking {}".format(
        MODEL, CAP, CONTEXT, "on" if thinking_enabled else "off"
    ))
    print("/set thinking on|off · /stats · /clear · /bye")
    while True:
        try:
            prompt = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if prompt == "/bye":
            break
        if prompt == "/stats":
            print("thinking {}".format("on" if thinking_enabled else "off"))
            print(format_stats(engine.status()))
            continue
        if prompt.startswith("/set thinking "):
            value = prompt.split()[-1].lower()
            if value in ("on", "off"):
                thinking_enabled = value == "on"
                print("thinking {}".format(value))
            else:
                print("usa /set thinking on oppure /set thinking off")
            continue
        if prompt == "/clear":
            messages.clear()
            engine.session.clear_prefix()
            print("cronologia e prefix cache pulite")
            continue
        if prompt:
            try:
                ask(prompt)
            except KeyboardInterrupt:
                print("\n[interrotto: riavvia lo script prima della prossima richiesta]")
                break
finally:
    engine.close()
