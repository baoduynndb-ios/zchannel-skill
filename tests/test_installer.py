import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='installer test ')
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        for name in ('mktemp', 'rm', 'tar'):
            (self.bin / name).symlink_to(shutil.which(name))
        self.receipt = self.base / 'receipt.json'
        self.curl_log = self.base / 'curl.json'
        self.archive = self.base / 'source.tar.gz'
        source = self.base / 'zchannel-skill-main'
        (source / 'skills/zvideo-discovery/scripts').mkdir(parents=True)
        (source / 'skills/zvideo-discovery/scripts/bootstrap.sh').touch()
        setup = source / 'setup.sh'
        setup.write_text(f'#!{sys.executable}\n' +
                         'import json, os, pathlib, sys\n' +
                         "pathlib.Path(os.environ['INSTALL_RECEIPT']).write_text(json.dumps({'args':sys.argv[1:],'source':os.environ['ZCHANNEL_SKILLS_SOURCE']}))\n")
        setup.chmod(0o755)
        with tarfile.open(self.archive, 'w:gz') as archive:
            archive.add(source, arcname=source.name)
        curl = self.bin / 'curl'
        curl.write_text(f'#!{sys.executable}\n' + '''import json, os, pathlib, shutil, sys
args=sys.argv[1:]
pathlib.Path(os.environ['CURL_LOG']).write_text(json.dumps(args))
if os.environ.get('CURL_FAIL') == '1':
    sys.exit(7)
shutil.copyfile(os.environ['INSTALL_ARCHIVE'], args[args.index('-o')+1])
''')
        curl.chmod(0o755)
        self.environment = dict(os.environ, PATH=str(self.bin), TMPDIR=str(self.base),
                                INSTALL_RECEIPT=str(self.receipt), CURL_LOG=str(self.curl_log),
                                INSTALL_ARCHIVE=str(self.archive))

    def run_installer(self, *arguments, **environment):
        return subprocess.run(['/bin/sh', str(ROOT / 'install.sh'), *arguments],
                              env={**self.environment, **environment}, capture_output=True, text=True, timeout=10)

    def test_downloads_without_git_and_passes_options_and_remote_source(self):
        arguments = ('--repo', '/path with spaces/ZaloApp', '--agent', 'codex')
        result = self.run_installer(*arguments)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(self.receipt.read_text())
        self.assertEqual(data['args'], list(arguments))
        self.assertEqual(data['source'], 'baoduynndb-ios/zchannel-skill')
        self.assertFalse(list(self.base.glob('zchannel-skills.*')))

    def test_network_failure_does_not_run_setup_and_cleans_stage(self):
        result = self.run_installer('--repo', '/app', CURL_FAIL='1')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.receipt.exists())
        self.assertFalse(list(self.base.glob('zchannel-skills.*')))

    def test_check_rejects_download_instead_of_mutating(self):
        result = self.run_installer('--check')
        self.assertEqual(result.returncode, 1)
        self.assertFalse(self.curl_log.exists())

    def test_incomplete_archive_is_rejected(self):
        with tarfile.open(self.archive, 'w:gz'):
            pass
        result = self.run_installer('--repo', '/app')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.receipt.exists())


if __name__ == '__main__':
    unittest.main()
