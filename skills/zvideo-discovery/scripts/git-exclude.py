#!/usr/bin/env python3
"""Register the local Git exclude rule for ZChannel CodeGraph indexes."""

import argparse
import fcntl
import os
from pathlib import Path
import subprocess
import sys


RULE = b"/modules/ZChannel*/.codegraph/"


def git_output(repository, *arguments):
    result = subprocess.run(
        ["git", *arguments], cwd=repository, capture_output=True, text=True, timeout=15,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Cannot resolve the target Git checkout")
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=os.environ.get("ZVIDEO_REPO_ROOT", "."))
    parser.add_argument("--check", action="store_true", help="check without changing Git metadata")
    arguments = parser.parse_args()
    repository = Path(arguments.repo).expanduser().resolve()
    root = Path(git_output(repository, "rev-parse", "--show-toplevel")).resolve()
    if not repository.is_relative_to(root):
        raise RuntimeError("Git resolved a different checkout than the requested repository")
    exclude = Path(git_output(repository, "rev-parse", "--git-path", "info/exclude"))
    if not exclude.is_absolute():
        exclude = repository / exclude
    exclude = exclude.resolve()
    if arguments.check:
        if not exclude.is_file() or RULE not in exclude.read_bytes().splitlines():
            print(f"[FAIL] Local Git exclude rule is missing: {exclude}", file=sys.stderr)
            return 1
    else:
        exclude.parent.mkdir(parents=True, exist_ok=True)
        with exclude.open("a+b") as output:
            fcntl.flock(output, fcntl.LOCK_EX)
            output.seek(0)
            existing = output.read()
            if RULE not in existing.splitlines():
                if existing and not existing.endswith(b"\n"):
                    output.write(b"\n")
                output.write(RULE + b"\n")
    print(f"[OK] Local Git exclude: {exclude}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Git exclude setup failed: {error}", file=sys.stderr)
        sys.exit(1)
