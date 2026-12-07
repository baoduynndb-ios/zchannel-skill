import json
import os
from pathlib import Path
import shutil
import sys
import unittest

from test_helpers import HelperFixture, ROOT


class SetupFixture(HelperFixture):
    def setUp(self):
        super().setUp()
        self.bundle = self.base / "bundle"
        (self.bundle / "scripts").mkdir(parents=True)
        shutil.copytree(ROOT / "skills", self.bundle / "skills")
        shutil.copy2(ROOT / "scripts/setup.py", self.bundle / "scripts/setup.py")
        shutil.copy2(ROOT / "setup.sh", self.bundle / "setup.sh")
        self.home = self.base / "home"
        self.home.mkdir()
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.calls = self.base / "npx-calls.json"
        self.environment.update(
            HOME=str(self.home), CODEX_HOME=str(self.home / ".codex"),
            CLAUDE_CONFIG_DIR=str(self.home / "custom claude"),
            PATH=str(self.bin) + os.pathsep + self.environment["PATH"], NPX_CALLS=str(self.calls),
        )
        self.write_command("node", "#!/bin/sh\nprintf 'v22.20.0\\n'\n")
        self.write_command("npm", "#!/bin/sh\nexit 0\n")
        self.write_command("npx", f"#!{sys.executable}\n" + '''import json, os, pathlib, shutil, sys
args = sys.argv[1:]
pathlib.Path(os.environ['NPX_CALLS']).write_text(json.dumps(args))
source = pathlib.Path(args[args.index('add') + 1]) / 'skills'
agents = [args[index + 1] for index, value in enumerate(args) if value == '--agent']
home = pathlib.Path.home()
for agent in agents:
    if '--global' not in args:
        target = pathlib.Path.cwd() / ('.claude/skills' if agent == 'claude-code' else '.agents/skills')
    elif agent == 'claude-code':
        target = pathlib.Path(os.environ['CLAUDE_CONFIG_DIR']) / 'skills'
    elif agent == 'antigravity':
        target = home / '.gemini/config/skills'
    else:
        target = home / '.agents/skills'
    shutil.copytree(source, target, dirs_exist_ok=True)
''')

    def write_command(self, name, content):
        path = self.bin / name
        path.write_text(content)
        path.chmod(0o755)

    def seed_tools(self):
        self.seed_superpowers_cache()
        self.seed_graphify_cache()
        binary = self.cache / "codegraph/bin/codegraph"
        binary.parent.mkdir(parents=True)
        binary.write_text("#!/bin/sh\nprintf '1.6.2\\n'\n")
        binary.chmod(0o755)

    def setup(self, *arguments, **environment):
        return self.run_helper(
            [sys.executable, "-B", str(self.bundle / "scripts/setup.py"), "--repo", str(self.checkout), *arguments], **environment,
        )

    def seed_git_exclude(self):
        result = self.run_helper([
            sys.executable, '-B', str(self.bundle / 'skills/zvideo-discovery/scripts/git-exclude.py'),
            '--repo', str(self.checkout),
        ])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)


