from pathlib import Path
import subprocess
import sys
import unittest

from test_helpers import HelperFixture


class GitExcludeTests(HelperFixture):
    def invoke(self, *arguments, repository=None):
        return self.run_helper([
            sys.executable, '-B', str(self.installed / 'zvideo-discovery/scripts/git-exclude.py'),
            '--repo', str(repository or self.checkout), *arguments,
        ])

    def exclude_path(self, repository=None):
        repository = repository or self.checkout
        result = self.run_helper(['git', 'rev-parse', '--git-path', 'info/exclude'], cwd=repository)
        self.assertEqual(result.returncode, 0, result.stderr)
        path = Path(result.stdout.strip())
        return path if path.is_absolute() else repository / path

    def test_preserves_rules_and_missing_final_newline_without_duplicates(self):
        exclude = self.exclude_path()
        original = b'# personal rules\n*.cache\n!keep.cache'
        exclude.write_bytes(original)
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = original + b'\n/modules/ZChannel*/.codegraph/\n'
        self.assertEqual(exclude.read_bytes(), expected)
        modified = exclude.stat().st_mtime_ns
        again = self.invoke()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(exclude.read_bytes(), expected)
        self.assertEqual(exclude.stat().st_mtime_ns, modified)

    def test_check_does_not_create_or_modify_exclude(self):
        exclude = self.exclude_path()
        exclude.unlink(missing_ok=True)
        missing = self.invoke('--check')
        self.assertEqual(missing.returncode, 1)
        self.assertFalse(exclude.exists())
        self.assertEqual(self.invoke().returncode, 0)
        before = (exclude.read_bytes(), exclude.stat().st_mtime_ns)
        ready = self.invoke('--check')
        self.assertEqual(ready.returncode, 0, ready.stderr)
        self.assertEqual((exclude.read_bytes(), exclude.stat().st_mtime_ns), before)

    def test_future_indexes_in_all_family_modules_are_ignored(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        modules = (
            'ZChannel', 'ZChannelCommon', 'ZChannelDomain', 'ZChannelFeatures',
            'ZChannelVideoPlayer', 'ZChannelDesignSystem', 'ZChannelExternal',
            'ZChannelExternalApi', 'ZChannelObjC',
        )
        for module in modules:
            with self.subTest(module=module):
                index = self.checkout / 'modules' / module / '.codegraph'
                index.mkdir(parents=True)
                (index / '.gitignore').write_text('*\n!.gitignore\n')
                (index / 'codegraph.db').write_bytes(b'fixture index')
                status = self.run_helper(['git', 'status', '--short', '--untracked-files=all', '--', str(index)])
                self.assertEqual(status.returncode, 0, status.stderr)
                self.assertEqual(status.stdout, '')
        self.assertFalse((self.checkout / '.gitignore').exists())
        source = self.run_helper(['git', 'check-ignore', '-q', '--', str(self.module / 'Player.swift')])
        self.assertEqual(source.returncode, 1)

    def test_linked_worktree_uses_the_git_resolved_exclude_path(self):
        def git(*arguments, content=None):
            return subprocess.run(
                ['git', *arguments], cwd=self.checkout, env=self.environment,
                input=content, capture_output=True, text=True, check=True, timeout=15,
            ).stdout.strip()

        tree = git('mktree', content='')
        commit = git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                     'commit-tree', tree, content='fixture\n')
        worktree = self.base / 'linked checkout'
        git('-c', 'core.hooksPath=/dev/null', 'worktree', 'add', '--quiet', '--detach', str(worktree), commit)
        self.assertTrue((worktree / '.git').is_file())
        result = self.invoke(repository=worktree)
        self.assertEqual(result.returncode, 0, result.stderr)
        exclude = self.exclude_path(worktree)
        self.assertIn(b'/modules/ZChannel*/.codegraph/', exclude.read_bytes().splitlines())
        index = worktree / 'modules/ZChannelExternal/.codegraph'
        index.mkdir(parents=True)
        (index / '.gitignore').write_text('*\n!.gitignore\n')
        status = self.run_helper(['git', 'status', '--short', '--untracked-files=all', '--', str(index)], cwd=worktree)
        self.assertEqual(status.stdout, '')

    def test_concurrent_setups_append_the_rule_once(self):
        command = [sys.executable, '-B', str(self.installed / 'zvideo-discovery/scripts/git-exclude.py'),
                   '--repo', str(self.checkout)]
        processes = [subprocess.Popen(command, cwd=self.module, env=self.environment,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(2)]
        for process in processes:
            output, error = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 0, error + output)
        self.assertEqual(self.exclude_path().read_bytes().splitlines().count(b'/modules/ZChannel*/.codegraph/'), 1)

    def test_non_git_directory_is_rejected_without_creating_metadata(self):
        result = self.invoke(repository=self.base)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.base / '.git').exists())


if __name__ == '__main__':
    unittest.main()
