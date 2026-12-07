import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="bootstrap test ")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.prefix = self.base / "brew prefix"
        (self.prefix / "bin").mkdir(parents=True)
        self.checkout = self.base / "app checkout"
        (self.checkout / "modules/ZChannel").mkdir(parents=True)
        (self.checkout / "ZBuck.sh").touch()
        (self.checkout / "modules/ZChannel/ZMODULE").touch()
        for name in ("dirname", "mktemp", "rm", "cat"):
            (self.bin / name).symlink_to(shutil.which(name))
        self.write_command("uname", "#!/bin/sh\necho Darwin\n")
        self.log = self.base / "calls.jsonl"
        self.environment = {
            key: value for key, value in os.environ.items()
            if not key.startswith(("ZCHANNEL_", "ZVIDEO_", "HOMEBREW_"))
        }
        self.environment.update(
            PATH=str(self.bin), ZCHANNEL_TOOL_PATHS=str(self.prefix / "bin"),
            BREW_PREFIX_FIXTURE=str(self.prefix), BOOTSTRAP_LOG=str(self.log),
            TMPDIR=str(self.base),
        )
        self.brew_template = self.base / "brew-template"
        self.brew_template.write_text(f"#!{sys.executable}\n" + '''import json, os, pathlib, shlex, sys
args = sys.argv[1:]
with open(os.environ['BOOTSTRAP_LOG'], 'a') as stream:
    stream.write(json.dumps(['brew', *args]) + '\\n')
prefix = pathlib.Path(os.environ['BREW_PREFIX_FIXTURE'])
if args in (['--prefix'], ['--prefix', 'python@3.12']):
    print(prefix)
elif args[0] in ('install', 'reinstall'):
    if os.environ.get('BREW_FAIL') == '1':
        sys.exit(7)
    scripts = {
        'python3': '#!/bin/sh\\nexec ' + shlex.quote(sys.executable) + ' "$@"\\n',
        'node': '#!/bin/sh\\necho v22.20.0\\n',
        'npm': '#!/bin/sh\\nexit 0\\n',
        'npx': '#!/bin/sh\\nexit 0\\n',
        'git': '#!/bin/sh\\necho "git version 2.50.0"\\n',
        'rg': '#!/bin/sh\\necho "ripgrep 15"\\n',
    }
    names = {'python': ['python3'], 'python@3.12': ['python3'], 'node': ['node', 'npm', 'npx'], 'git': ['git'], 'ripgrep': ['rg']}
    for package in args[1:]:
        for name in names[package]:
            if name in ('npm', 'npx') and os.environ.get('BREW_OMIT_NPM') == '1' and args[0] == 'install':
                continue
            path = prefix / 'bin' / name
            path.write_text(scripts[name])
            path.chmod(0o755)
''')
        self.brew_template.chmod(0o755)

    def write_command(self, name, content):
        path = self.bin / name
        path.write_text(content)
        path.chmod(0o755)

    def ready_tools(self):
        self.write_command("python3", f"#!/bin/sh\nexec {shlex.quote(sys.executable)} \"$@\"\n")
        self.write_command("node", "#!/bin/sh\necho v22.20.0\n")
        for name in ("npm", "npx", "git", "rg"):
            self.write_command(name, "#!/bin/sh\nexit 0\n")

    def add_brew(self):
        shutil.copy2(self.brew_template, self.bin / "brew")

    def run_bootstrap(self, *arguments, **environment):
        return subprocess.run(
            ["/bin/sh", "-eu", "-c", '. "$1"; shift; zchannel_bootstrap "$@"', "bootstrap",
             str(ROOT / "skills/zvideo-discovery/scripts/bootstrap.sh"), "--repo", str(self.checkout), *arguments],
            env={**self.environment, **environment}, capture_output=True, text=True, timeout=15,
        )

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def test_ready_machine_does_not_use_homebrew(self):
        self.ready_tools()
        self.add_brew()
        result = self.run_bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_installs_all_missing_packages_without_python_or_git(self):
        self.add_brew()
        result = self.run_bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['brew', 'install', 'python', 'node', 'git', 'ripgrep'], self.calls())
        self.assertTrue((self.prefix / 'bin/python3').is_file())
        self.assertTrue((self.prefix / 'bin/npx').is_file())

    def test_check_on_empty_machine_never_installs_or_downloads(self):
        self.add_brew()
        result = self.run_bootstrap('--check')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.prefix / 'bin/python3').exists())

    def test_only_missing_ripgrep_is_installed(self):
        self.ready_tools()
        (self.bin / 'rg').unlink()
        self.add_brew()
        result = self.run_bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['brew', 'install', 'ripgrep'], self.calls())

    def test_old_python_is_replaced_by_supported_python(self):
        self.ready_tools()
        self.write_command('python3', '#!/bin/sh\nexit 1\n')
        self.add_brew()
        result = self.run_bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['brew', 'install', 'python'], self.calls())

    def test_old_node_is_upgraded(self):
        self.ready_tools()
        self.write_command('node', '#!/bin/sh\necho v22.19.0\n')
        self.add_brew()
        result = self.run_bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['brew', 'install', 'node'], self.calls())

    def test_missing_npm_repairs_existing_node(self):
        self.ready_tools()
        (self.bin / 'npm').unlink()
        self.add_brew()
        result = self.run_bootstrap(BREW_OMIT_NPM='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['brew', 'reinstall', 'node'], self.calls())

    def test_tools_only_does_not_install_node(self):
        self.add_brew()
        result = self.run_bootstrap('--tools-only')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['brew', 'install', 'python', 'git', 'ripgrep'], self.calls())
        self.assertFalse((self.prefix / 'bin/node').exists())

    def test_failed_package_install_stops(self):
        self.add_brew()
        result = self.run_bootstrap(BREW_FAIL='1')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.prefix / 'bin/python3').exists())

    def test_invalid_checkout_is_rejected_before_install(self):
        self.add_brew()
        result = self.run_bootstrap('--repo', str(self.base))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls(), [])

    def test_help_does_not_require_python_or_install(self):
        result = self.run_bootstrap('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_installs_homebrew_then_prerequisites(self):
        installer = '#!/bin/sh\n/bin/cp ' + shlex.quote(str(self.brew_template)) + ' ' + shlex.quote(str(self.prefix / 'bin/brew')) + '\n'
        self.write_command('curl', f'#!{sys.executable}\n' +
                           'import pathlib, sys\nargs=sys.argv[1:]\n' +
                           f'pathlib.Path(args[args.index("-o")+1]).write_text({installer!r})\n')
        self.write_command('sudo', '#!/bin/sh\nexit 0\n')
        result = self.run_bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['brew', 'install', 'python', 'node', 'git', 'ripgrep'], self.calls())
        self.assertFalse(list(self.base.glob('zchannel-homebrew.*')))

    def test_graphify_python_bootstrap_installs_supported_formula(self):
        self.add_brew()
        result = subprocess.run(
            ['/bin/sh', '-eu', '-c', '. "$1"; zchannel_install_graphify_python', 'bootstrap',
             str(ROOT / 'skills/zvideo-discovery/scripts/bootstrap.sh')],
            env=self.environment, capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(self.prefix / 'bin/python3.12'))
        self.assertEqual(self.calls(), [['brew', 'install', 'python@3.12'], ['brew', '--prefix', 'python@3.12']])

    def test_failed_graphify_python_bootstrap_propagates_failure(self):
        self.add_brew()
        result = subprocess.run(
            ['/bin/sh', '-eu', '-c', '. "$1"; zchannel_install_graphify_python', 'bootstrap',
             str(ROOT / 'skills/zvideo-discovery/scripts/bootstrap.sh')],
            env={**self.environment, 'BREW_FAIL': '1'}, capture_output=True, text=True, timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertEqual(self.calls(), [['brew', 'install', 'python@3.12']])


if __name__ == '__main__':
    unittest.main()
