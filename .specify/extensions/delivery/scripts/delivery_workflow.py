#!/usr/bin/env python3
"""Run or resume a Spec Kit Workflow with non-interactive gate input."""

import argparse
import os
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
        command = ["specify", "workflow", args.action, *arguments[1:]]
        # Keep interactive launches streaming. Noninteractive callers (CI and
        # the launcher smoke) capture the child bytes first so a Windows code
        # page cannot corrupt the parent host's UTF-8 pipe.
        if os.name != "nt" and sys.stdin.isatty() and sys.stdout.isatty():
            return subprocess.run(command, input=b"", check=False).returncode
        result = subprocess.run(command, input=b"", capture_output=True, check=False)
        if result.stdout:
            sys.stdout.buffer.write(result.stdout)
            sys.stdout.buffer.flush()
        if result.stderr:
            sys.stderr.buffer.write(result.stderr)
            sys.stderr.buffer.flush()
        return result.returncode
    except OSError as exc:
        print(f"Cannot launch Specify: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
