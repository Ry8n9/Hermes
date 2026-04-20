"""Interactive REPL session."""

from hermes.client import stream_message


SYSTEM_PROMPT = """\
You are Hermes, a terminal-first AI assistant. You help with coding, shell tasks,
and orchestrate Claude Code skills and MCP tools as requested.
"""


class Session:
    def __init__(self) -> None:
        self.history: list[dict] = []

    def run(self) -> None:
        print("Hermes session started. Type 'exit' to quit.\n")
        while True:
            try:
                user_input = input("you> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye.")
                break

            if user_input.lower() in ("exit", "quit"):
                print("Goodbye.")
                break
            if not user_input:
                continue

            self.history.append({"role": "user", "content": user_input})

            print("hermes> ", end="", flush=True)
            response_text = ""
            for chunk in stream_message(SYSTEM_PROMPT, self.history):
                print(chunk, end="", flush=True)
                response_text += chunk
            print()

            self.history.append({"role": "assistant", "content": response_text})
