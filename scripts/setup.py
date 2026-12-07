#!/usr/bin/env python3
"""Set up ZChannel skills and pinned tools, or check them without changes."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


BUNDLE = Path(__file__).resolve().parents[1]
SKILLS = ("zvideo-discovery", "zvideo-implementation", "zvideo-technical-planning", "zvideo-graphify")
AGENTS = ("codex", "claude-code", "antigravity")
SKILLS_CLI = "skills@1.10.0"


def command_path(name):
    found = shutil.which(name)
    if found:
        return found
    for directory in ("/opt/homebrew/bin", "/usr/local/bin"):
        candidate = Path(directory) / name
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def report(ok, label, detail, optional=False):
    status = "OK" if ok else "OPTIONAL" if optional else "FAIL"
    print(f"[{status}] {label}: {detail}", flush=True)
    return ok or optional


def run(command, environment, cwd, capture=False):
    return subprocess.run(
        command, env=environment, cwd=cwd, text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None, timeout=600 if not capture else 30,
    )


def checkout_path(value):
    if value:
        path = Path(value).expanduser().resolve()
    else:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False,
        )
        if result.returncode:
            raise RuntimeError("Pass --repo /absolute/path/to/ZaloApp, or run inside that checkout")
        path = Path(result.stdout.strip()).resolve()
    if not (path / "ZBuck.sh").is_file() or not (path / "modules/ZChannel/ZMODULE").is_file():
        raise RuntimeError("Target is not a ZaloApp checkout: expected ZBuck.sh and modules/ZChannel/ZMODULE")
    return path


def skill_directories(agent, project, repository):
    if project:
        return [repository / (".claude/skills" if agent == "claude-code" else ".agents/skills")]
    if agent == "claude-code":
        return [Path(os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home() / ".claude"))) / "skills"]
    if agent == "antigravity":
        return [Path.home() / ".gemini/config/skills"]
    return [Path.home() / ".agents/skills"]


def verify_skills(agents, project, repository):
    ready = True
    for agent in agents:
        for directory in skill_directories(agent, project, repository):
            for name in SKILLS:
                source = BUNDLE / "skills" / name
                target = directory / name
                different = [
                    str(path.relative_to(source)) for path in source.rglob("*")
                    if path.is_file() and (
                        not (target / path.relative_to(source)).is_file()
                        or path.read_bytes() != (target / path.relative_to(source)).read_bytes()
                    )
                ]
                good = not different
                detail = str(target) if good else f"{target}; missing/different: {', '.join(different[:3])}"
                ready = report(good, f"{agent}/{name}", detail) and ready
    return ready


def verify_tools(environment, repository):
    checks = (
        ("CodeGraph", [str(BUNDLE / "skills/zvideo-discovery/scripts/codegraph.sh"), "check"]),
        ("Superpowers", [sys.executable, "-B", str(BUNDLE / "skills/zvideo-implementation/scripts/superpowers.py"), "check"]),
        ("Graphify", [sys.executable, "-B", str(BUNDLE / "skills/zvideo-graphify/scripts/graphify.py"), "check"]),
    )
    ready = True
    for label, command in checks:
        result = run(command, environment, repository, capture=True)
        detail = result.stdout.strip() if result.returncode == 0 else result.stderr.strip()
        if label == "Superpowers" and result.returncode == 0:
            import json
            data = json.loads(result.stdout)
            detail = f"{data['version']} ({data['revision']}); {len(data['skills'])} workflows; hashes verified"
        ready = report(result.returncode == 0, label, detail) and ready
    return ready


def check_integrations(agents, project, repository):
    print("\nConditional integrations", flush=True)
    for name, purpose in (
        ("orca", "worker orchestration"), ("codex", "Luna worker"),
        ("agy", "Antigravity worker"), ("yq", "ZBuck builds/tests"),
        ("xcrun", "the iOS toolchain"),
    ):
        found = command_path(name)
        report(bool(found), name, found or f"not on PATH; needed for {purpose}", optional=True)
    for name in ("orca-cli", "zaffected", "zcommit", "zcode-review-ios", "zmr-review-ios", "zsecurity-review-ios", "zticket-assess"):
        roots = [repository / ".agents/skills", Path.home() / ".agents/skills"]
        for agent in agents:
            roots.extend(skill_directories(agent, project, repository))
        found = next((root / name / "SKILL.md" for root in roots if (root / name / "SKILL.md").is_file()), None)
        report(bool(found), name, str(found) if found else "install the companion skill when using this workflow", optional=True)
    affected = repository / "scripts/ai/affected-modules.sh"
    report(affected.is_file(), "ZBuck affected-module helper", str(affected), optional=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=os.environ.get("ZVIDEO_REPO_ROOT"), help="target ZaloApp checkout")
    parser.add_argument("--agent", action="append", choices=AGENTS, help="repeat to select agents (default: all three)")
    parser.add_argument("--project", action="store_true", help="install skills in the checkout instead of globally")
    parser.add_argument("--cache-dir", help="absolute tool cache outside the checkout")
    parser.add_argument("--check", action="store_true", help="check only; no install, download or index refresh")
    parser.add_argument("--tools-only", action="store_true", help="prepare/check all three tools without installing skills")
    arguments = parser.parse_args()
    if sys.version_info < (3, 9):
        raise RuntimeError("Python 3.9+ is required")
    agents = list(dict.fromkeys(arguments.agent or AGENTS))
    repository = checkout_path(arguments.repo)
    for name in SKILLS:
        if not (BUNDLE / "skills" / name / "SKILL.md").is_file():
            raise RuntimeError(f"Incomplete bundle: missing {name}/SKILL.md")
    environment = dict(os.environ, ZVIDEO_REPO_ROOT=str(repository), PYTHONDONTWRITEBYTECODE="1", DISABLE_TELEMETRY="1")
    if arguments.cache_dir:
        cache = Path(arguments.cache_dir).expanduser()
        if not cache.is_absolute():
            raise RuntimeError("--cache-dir must be absolute")
        environment["ZVIDEO_AGENT_CACHE_DIR"] = str(cache)
    print(f"Checkout: {repository}\nMode: {'check' if arguments.check else 'setup'}; scope: {'project' if arguments.project else 'global'}; agents: {', '.join(agents)}", flush=True)
    print("\nPrerequisites", flush=True)
    ready = report(True, "Python", sys.version.split()[0])
    names = ["git", "rg", "curl", "lockf", "tar", "gzip", "mktemp", "uname", "sed"]
    if not arguments.tools_only:
        names.extend(("node", "npm", "npx"))
    commands = {name: command_path(name) for name in names}
    for name, path in commands.items():
        ready = report(bool(path), name, path or "install this prerequisite first") and ready
    environment["PATH"] = os.pathsep.join(dict.fromkeys(
        [str(Path(path).parent) for path in commands.values() if path] + environment.get("PATH", "").split(os.pathsep)
    ))
    if commands.get("node"):
        result = run([commands["node"], "--version"], environment, repository, capture=True)
        match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\s*", result.stdout)
        version_ok = result.returncode == 0 and match is not None and tuple(map(int, match.groups())) >= (22, 20, 0)
        ready = report(version_ok, "Node version", result.stdout.strip() + "; skills@1.10.0 requires >=22.20.0") and ready
    if not ready:
        print("Install the missing prerequisites, then run this command again.", flush=True)
        return 1
    print("\nLocal Git exclude", flush=True)
    exclude_command = [sys.executable, "-B", str(BUNDLE / "skills/zvideo-discovery/scripts/git-exclude.py"), "--repo", str(repository)]
    if arguments.check:
        exclude_command.append("--check")
    exclude_ready = run(exclude_command, environment, repository).returncode == 0
    if not exclude_ready and not arguments.check:
        raise RuntimeError("Cannot register the local CodeGraph Git exclude rule")
    print("\nPinned tools", flush=True)
    if not arguments.check:
        for command in (
            [str(BUNDLE / "skills/zvideo-discovery/scripts/codegraph.sh"), "ensure"],
            [sys.executable, "-B", str(BUNDLE / "skills/zvideo-implementation/scripts/superpowers.py"), "ensure"],
            [sys.executable, "-B", str(BUNDLE / "skills/zvideo-graphify/scripts/graphify.py"), "ensure"],
        ):
            if run(command, environment, repository).returncode:
                raise RuntimeError(f"Tool setup failed: {Path(command[0]).name}; rerun after resolving the error above")
    ready = verify_tools(environment, repository) and exclude_ready
    if not arguments.tools_only:
        print("\nInstalled skills", flush=True)
        if not arguments.check and ready:
            source = os.environ.get("ZCHANNEL_SKILLS_SOURCE") or str(BUNDLE)
            command = [commands["npx"], "--yes", SKILLS_CLI, "add", source, "--skill", "*", "--yes"]
            for agent in agents:
                command.extend(("--agent", agent))
            if not arguments.project:
                command.append("--global")
            if run(command, environment, repository).returncode:
                raise RuntimeError("Skill installation failed; resolve the CLI error above and rerun")
        ready = verify_skills(agents, arguments.project, repository) and ready
    check_integrations(agents, arguments.project, repository)
    print("\nCore setup is ready." if ready else "\nCore setup is incomplete; resolve the missing/different items above.", flush=True)
    return 0 if ready else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Setup failed: {error}", file=sys.stderr)
        sys.exit(1)
