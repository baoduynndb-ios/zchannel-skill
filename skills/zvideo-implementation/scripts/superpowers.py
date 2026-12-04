#!/usr/bin/env python3
"""Install and load the module-scoped Superpowers skills."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

VERSION = "7.0.1"
REVISION = "2ce8aa15d05bd57213e6f746f953aafb7ded7a8b"
SOURCE = "https://github.com/obra/superpowers"
SKILLS = (
    "using-superpowers",
    "brainstorming",
    "writing-plans",
    "executing-plans",
    "systematic-debugging",
    "test-driven-development",
    "verification-before-completion",
    "receiving-code-review",
)


def scoped(path, root):
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        raise RuntimeError(f"Path leaves the ZChannel module: {path}")
    return resolved


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repository_root():
    configured = os.environ.get("ZVIDEO_REPO_ROOT")
    if configured:
        repository = Path(configured).expanduser()
        if not repository.is_absolute():
            raise RuntimeError("ZVIDEO_REPO_ROOT must be an absolute checkout path")
    else:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=False,
        )
        if result.returncode:
            raise RuntimeError("Run this helper inside a ZaloApp checkout, or set ZVIDEO_REPO_ROOT")
        repository = Path(result.stdout.strip())
    repository = repository.resolve()
    if not (repository / "ZBuck.sh").is_file() or not (repository / "modules/ZChannel/ZMODULE").is_file():
        raise RuntimeError("Target is not a ZaloApp checkout: expected ZBuck.sh and modules/ZChannel/ZMODULE")
    return repository


def user_cache_root(repository):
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
        raise RuntimeError("ZVideo agent cache path must be absolute")
    root = root.resolve()
    if root == repository or root.is_relative_to(repository):
        raise RuntimeError("ZVideo agent cache must be outside the repository so ZBuck cannot scan installed tools")
    return root


def download(url, destination):
    request = urllib.request.Request(url, headers={"User-Agent": "zvideo-superpowers"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                size = 0
                with destination.open("wb") as output:
                    while chunk := response.read(1024 * 1024):
                        size += len(chunk)
                        if size > 64 * 1024 * 1024:
                            raise RuntimeError("Superpowers download exceeds 64 MiB")
                        output.write(chunk)
            return
        except (urllib.error.URLError, TimeoutError):
            if attempt:
                raise
            time.sleep(1)


def install_from_archive(stage, scratch):
    archive = scratch / "source.zip"
    download(f"https://codeload.github.com/obra/superpowers/zip/{REVISION}", archive)
    with zipfile.ZipFile(archive) as source:
        roots = {item.filename.split("/")[0] for item in source.infolist()}
        if roots != {f"superpowers-{REVISION}"}:
            raise RuntimeError("Unexpected Superpowers archive root")
        for item in source.infolist():
            parts = PurePosixPath(item.filename).parts
            if ".." in parts or PurePosixPath(item.filename).is_absolute():
                raise RuntimeError("Unsafe path in Superpowers archive")
            relative = PurePosixPath(*parts[1:])
            selected = str(relative) == "LICENSE" or (
                len(relative.parts) >= 2
                and relative.parts[0] == "skills"
                and relative.parts[1] in SKILLS
            )
            if not selected:
                continue
            if stat.S_ISLNK(item.external_attr >> 16):
                raise RuntimeError("Symlinks are not supported in the skill archive")
            target = stage.joinpath(*relative.parts)
            scoped(target, stage.resolve())
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with source.open(item) as content, target.open("wb") as output:
                    shutil.copyfileobj(content, output)
                target.chmod(0o755 if item.external_attr >> 16 & 0o111 else 0o644)


def install(stage, scratch):
    codex_dir = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    installer = codex_dir / "skills/.system/skill-installer/scripts/install-skill-from-github.py"
    method = "github-archive"
    if installer.is_file():
        environment = dict(os.environ, TMPDIR=str(scratch), PYTHONDONTWRITEBYTECODE="1")
        command = [
            sys.executable, "-B", str(installer), "--repo", "obra/superpowers",
            "--ref", REVISION, "--dest", str(stage / "skills"),
            "--method", "download", "--path",
            *(f"skills/{name}" for name in SKILLS),
        ]
        result = subprocess.run(command, env=environment, capture_output=True, text=True, timeout=120)
        if result.returncode:
            raise RuntimeError(f"Skill Installer failed: {result.stderr.strip()}")
        download(f"https://raw.githubusercontent.com/obra/superpowers/{REVISION}/LICENSE", stage / "LICENSE")
        method = "codex-skill-installer"
    else:
        install_from_archive(stage, scratch)

    for name in SKILLS:
        if not (stage / "skills" / name / "SKILL.md").is_file():
            raise RuntimeError(f"Missing upstream skill: {name}")
    files = {}
    for path in sorted(stage.rglob("*")):
        if path.is_symlink():
            raise RuntimeError(f"Unexpected symlink in installed skills: {path}")
        if path.is_file():
            files[str(path.relative_to(stage))] = digest(path)
    manifest = {
        "source": SOURCE, "version": VERSION, "revision": REVISION,
        "installer": method, "skills": list(SKILLS), "files": files,
    }
    (stage / "installed.json").write_text(json.dumps(manifest, indent=2) + "\n")


def verify(root):
    manifest = json.loads((root / "installed.json").read_text())
    if (manifest.get("source"), manifest.get("version"), manifest.get("revision")) != (SOURCE, VERSION, REVISION):
        raise RuntimeError("Installed Superpowers revision does not match the pinned source")
    if manifest.get("skills") != list(SKILLS):
        raise RuntimeError("Installed Superpowers skill selection differs from the ZVideo integration")
    files = manifest.get("files", {})
    expected = {"LICENSE", *(f"skills/{name}/SKILL.md" for name in SKILLS)}
    if not expected.issubset(files):
        raise RuntimeError("Incomplete Superpowers installation manifest")
    for relative, checksum in files.items():
        path = root / relative
        scoped(path, root.resolve())
        if not path.is_file() or path.is_symlink() or digest(path) != checksum:
            raise RuntimeError(f"Cached Superpowers file changed or is missing: {path}")


def installation_paths(repository):
    cache_root = user_cache_root(repository)
    runtime = scoped(cache_root / "superpowers", cache_root)
    root = scoped(runtime / "versions" / REVISION, cache_root)
    return cache_root, runtime, root


def ensure(repository):
    cache_root, runtime, root = installation_paths(repository)
    runtime.mkdir(parents=True, exist_ok=True)
    scratch_root = scoped(runtime / "tmp", cache_root)
    scratch_root.mkdir(exist_ok=True)
    import fcntl
    with (runtime / "install.lock").open("a") as lock:
        deadline = time.monotonic() + 30
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise RuntimeError("Superpowers installation is in progress; retry after it finishes")
                time.sleep(0.2)
        installed_now = not root.exists()
        if installed_now:
            with tempfile.TemporaryDirectory(prefix="install-", dir=scratch_root) as temporary:
                scratch = Path(temporary)
                stage = scratch / "package"
                stage.mkdir()
                install(stage, scratch)
                verify(stage)
                root.parent.mkdir(exist_ok=True)
                stage.rename(root)
        else:
            verify(root)
    return root, installed_now


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ensure")
    commands.add_parser("check")
    commands.add_parser("list")
    load = commands.add_parser("load")
    load.add_argument("skill", choices=SKILLS)
    arguments = parser.parse_args()
    script = Path(__file__).resolve()
    adapter = script.parent.parent / "references/superpowers-zvideo.md"
    repository = repository_root()
    if arguments.command == "check":
        _, _, root = installation_paths(repository)
        verify(root)
        installed_now = False
    else:
        root, installed_now = ensure(repository)
    if arguments.command == "load":
        skill_file = root / "skills" / arguments.skill / "SKILL.md"
        print(f"Superpowers {VERSION}, revision {REVISION}\nSource file: {skill_file}\n")
        if arguments.skill == "using-superpowers":
            print(adapter.read_text())
        else:
            print(f"Apply the user's ZVideo constraints from {adapter} before the upstream workflow.\n")
        print(skill_file.read_text())
    else:
        print(json.dumps({
            "source": SOURCE, "version": VERSION, "revision": REVISION,
            "root": str(root), "adapter": str(adapter),
            "installed_now": installed_now, "skills": list(SKILLS),
        }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        print(f"Superpowers: {error}", file=sys.stderr)
        sys.exit(1)
