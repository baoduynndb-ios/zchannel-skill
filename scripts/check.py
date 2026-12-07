#!/usr/bin/env python3

from pathlib import Path
import re
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    skills = root / "skills"
    names = {"zvideo-discovery", "zvideo-implementation", "zvideo-technical-planning", "zvideo-graphify"}
    found = {path.parent.name for path in skills.glob("*/SKILL.md")}
    if found != names:
        raise RuntimeError(f"Unexpected skill set: {sorted(found)}")
    for path in sorted(root.rglob("*")):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.is_symlink():
            raise RuntimeError(f"Distribution contains a symlink: {path}")
        if path.suffix == ".py":
            compile(path.read_text(), str(path), "exec")
        elif path.suffix == ".sh":
            subprocess.run(["sh", "-n", str(path)], check=True)
        elif path.suffix == ".md":
            for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text()):
                if "://" in link or link.startswith("#"):
                    continue
                destination = (path.parent / link.split("#", 1)[0]).resolve()
                if not destination.is_relative_to(root) or not destination.exists():
                    raise RuntimeError(f"Broken local link in {path}: {link}")
    subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=root, check=True,
    )
    print("Validated 4 skills, bundled syntax, local links and helper behavior.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Check failed: {error}", file=sys.stderr)
        sys.exit(1)
