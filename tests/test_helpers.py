import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
REVISION = "2ce8aa15d05bd57213e6f746f953aafb7ded7a8b"
WORKFLOWS = (
    "using-superpowers", "brainstorming", "writing-plans", "executing-plans",
    "systematic-debugging", "test-driven-development", "verification-before-completion",
    "receiving-code-review",
)


class HelperFixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="zchannel skill test ")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.checkout = self.base / "app checkout"
        self.module = self.checkout / "modules/ZChannelVideoPlayer"
        self.module.mkdir(parents=True)
        (self.checkout / "modules/ZChannel").mkdir()
        (self.checkout / "modules/ZChannel/ZMODULE").write_text("name: ZChannel\n")
        (self.checkout / "ZBuck.sh").write_text("#!/bin/sh\n")
        (self.module / "Player.swift").write_text("struct PortablePlayer {}\n")
        subprocess.run(["git", "init", "--quiet", str(self.checkout)], check=True)
        self.installed = self.base / "installed skills"
        shutil.copytree(ROOT / "skills", self.installed)
        self.zrg = self.installed / "zvideo-discovery/scripts/zrg.sh"
        self.graph = self.installed / "zvideo-discovery/scripts/codegraph.sh"
        self.superpowers = self.installed / "zvideo-implementation/scripts/superpowers.py"
        self.cache = self.base / "tool cache"
        self.environment = {
            key: value for key, value in os.environ.items()
            if not key.startswith(("ZVIDEO_", "ZCHANNEL_", "CODEGRAPH_", "GRAPHIFY_", "GIT_"))
        }
        self.environment.update(ZVIDEO_AGENT_CACHE_DIR=str(self.cache), PYTHONDONTWRITEBYTECODE="1")

    def run_helper(self, command, cwd=None, **environment):
        return subprocess.run(
            command, cwd=cwd or self.module, env={**self.environment, **environment},
            capture_output=True, text=True, timeout=10,
        )

    def seed_superpowers_cache(self):
        runtime = self.cache / "superpowers/versions" / REVISION
        runtime.mkdir(parents=True)
        files = {"LICENSE": "fixture license\n"}
        files.update({f"skills/{name}/SKILL.md": f"# Fixture {name}\n" for name in WORKFLOWS})
        for name, content in files.items():
            path = runtime / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        manifest = {
            "source": "https://github.com/obra/superpowers", "version": "7.0.1",
            "revision": REVISION, "skills": list(WORKFLOWS),
            "files": {name: hashlib.sha256((runtime / name).read_bytes()).hexdigest() for name in files},
        }
        (runtime / "installed.json").write_text(json.dumps(manifest))
        return runtime

    def seed_graphify_cache(self):
        runtime = self.cache / 'graphify/versions/0.9.127'
        (runtime / 'bin').mkdir(parents=True)
        python = runtime / 'bin/python'
        python.write_text(f'#!{sys.executable}\n' + '''import json, os, pathlib, sys
code = sys.argv[sys.argv.index('-c') + 1]
if "version('graphifyy')" in code:
    print('0.9.127')
elif 'dispatch_command(sys.argv[1])' in code:
    args = sys.argv[sys.argv.index('-c') + 2:]
    log = os.environ.get('ZVIDEO_GRAPHIFY_TEST_LOG')
    if log:
        path = pathlib.Path(log)
        calls = json.loads(path.read_text()) if path.exists() else []
        calls.append({'args': args, 'cwd': os.getcwd(), 'env': dict(os.environ)})
        path.write_text(json.dumps(calls))
    if args[0] == 'extract':
        out = pathlib.Path(args[args.index('--out') + 1]) / 'graphify-out'
        out.mkdir(parents=True, exist_ok=True)
        (out / 'graph.json').write_text('{"nodes":[],"links":[]}')
    elif args[0] == 'cluster-only':
        out = pathlib.Path(args[args.index('--graph') + 1]).parent
        (out / 'graph.html').write_text('<html>fixture</html>')
        (out / 'GRAPH_REPORT.md').write_text('# Fixture report')
''')
        python.chmod(0o755)
        (runtime / 'installed.json').write_text(json.dumps({
            'package': 'graphifyy', 'version': '0.9.127',
            'wheel_sha256': '47db9ff91dabcca9b119019629b6e8644b425a405af3e2a6b73a8d00fba30ef1',
        }))
        return runtime


