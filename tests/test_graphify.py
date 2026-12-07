import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest import mock
import unittest

from test_helpers import HelperFixture, ROOT


spec = importlib.util.spec_from_file_location('graphify_helper', ROOT / 'skills/zvideo-graphify/scripts/graphify.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class GraphifyTests(HelperFixture):
    def graphify(self, *args, **environment):
        return self.run_helper([
            sys.executable, '-B', str(self.installed / 'zvideo-graphify/scripts/graphify.py'), *args,
        ], **environment)

    def graph_location(self):
        result = self.graphify('location', 'ZChannelVideoPlayer')
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_check_missing_is_read_only(self):
        before = {str(p): p.read_bytes() for p in self.base.rglob('*') if p.is_file()}
        result = self.graphify('check')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, {str(p): p.read_bytes() for p in self.base.rglob('*') if p.is_file()})
        self.assertFalse(self.cache.exists())

    def test_existing_runtime_is_reused_and_check_is_read_only(self):
        self.seed_graphify_cache()
        before = {str(p): (p.stat().st_mtime_ns, p.read_bytes()) for p in self.cache.rglob('*') if p.is_file()}
        result = self.graphify('check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Graphify 0.9.127', result.stdout)
        self.assertEqual(before, {str(p): (p.stat().st_mtime_ns, p.read_bytes()) for p in self.cache.rglob('*') if p.is_file()})
        result = self.graphify('ensure')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, {str(p): (p.stat().st_mtime_ns, p.read_bytes()) for p in self.cache.rglob('*') if p.is_file() and p.name != 'install.lock'})

    def test_wrong_package_manifest_is_rejected(self):
        runtime = self.seed_graphify_cache()
        (runtime / 'installed.json').write_text('{"version":"0.1"}')
        result = self.graphify('check')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('manifest', result.stderr)

    def test_build_is_local_scoped_and_keeps_repo_and_agent_configs_unchanged(self):
        self.seed_graphify_cache()
        log = self.base / 'calls.json'
        before = {str(p): p.read_bytes() for p in self.checkout.rglob('*') if p.is_file()}
        result = self.graphify(
            'build', 'ZChannelVideoPlayer', '--force', ZVIDEO_GRAPHIFY_TEST_LOG=str(log),
            GRAPHIFY_OUT=str(self.checkout / 'bad-output'), GRAPHIFY_FORCE='1', GRAPHIFY_BACKEND='gemini',
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = json.loads(log.read_text())
        call = calls[0]
        self.assertEqual(call['args'][:2], ['extract', str(self.module)])
        self.assertIn('--code-only', call['args'])
        self.assertIn('--no-dedup', call['args'])
        self.assertIn('--force', call['args'])
        self.assertNotIn('--backend', call['args'])
        self.assertEqual(call['cwd'], str(self.module))
        self.assertEqual(call['env']['GRAPHIFY_OUT'], 'graphify-out')
        self.assertNotIn('GRAPHIFY_BACKEND', call['env'])
        self.assertEqual(calls[1]['args'][0], 'cluster-only')
        self.assertIn('--no-label', calls[1]['args'])
        locations = self.graph_location()
        self.assertTrue(Path(locations['graph']).is_file())
        self.assertTrue(Path(locations['graph']).is_relative_to(self.cache))
        self.assertTrue(Path(locations['html']).is_file())
        self.assertTrue(Path(locations['report']).is_file())
        self.assertEqual(before, {str(p): p.read_bytes() for p in self.checkout.rglob('*') if p.is_file()})

    def test_query_missing_graph_never_installs_runtime(self):
        result = self.graphify('query', 'ZChannelVideoPlayer', 'Player')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('run build', result.stderr)
        self.assertFalse(self.cache.exists())

    def test_query_path_and_explain_use_external_graph(self):
        self.seed_graphify_cache()
        log = self.base / 'calls.json'
        graph = Path(self.graph_location()['graph'])
        graph.parent.mkdir(parents=True)
        graph.write_text('{"nodes":[],"links":[]}')
        for args in (
            ('query', 'ZChannelVideoPlayer', 'Player', '--budget', '600', '--dfs'),
            ('path', 'ZChannelVideoPlayer', 'Player', 'Controller'),
            ('explain', 'ZChannelVideoPlayer', 'Player'),
        ):
            with self.subTest(args=args):
                result = self.graphify(*args, ZVIDEO_GRAPHIFY_TEST_LOG=str(log))
                self.assertEqual(result.returncode, 0, result.stderr)
                call = json.loads(log.read_text())[-1]
                self.assertEqual(call['args'][0], args[0])
                self.assertEqual(call['args'][call['args'].index('--graph') + 1], str(graph))
                self.assertNotIn('extract', call['args'])

    def test_rejects_scope_escape_and_in_repo_cache_before_install(self):
        for module in ('UXKit', '../ZChannel', str(self.checkout)):
            self.assertNotEqual(self.graphify('build', module).returncode, 0)
        outside = self.base / 'outside'
        outside.mkdir()
        redirected = self.checkout / 'modules/ZChannelFeatures'
        redirected.symlink_to(outside, target_is_directory=True)
        self.assertNotEqual(self.graphify('build', 'ZChannelFeatures').returncode, 0)
        result = self.graphify('ensure', ZVIDEO_AGENT_CACHE_DIR=str(self.checkout / 'cache'))
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.checkout / 'cache').exists())
        self.assertFalse(self.cache.exists())

    def test_graph_paths_are_separate_for_each_checkout(self):
        first = self.graph_location()['graph']
        other = self.base / 'second checkout'
        (other / 'modules/ZChannel').mkdir(parents=True)
        (other / 'modules/ZChannelVideoPlayer').mkdir()
        (other / 'modules/ZChannel/ZMODULE').touch()
        (other / 'ZBuck.sh').touch()
        result = self.graphify('location', 'ZChannelVideoPlayer', ZVIDEO_REPO_ROOT=str(other))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotEqual(first, json.loads(result.stdout)['graph'])
        self.assertFalse(self.cache.exists())

    def test_python_discovery_skips_unsupported_versions(self):
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(helper.shutil, 'which', return_value=None), mock.patch.object(helper, 'supported_python', side_effect=lambda p: p == '/opt/homebrew/opt/python@3.12/bin/python3.12'):
            self.assertEqual(helper.find_python(), '/opt/homebrew/opt/python@3.12/bin/python3.12')

    def test_failed_pip_install_is_never_marked_ready(self):
        cache = self.base / 'runtime cache'
        def fake_run(command, **kwargs):
            if 'venv' in command:
                (Path(command[-1]) / 'bin').mkdir(parents=True)
                return subprocess.CompletedProcess(command, 0)
            raise subprocess.CalledProcessError(7, command)
        with mock.patch.object(helper, 'find_python', return_value='/supported/python'), mock.patch.object(helper, 'run', side_effect=fake_run):
            with self.assertRaises(subprocess.CalledProcessError):
                helper.ensure(cache)
        self.assertFalse((cache / 'versions' / helper.VERSION / 'installed.json').exists())


if __name__ == '__main__':
    unittest.main()
