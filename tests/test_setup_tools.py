from pathlib import Path
import shutil
import unittest

from test_setup import SetupFixture


class InstalledToolSetupTests(SetupFixture):
    def setup_tools(self, *arguments, **environment):
        return self.run_helper(
            [str(self.installed / "zvideo-discovery/scripts/setup-tools.sh"), *arguments], **environment,
        )

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_installed_helper_hides_module_index(self):
        self.seed_tools()
        index = self.module / '.codegraph'
        index.mkdir()
        (index / '.gitignore').write_text('*\n!.gitignore\n')
        result = self.setup_tools()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        status = self.run_helper(['git', 'status', '--short', '--untracked-files=all', '--', str(index)])
        self.assertEqual(status.stdout, '')
        self.assertFalse((self.checkout / '.gitignore').exists())

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_installed_helper_prepares_all_tools_without_reinstalling_skills(self):
        self.seed_tools()
        result = self.setup_tools()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn('CodeGraph, Superpowers and Graphify are ready.', result.stdout)
        self.assertFalse(self.calls.exists())
        self.assertFalse((self.checkout / 'modules/ZChannel/.codegraph').exists())

    def test_check_missing_tools_does_not_create_cache(self):
        result = self.setup_tools('--check')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.cache.exists())
        self.assertFalse(self.calls.exists())

    def test_missing_companion_fails_before_changing_cache(self):
        shutil.rmtree(self.installed / 'zvideo-implementation')
        result = self.setup_tools()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Missing zvideo-implementation', result.stderr)
        self.assertFalse(self.cache.exists())

    def test_missing_graphify_companion_fails_before_changing_cache(self):
        shutil.rmtree(self.installed / 'zvideo-graphify')
        result = self.setup_tools()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Missing zvideo-graphify', result.stderr)
        self.assertFalse(self.cache.exists())

    def test_failed_codegraph_setup_does_not_report_success(self):
        helper = self.installed / 'zvideo-discovery/scripts/codegraph.sh'
        helper.write_text('#!/bin/sh\nexit 7\n')
        result = self.setup_tools()
        self.assertEqual(result.returncode, 7)
        self.assertNotIn('CodeGraph, Superpowers and Graphify are ready.', result.stdout)
        self.assertFalse(self.cache.exists())

    def test_explicit_cache_directory_is_used_by_all_tools(self):
        self.seed_tools()
        self.seed_git_exclude()
        selected = self.base / 'alternate cache'
        self.cache.rename(selected)
        result = self.setup_tools('--check', '--cache-dir', str(selected))
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn(str(selected), result.stdout)
        self.assertFalse(self.cache.exists())

    def test_help_does_not_create_cache(self):
        result = self.setup_tools('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.cache.exists())

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_invocation_through_agent_symlink_finds_real_companion(self):
        self.seed_tools()
        directory = self.home / '.claude/skills'
        directory.mkdir(parents=True)
        (directory / 'zvideo-discovery').symlink_to(self.installed / 'zvideo-discovery', target_is_directory=True)
        result = self.run_helper([str(directory / 'zvideo-discovery/scripts/setup-tools.sh')])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    @unittest.skipUnless(shutil.which("lockf"), "CodeGraph needs macOS lockf")
    def test_repeated_setup_preserves_existing_pinned_workflows(self):
        self.seed_tools()
        manifest = next((self.cache / 'superpowers/versions').glob('*/installed.json'))
        before = manifest.read_bytes()
        for _ in range(2):
            result = self.setup_tools()
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(before, manifest.read_bytes())
        self.assertFalse(self.calls.exists())


if __name__ == '__main__':
    unittest.main()
