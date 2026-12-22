"""Opt-in real-engine checks for the restricted provider contract.

Set HULL_RUNTIME_TESTS=1 on a supported host after guided setup. The cases use
the shipped exact-destination policy and synthetic state; no account, credentials
or model request is involved. Authenticated destination discovery is operator
follow-up and is not claimed here.
"""
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-opal.sh'
IMAGE = os.environ.get('HULL_OPAL_IMAGE', 'localhost/hull-opal:latest')
ENABLED = os.environ.get('HULL_RUNTIME_TESTS') == '1'
LOGIN_GATE = 'authenticate your Atlassian account'


@unittest.skipUnless(ENABLED, 'set HULL_RUNTIME_TESTS=1 to use a real rootless engine')
class NetworkRuntimeTests(unittest.TestCase):
    def setUp(self):
        parent = Path(os.environ.get('HULL_TEST_STATE_ROOT', ROOT / '.test-state'))
        parent.mkdir(parents=True, exist_ok=True)
        self.base = Path(tempfile.mkdtemp(prefix='opal-network-', dir=parent))
        self.addCleanup(shutil.rmtree, self.base)
        self.project = self.base / f'project {secrets.token_hex(3)}'
        self.project.mkdir()
        self.runtime = self.base / 'egress'
        self.runtime.mkdir(mode=0o700)
        self.env = {
            key: value for key, value in os.environ.items()
            if not key.startswith(('HULL_OPAL_', 'ATLASSIAN_', 'ACLI_')) and key != 'CONTAINER_CONNECTION'
        }
        # Sessions start without their container engine (always-start-session-engine,
        # design D8); HULL_OPAL_TOOLCHAINS=0 alone keeps it.
        self.env.update({'HOME': str(self.base / 'home'), 'HULL_OPAL_IMAGE': IMAGE, 'HULL_OPAL_TOOLCHAINS': '0',
                         'HULL_OPAL_ENGINE': '0'})
        (self.base / 'home').mkdir(mode=0o700)

    def test_provider_mode_without_prepared_policy_stops_before_application(self):
        result = subprocess.run([str(WRAPPER), '--version'], cwd=self.project,
                                env=self.env | {
                                    'HULL_OPAL_NETWORK': 'provider',
                                    'HULL_OPAL_NETWORK_PROFILE': 'rovodev-account',
                                }, input='', text=True, capture_output=True, timeout=120)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('acli version', result.stdout)
        self.assertNotIn(LOGIN_GATE, result.stdout + result.stderr)

    def test_undeclared_destination_has_no_unrestricted_fallback(self):
        policy = ROOT / 'agent/policies/default.json'
        text = policy.read_text()
        self.assertIn('"host": "as.atlassian.com"', text)
        self.assertNotIn('"host": "*', text)
        self.assertNotIn('"authentication": "custom"', text)


if __name__ == '__main__':
    unittest.main()
