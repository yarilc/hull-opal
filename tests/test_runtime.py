"""Opt-in real-engine checks for hull-opal with disposable synthetic state.

Set HULL_RUNTIME_TESTS=1 on a supported Linux/WSL host with a same-host Unix
rootless Podman service and a built image. These cases never use credentials or
issue a model request; they exercise only the unauthenticated wrapper contract.
"""
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)
from common_runtime_cases import CommonRuntimeTests  # noqa: F401  (shared runtime cases)

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-opal.sh'
IMAGE = os.environ.get('HULL_OPAL_IMAGE', 'localhost/hull-opal:latest')
ENABLED = os.environ.get('HULL_RUNTIME_TESTS') == '1'
LOGIN_GATE = 'authenticate your Atlassian account'


@unittest.skipUnless(ENABLED, 'set HULL_RUNTIME_TESTS=1 to use a real rootless engine')
class RuntimeTests(unittest.TestCase):


    def setUp(self):
        parent = Path(os.environ.get('HULL_TEST_STATE_ROOT', ROOT / '.test-state'))
        parent.mkdir(parents=True, exist_ok=True)
        self.base = Path(tempfile.mkdtemp(prefix='opal-runtime-', dir=parent))
        self.addCleanup(shutil.rmtree, self.base)
        self.project = self.base / f'project {secrets.token_hex(3)}'
        self.project.mkdir()
        self.home = self.base / 'home'
        self.home.mkdir(mode=0o700)
        self.state = self.base / 'state'
        self.state.mkdir(mode=0o700)
        self.env = {
            key: value for key, value in os.environ.items()
            if not key.startswith(('HULL_OPAL_', 'ATLASSIAN_', 'ACLI_')) and key != 'CONTAINER_CONNECTION'
        }
        self.env.update({
            'HOME': str(self.home),
            'HULL_OPAL_NETWORK': 'unrestricted',
            'HULL_OPAL_IMAGE': IMAGE,
            'HULL_OPAL_TOOLCHAINS': '0',
            # Sessions start without their container engine (always-start-session-engine,
            # design D8); HULL_OPAL_TOOLCHAINS=0 alone keeps it.
            'HULL_OPAL_ENGINE': '0',
        })

    def run_app(self, *args, **env):
        return subprocess.run([str(WRAPPER), *args], cwd=self.project, env=self.env | env,
                              input='stdin payload\n', text=True, capture_output=True, timeout=120)

    def test_unauthenticated_version_and_argument_boundaries(self):
        result = self.run_app('--version')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(LOGIN_GATE, result.stdout + result.stderr)

        result = self.run_app('--hull-shell', '-c', 'acli --version')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        cli_version = re.search(r'^ARG ACLI_VERSION=(\S+)$',
                                (ROOT / 'Containerfile').read_text(), re.MULTILINE)[1]
        self.assertIn(cli_version, result.stdout)

        result = self.run_app('--help', 'argument with spaces')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(LOGIN_GATE, result.stdout + result.stderr)

    def test_both_state_modes(self):
        shared = self.run_app('--version')
        self.assertNotEqual(shared.returncode, 0)
        self.assertIn(LOGIN_GATE, shared.stdout + shared.stderr)
        isolated = self.run_app('--version', HULL_OPAL_STATE_DIR=str(self.state))
        self.assertNotEqual(isolated.returncode, 0)
        self.assertIn(LOGIN_GATE, isolated.stdout + isolated.stderr)
        conflict = self.run_app('--version', HULL_OPAL_STATE_DIR=str(self.state),
                                HULL_OPAL_CONFIG_DIR=str(self.home / '.rovodev'))
        self.assertNotEqual(conflict.returncode, 0)
        self.assertNotIn(LOGIN_GATE, conflict.stdout + conflict.stderr)


if __name__ == '__main__':
    unittest.main()
