#!/usr/bin/env python3
"""Manage pinned Graphify and module-scoped, local-only ZChannel graphs."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


VERSION = "0.9.127"
WHEEL_SHA256 = "47db9ff91dabcca9b119019629b6e8644b425a405af3e2a6b73a8d00fba30ef1"
WHEEL = "https://files.pythonhosted.org/packages/e7/4f/7a339fc6a41dc09b83c256ecdf753af11698cc96ded461e50122caeb86be/graphifyy-0.9.127-py3-none-any.whl"
MODULES = (
    "ZChannel", "ZChannelCommon", "ZChannelDomain", "ZChannelFeatures",
    "ZChannelVideoPlayer", "ZChannelDesignSystem", "ZChannelExternal",
    "ZChannelExternalApi", "ZChannelObjC",
)
PYTHON_PROBE = "import sys; sys.exit(not ((3, 11, 5) <= sys.version_info[:3] < (3, 15)))"
RUNTIME_PROBE = (
    "from importlib.metadata import version; "
    "import graphify.cli, networkx, tree_sitter_swift, tree_sitter_objc; "
    "print(version('graphifyy'))"
)
DISPATCH = "import sys; from graphify.cli import dispatch_command; dispatch_command(sys.argv[1])"


def run(command, **kwargs):
    return subprocess.run(command, check=True, timeout=900, **kwargs)


def repository_root():
    configured = os.environ.get("ZVIDEO_REPO_ROOT")
    if configured:
        root = Path(configured).expanduser()
        if not root.is_absolute():
            raise RuntimeError("ZVIDEO_REPO_ROOT must be absolute")
    else:
        root = Path(run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip())
    root = root.resolve()
    if not (root / "ZBuck.sh").is_file() or not (root / "modules/ZChannel/ZMODULE").is_file():
        raise RuntimeError("Target is not a ZaloApp checkout")
    return root


def cache_root(repository):
    configured = os.environ.get("ZVIDEO_AGENT_CACHE_DIR")
    if configured:
        root = Path(configured).expanduser()
    elif os.environ.get("XDG_CACHE_HOME"):
        root = Path(os.environ["XDG_CACHE_HOME"]).expanduser() / "zvideo-agent-tools"
    elif sys.platform == "darwin":
        root = Path.home() / "Library/Caches/ZVideoAgentTools"
    else:
        root = Path.home() / ".cache/zvideo-agent-tools"
    if not root.is_absolute():
        raise RuntimeError("Tool cache must be absolute")
    root = root.resolve()
    if root.is_relative_to(repository):
        raise RuntimeError("Tool cache must be outside the repository")
    result = root / "graphify"
    if result.resolve().is_relative_to(repository):
        raise RuntimeError("Graphify cache must be outside the repository")
    return result


def supported_python(candidate):
    try:
        return subprocess.run(
            [str(candidate), "-I", "-B", "-c", PYTHON_PROBE], capture_output=True, timeout=15,
        ).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def find_python():
    configured = os.environ.get("ZVIDEO_GRAPHIFY_PYTHON")
    if configured:
        if not supported_python(configured):
            raise RuntimeError("ZVIDEO_GRAPHIFY_PYTHON must run Python 3.11.5–3.14")
        return configured
    candidates = [sys.executable]
    for name in ("python3", "python3.12", "python3.13", "python3.14", "python3.11"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    for prefix in ("/opt/homebrew", "/usr/local"):
        for version in ("3.12", "3.13", "3.14", "3.11"):
            candidates.extend((f"{prefix}/bin/python{version}", f"{prefix}/opt/python@{version}/bin/python{version}"))
    return next((candidate for candidate in dict.fromkeys(candidates) if supported_python(candidate)), None)


def install_python():
    bootstrap = Path(__file__).resolve().parents[2] / "zvideo-discovery/scripts/bootstrap.sh"
    if not bootstrap.is_file():
        raise RuntimeError("Install zvideo-discovery alongside zvideo-graphify for automatic Python setup")
    result = run(
        ["/bin/sh", "-eu", "-c", '. "$1"; zchannel_install_graphify_python', "graphify-bootstrap", str(bootstrap)],
        capture_output=False, stdout=subprocess.PIPE, text=True,
    )
    candidate = result.stdout.strip()
    if not supported_python(candidate):
        raise RuntimeError("Python setup did not produce Python 3.11.5–3.14")
    return candidate


def runtime_python(cache):
    return cache / "versions" / VERSION / "bin/python"


def verify(cache):
    runtime = runtime_python(cache)
    manifest = json.loads((runtime.parent.parent / "installed.json").read_text())
    if manifest != {"package": "graphifyy", "version": VERSION, "wheel_sha256": WHEEL_SHA256}:
        raise RuntimeError("Graphify manifest differs from the pinned release")
    if not supported_python(runtime):
        raise RuntimeError("Graphify runtime requires Python 3.11.5–3.14")
    result = run([str(runtime), "-I", "-B", "-c", RUNTIME_PROBE], capture_output=True, text=True)
    if result.stdout.strip() != VERSION:
        raise RuntimeError("Graphify package version differs from the pinned release")
    return runtime


def ensure(cache):
    cache.mkdir(parents=True, exist_ok=True)
    with (cache / "install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            return verify(cache)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            pass
        python = find_python() or install_python()
        runtime = runtime_python(cache).parent.parent
        if runtime.exists():
            shutil.rmtree(runtime)
        run([python, "-I", "-B", "-m", "venv", str(runtime)])
        interpreter = str(runtime / "bin/python")
        run([
            interpreter, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check",
            "install", f"{WHEEL}#sha256={WHEEL_SHA256}",
        ])
        run([interpreter, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check", "check"])
        (runtime / "installed.json").write_text(json.dumps({
            "package": "graphifyy", "version": VERSION, "wheel_sha256": WHEEL_SHA256,
        }) + "\n")
        return verify(cache)


def module_path(repository, name):
    path = repository / "modules" / name
    if name not in MODULES or not path.is_dir() or path.resolve() != path:
        raise RuntimeError("Select an existing ZChannel family module without symlink redirection")
    return path


def graph_directory(cache, repository, name):
    checkout_id = hashlib.sha256(str(repository).encode()).hexdigest()[:20]
    path = cache / "graphs" / VERSION / checkout_id / name / "graphify-out"
    if not path.resolve().is_relative_to(cache.resolve()):
        raise RuntimeError("Graph output leaves the Graphify cache")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("ensure", "check"):
        commands.add_parser(command)
    for command in ("build", "location", "query", "explain", "path"):
        sub = commands.add_parser(command)
        sub.add_argument("module", choices=MODULES)
        if command == "build":
            sub.add_argument("--force", action="store_true")
        elif command in ("query", "explain"):
            sub.add_argument("text")
        elif command == "path":
            sub.add_argument("source")
            sub.add_argument("target")
        if command == "query":
            sub.add_argument("--budget", type=int, default=3000, choices=range(1, 20001), metavar="1..20000")
            sub.add_argument("--dfs", action="store_true")
    args = parser.parse_args()
    repository = repository_root()
    cache = cache_root(repository)
    if args.command in ("ensure", "check"):
        python = ensure(cache) if args.command == "ensure" else verify(cache)
        print(f"Graphify {VERSION}: {python}")
        return
    module = module_path(repository, args.module)
    output = graph_directory(cache, repository, args.module)
    graph = output / "graph.json"
    if args.command == "location":
        print(json.dumps({"graph": str(graph), "html": str(output / "graph.html"), "report": str(output / "GRAPH_REPORT.md")}, indent=2))
        return
    if args.command != "build" and not graph.is_file():
        raise RuntimeError(f"Missing graph; run build {args.module} first")
    python = ensure(cache) if args.command == "build" else verify(cache)
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GRAPHIFY_")}
    environment.update(GRAPHIFY_OUT="graphify-out", PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    if args.command == "build":
        arguments = ["extract", str(module), "--out", str(output.parent), "--code-only", "--no-dedup", "--max-workers", "2"]
        for pattern in (".codegraph", "Generated", "buck-out", ".build", "*.generated.*"):
            arguments.extend(("--exclude", pattern))
        if args.force:
            arguments.append("--force")
    else:
        arguments = [args.command]
        arguments.extend([args.source, args.target] if args.command == "path" else [args.text])
        arguments.extend(("--graph", str(graph)))
        if args.command == "query":
            arguments.extend(("--budget", str(args.budget)))
            if args.dfs:
                arguments.append("--dfs")
    output.parent.mkdir(parents=True, exist_ok=True)
    with (output.parent / "graph.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        run([str(python), "-I", "-B", "-c", DISPATCH, *arguments], cwd=module, env=environment)
        if args.command == "build":
            run([
                str(python), "-I", "-B", "-c", DISPATCH,
                "cluster-only", str(module), "--graph", str(graph), "--no-label",
            ], cwd=module, env=environment)
    if args.command == "build":
        if not graph.is_file():
            raise RuntimeError("Graphify did not produce graph.json")
        print(f"Graph: {graph}\nReport: {output / 'GRAPH_REPORT.md'}")
        html = output / "graph.html"
        print(f"HTML: {html}" if html.is_file() else "HTML was not generated; inspect the Graphify output above.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Graphify: {error}", file=sys.stderr)
        sys.exit(1)
