from __future__ import annotations

import argparse

import uvicorn

from wordnetx.config import host, port, wordnet_data_dir
from wordnetx.core.wordnet import installed, setup_lexicon


def cmd_setup() -> int:
    if installed():
        print(f"Open English WordNet 2025 is ready at {wordnet_data_dir()}")
        return 0

    print("Installing Open English WordNet 2025...")
    try:
        ready = setup_lexicon()
    except Exception as exc:
        print(f"Setup failed: {exc}")
        print("Fix the network/download issue and run setup again.")
        return 1

    if not ready:
        print("Setup finished but OEWN 2025 was not found in the configured Wn database.")
        return 1

    print(f"Open English WordNet 2025 is ready at {wordnet_data_dir()}")
    return 0


def cmd_run() -> int:
    if not installed():
        print("Open English WordNet 2025 is not installed.")
        print("Run: wordnetx setup")
        return 1

    print(f"WordNetX running at http://{host()}:{port()}")
    uvicorn.run("wordnetx.api.app:app", host=host(), port=port())
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="wordnetx")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("setup", help="Install Open English WordNet 2025")
    sub.add_parser("run", help="Run the local WordNetX server")
    args = parser.parse_args()

    if args.command == "setup":
        return cmd_setup()
    return cmd_run()


if __name__ == "__main__":
    raise SystemExit(main())