class SetupTests(SetupFixture):
    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_setup_hides_module_index(self):
        self.seed_tools()
        index = self.module / '.codegraph'
        index.mkdir()
        ignore = index / '.gitignore'
        contents = '*\n!.gitignore\n'
        ignore.write_text(contents)
        (index / 'codegraph.db').write_bytes(b'fixture index')
        result = self.setup('--tools-only')
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        status = self.run_helper(['git', 'status', '--short', '--untracked-files=all', '--', str(index)])
        self.assertEqual(status.stdout, '')
        self.assertEqual(ignore.read_text(), contents)
        self.assertFalse((self.checkout / '.gitignore').exists())
        source = self.run_helper(['git', 'check-ignore', '-q', '--', str(self.module / 'Player.swift')])
        self.assertEqual(source.returncode, 1)

    def test_check_missing_install_does_not_create_cache_or_skills(self):
        result = self.setup("--check", "--agent", "codex")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(self.cache.exists())
        self.assertFalse(self.calls.exists())
        self.assertFalse((self.home / ".agents").exists())

    def test_check_ready_install_does_not_change_files(self):
        self.seed_tools()
        self.seed_git_exclude()
        shutil.copytree(self.bundle / "skills", self.home / ".agents/skills")
        before = {str(p): (p.stat().st_mtime_ns, p.read_bytes()) for p in self.base.rglob("*") if p.is_file()}
        result = self.setup("--check", "--agent", "codex")
        after = {str(p): (p.stat().st_mtime_ns, p.read_bytes()) for p in self.base.rglob("*") if p.is_file()}
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(before, after)

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_explicit_agent_installs_only_codex_globally(self):
        self.seed_tools()
        result = self.setup("--agent", "codex")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        args = json.loads(self.calls.read_text())
        self.assertIn("skills@1.10.0", args)
        self.assertIn("--global", args)
        self.assertEqual(args[args.index("--agent") + 1], "codex")
        self.assertTrue((self.home / ".agents/skills/zvideo-discovery/scripts/repo-root.sh").is_file())
        self.assertFalse((self.home / "custom claude/skills").exists())
        self.assertFalse((self.home / ".gemini/config/skills").exists())

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_default_installs_all_three_agents_globally(self):
        self.seed_tools()
        result = self.setup()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        args = json.loads(self.calls.read_text())
        agents = [args[index + 1] for index, value in enumerate(args) if value == "--agent"]
        self.assertEqual(agents, ["codex", "claude-code", "antigravity"])
        self.assertTrue((self.home / ".agents/skills/zvideo-discovery/SKILL.md").is_file())
        self.assertTrue((self.home / "custom claude/skills/zvideo-discovery/SKILL.md").is_file())
        self.assertTrue((self.home / ".gemini/config/skills/zvideo-discovery/SKILL.md").is_file())
        for root in (self.home / '.agents/skills', self.home / 'custom claude/skills', self.home / '.gemini/config/skills'):
            self.assertTrue((root / 'zvideo-graphify/scripts/graphify.py').is_file())

    def test_check_requires_valid_graphify_runtime(self):
        self.seed_tools()
        self.seed_git_exclude()
        shutil.copytree(self.bundle / 'skills', self.home / '.agents/skills')
        manifest = self.cache / 'graphify/versions/0.9.127/installed.json'
        manifest.write_text('{}')
        before = manifest.read_bytes()
        result = self.setup('--check', '--agent', 'codex')
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
        self.assertIn('[FAIL] Graphify', result.stdout)
        self.assertEqual(manifest.read_bytes(), before)
        self.assertFalse(self.calls.exists())

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_project_install_for_all_agents_can_be_checked(self):
        self.seed_tools()
        arguments = ("--project", "--agent", "codex", "--agent", "claude-code", "--agent", "antigravity")
        result = self.setup(*arguments)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertFalse(any(self.home.rglob("SKILL.md")))
        self.assertTrue((self.checkout / ".claude/skills/zvideo-technical-planning/references/memory.md").is_file())
        check = self.setup(*arguments, "--check")
        self.assertEqual(check.returncode, 0, check.stderr + check.stdout)

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_global_install_uses_antigravity_and_custom_claude_directories(self):
        self.seed_tools()
        args = ("--agent", "claude-code", "--agent", "antigravity")
        result = self.setup(*args)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertTrue((self.home / "custom claude/skills/zvideo-implementation/SKILL.md").is_file())
        self.assertTrue((self.home / ".gemini/config/skills/zvideo-implementation/SKILL.md").is_file())
        self.assertEqual(self.setup(*args, "--check").returncode, 0)

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_tools_only_never_calls_npx(self):
        self.seed_tools()
        result = self.setup("--tools-only")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertFalse(self.calls.exists())
        self.assertFalse((self.home / ".agents").exists())

    def test_old_node_stops_before_installing_anything(self):
        self.write_command("node", "#!/bin/sh\nprintf 'v22.19.0\\n'\n")
        result = self.setup()
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
        self.assertFalse(self.calls.exists())
        self.assertFalse(self.cache.exists())

    def test_cache_inside_checkout_is_rejected_before_install(self):
        result = self.setup("--cache-dir", str(self.checkout / "cache"))
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
        self.assertFalse((self.checkout / "cache").exists())
        self.assertFalse(self.calls.exists())

    def test_non_checkout_is_rejected_before_install(self):
        result = self.setup("--repo", str(self.base))
        self.assertEqual(result.returncode, 1)
        self.assertFalse(self.calls.exists())
        self.assertFalse(self.cache.exists())

    def test_check_fails_for_wrong_codegraph_version_without_repairing_it(self):
        self.seed_tools()
        binary = self.cache / "codegraph/bin/codegraph"
        binary.write_text("#!/bin/sh\nprintf '0.0.0\\n'\n")
        result = self.setup("--check", "--tools-only")
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
        self.assertIn("0.0.0", binary.read_text())
        self.assertFalse(self.calls.exists())

    def test_check_fails_for_tampered_superpowers_cache(self):
        self.seed_tools()
        workflow = next((self.cache / "superpowers/versions").glob("*/skills/writing-plans/SKILL.md"))
        workflow.write_text("changed\n")
        result = self.setup("--check", "--tools-only")
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
        self.assertFalse(self.calls.exists())

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_failed_skill_install_is_reported(self):
        self.seed_tools()
        self.write_command("npx", "#!/bin/sh\nexit 7\n")
        result = self.setup()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Skill installation failed", result.stderr)

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_successful_cli_without_resources_does_not_pass_verification(self):
        self.seed_tools()
        self.write_command("npx", "#!/bin/sh\nexit 0\n")
        result = self.setup()
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)


if __name__ == "__main__":
    unittest.main()