class RelocatedHelpers(HelperFixture):
    def test_search_uses_callers_checkout_after_relocation(self):
        result = self.run_helper([str(self.zrg), "PortablePlayer", "modules/ZChannelVideoPlayer"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("modules/ZChannelVideoPlayer/Player.swift:1:", result.stdout)

    def test_search_accepts_explicit_checkout_from_outside_git(self):
        result = self.run_helper(
            [str(self.zrg), "PortablePlayer", "modules/ZChannelVideoPlayer/Player.swift"],
            cwd=self.base, ZVIDEO_REPO_ROOT=str(self.checkout),
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_search_refuses_non_family_module(self):
        result = self.run_helper([str(self.zrg), "Player", "modules/UXKit"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("unsupported ZChannel family module", result.stderr)

    def test_search_refuses_path_traversal(self):
        result = self.run_helper([str(self.zrg), "Player", "modules/ZChannelVideoPlayer/../.."])
        self.assertEqual(result.returncode, 2)
        self.assertIn("resolves outside", result.stderr)

    def test_search_refuses_symlink_parent_escape(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "Other.swift").write_text("struct PortablePlayer {}\n")
        (self.module / "escape").symlink_to(outside, target_is_directory=True)
        result = self.run_helper([str(self.zrg), "Player", "modules/ZChannelVideoPlayer/escape/Other.swift"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("resolves outside", result.stderr)

    def test_search_preserves_no_matches_status(self):
        result = self.run_helper([str(self.zrg), "UnmatchedSymbol", "modules/ZChannelVideoPlayer"])
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")

    def test_helpers_refuse_non_checkout_before_creating_cache(self):
        for command in ([str(self.graph), "ensure"], [sys.executable, str(self.superpowers), "ensure"]):
            with self.subTest(command=command):
                result = self.run_helper(command, cwd=self.base)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("inside a ZaloApp checkout", result.stderr)
                self.assertFalse(self.cache.exists())

    def test_helpers_validate_explicit_checkout(self):
        for command in ([str(self.graph), "ensure"], [sys.executable, str(self.superpowers), "ensure"]):
            with self.subTest(command=command):
                result = self.run_helper(command, ZVIDEO_REPO_ROOT=str(self.base))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("not a ZaloApp checkout", result.stderr)

    def test_helpers_refuse_relative_checkout_override(self):
        for command in ([str(self.graph), "ensure"], [sys.executable, str(self.superpowers), "ensure"]):
            with self.subTest(command=command):
                result = self.run_helper(command, ZVIDEO_REPO_ROOT=".")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("absolute checkout path", result.stderr)

    def test_helpers_refuse_cache_inside_checkout(self):
        for command in ([str(self.graph), "ensure"], [sys.executable, str(self.superpowers), "ensure"]):
            with self.subTest(command=command):
                result = self.run_helper(command, ZVIDEO_AGENT_CACHE_DIR=str(self.checkout / "cache"))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("outside the repository", result.stderr)
                self.assertFalse((self.checkout / "cache").exists())

    def test_helpers_refuse_cache_symlink_into_checkout(self):
        (self.base / "cache-link").symlink_to(self.checkout, target_is_directory=True)
        for command in ([str(self.graph), "ensure"], [sys.executable, str(self.superpowers), "ensure"]):
            with self.subTest(command=command):
                result = self.run_helper(command, ZVIDEO_AGENT_CACHE_DIR=str(self.base / "cache-link/cache"))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("outside the repository", result.stderr)

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_codegraph_sync_and_explore_target_the_callers_module(self):
        binary = self.cache / "codegraph/bin/codegraph"
        binary.parent.mkdir(parents=True)
        binary.write_text(
            f"#!{sys.executable}\n"
            "import json, os, sys\n"
            "if sys.argv[1:] == ['version']:\n"
            "    print('1.6.2')\n"
            "else:\n"
            "    with open(os.environ['GRAPH_CALLS'], 'a') as stream:\n"
            "        stream.write(json.dumps(sys.argv[1:]) + '\\n')\n"
        )
        binary.chmod(0o755)
        (self.module / ".codegraph").mkdir()
        (self.module / ".codegraph/codegraph.db").touch()
        calls = self.base / "calls.jsonl"
        result = self.run_helper(
            [str(self.graph), "explore", "ZChannelVideoPlayer", "--path=outside"], GRAPH_CALLS=str(calls),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        recorded = [json.loads(line) for line in calls.read_text().splitlines()]
        self.assertEqual(recorded, [
            ["sync", str(self.module)],
            ["explore", "--path", str(self.module), "--", "--path=outside"],
        ])

    def test_superpowers_loads_cached_bootstrap_with_relocated_adapter(self):
        self.seed_superpowers_cache()
        result = self.run_helper([sys.executable, str(self.superpowers), "load", "using-superpowers"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("# Superpowers for Vertical/ZVideo", result.stdout)
        self.assertIn("# Fixture using-superpowers", result.stdout)

    def test_superpowers_loads_from_explicit_checkout(self):
        self.seed_superpowers_cache()
        result = self.run_helper(
            [sys.executable, str(self.superpowers), "load", "writing-plans"],
            cwd=self.base, ZVIDEO_REPO_ROOT=str(self.checkout),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(self.installed / "zvideo-implementation/references/superpowers-zvideo.md"), result.stdout)

    def test_superpowers_rejects_modified_cache(self):
        runtime = self.seed_superpowers_cache()
        (runtime / "skills/writing-plans/SKILL.md").write_text("changed\n")
        result = self.run_helper([sys.executable, str(self.superpowers), "load", "writing-plans"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("changed or is missing", result.stderr)


if __name__ == "__main__":
    unittest.main()
