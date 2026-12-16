#!/usr/bin/env python3
"""Run or resume a Spec Kit Workflow with non-interactive gate input."""

import argparse
import subprocess
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run a direct Workflow until its next gate without inheriting a terminal.",
        epilog="Workflow options are forwarded to Specify. Use a real interactive terminal to answer an approval.",
    )
    parser.add_argument("action", choices=("run", "resume"))
    arguments = sys.argv[1:] if argv is None else argv
    args = parser.parse_args(arguments[:1])
    try:
        return subprocess.run(
            ["specify", "workflow", args.action, *arguments[1:]],
            # Windows NUL can report isatty() == True. An empty, closed pipe
            # is non-interactive on both Windows and POSIX.
            input=b"",
            check=False,
        ).returncode
    except OSError as exc:
        print(f"Cannot launch Specify: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
