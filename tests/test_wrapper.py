"""Rovo Dev-specific launcher checks: command dispatch, login, state and skills.

Shared launcher behavior is tested by tests/test_launcher.py with fixture
profiles. These cases exercise what only hull-opal's own profile and agent part
show: the `acli rovodev` prefix, the account login arguments, the private
`.rovodev`/`.config/acli`/`.local/share/acli` boundary and the read-only
global-skills opt-in.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-opal.sh'
FAKE = (ROOT / 'tests/fake_podman.py').read_text()
sys.path.insert(0, str(ROOT / 'tests'))
from test_launcher import build_inputs_hash, synthetic_install  # noqa: E402


class WrapperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='opal-wrapper-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        (self.bin / 'podman').write_text(FAKE)
        (self.bin / 'podman').chmod(0o755)
        self.project = self.base / 'parent with spaces' / 'my project'
        self.project.mkdir(parents=True)
        self.home = self.base / 'host-home'
        self.home.mkdir()
        self.log = self.base / 'calls.jsonl'
        self.state = self.base / 'state'
        self.env = {
            'PATH': str(self.bin) + ':' + os.environ['PATH'],
            'HOME': str(self.home),
            'HULL_OPAL_NETWORK': 'unrestricted',
            'HULL_OPAL_MAINTENANCE': '1',
            'FAKE_LABEL_HASH': build_inputs_hash(ROOT),
            'FAKE_LOG': str(self.log),
            'FAKE_IMAGE_ENTRYPOINT': '/usr/local/bin/acli',
            'HULL_OPAL_TOOLCHAINS': '0',
        }

    def run_wrapper(self, *args, wrapper=WRAPPER, **env):
        return subprocess.run([str(wrapper), *args], cwd=self.project, env=self.env | env,
                              input='input payload', text=True, capture_output=True, timeout=30)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def agent_create(self):
        creates = [c for c in self.calls() if c[0] == 'create' and not any('.egress=' in a for a in c)]
        self.assertTrue(creates, 'no agent container create call recorded')
        return creates[-1]

    @staticmethod
    def options(create, option):
        return [create[i + 1] for i, arg in enumerate(create) if arg == option]

    @staticmethod
    def environment(create):
        return [create[i + 1] for i, arg in enumerate(create) if arg == '--env']

    def assert_refused_before_engine(self, result, *texts):
        self.assertEqual(result.returncode, 1, result.stderr)
        for text in texts:
            self.assertIn(text, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_help_documents_provider_hosts_and_skills_opt_in(self):
        result = subprocess.run(['/bin/bash', str(WRAPPER), '--hull-help'], cwd=self.project,
                                env={'PATH': '/usr/bin:/bin', 'HOME': str(self.home)},
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('HULL_OPAL_AGENTS_DIR', result.stdout)
        self.assertIn('rovodev-account: as.atlassian.com, api.atlassian.com, api.statsig.com, '
                      'mcp.atlassian.com', result.stdout)
        self.assertLess(result.stdout.index('HULL_OPAL_NETWORK'), result.stdout.index('HULL_OPAL_AGENTS_DIR'))
        self.assertNotIn('HULL_OPAL_YOLO', result.stdout)
        self.assertEqual(self.calls(), [])

    def test_help_has_no_engine_or_state_side_effects(self):
        fresh_home = self.base / 'help-home'
        fresh_home.mkdir()
        result = subprocess.run(['/bin/bash', str(WRAPPER), '--hull-help'], cwd=self.project,
                                env=self.env | {'HOME': str(fresh_home)},
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertFalse((fresh_home / '.rovodev').exists())
        self.assertFalse((fresh_home / '.config/acli').exists())
        self.assertFalse((fresh_home / '.local/share/acli').exists())

    def test_arguments_are_forwarded_after_the_protected_prefix(self):
        result = self.run_wrapper('-p', 'hello world', '')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        self.assertEqual(create[-4:], ['rovodev', '-p', 'hello world', ''])
        self.assertEqual(create[-5], 'localhost/hull-opal:latest')
        self.assertNotIn('--privileged', create)
        self.assertFalse(any('podman.sock' in a for a in create))

    def test_account_login_uses_rovodev_auth_login(self):
        profile = json.loads((ROOT / 'agent/profile.json').read_text())
        self.assertEqual(profile['auth']['account']['login_args'], ['auth', 'login'])
        result = self.run_wrapper(*profile['auth']['account']['login_args'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.agent_create()[-3:], ['rovodev', 'auth', 'login'])

    def test_shell_mode_never_adds_the_rovodev_prefix(self):
        result = self.run_wrapper('--hull-shell', '-c', 'echo ok')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        self.assertNotIn('rovodev', create)
        self.assertEqual(create[-2:], ['-c', 'echo ok'])

    def test_state_conflict_stops_before_the_engine(self):
        self.state.mkdir(mode=0o700)
        result = self.run_wrapper('-p', 'test', HULL_OPAL_STATE_DIR=str(self.state),
                                  HULL_OPAL_CONFIG_DIR=str(self.home / '.rovodev'))
        self.assert_refused_before_engine(result, 'HULL_OPAL_STATE_DIR conflicts with HULL_OPAL_CONFIG_DIR')

    def test_shared_configuration_maps_the_discovered_acli_dir(self):
        profile = json.loads((ROOT / 'agent/profile.json').read_text())
        self.assertEqual(profile['native']['config_home'], '.rovodev')
        self.assertEqual(profile['native']['shared_dirs'], ['.config/acli', '.local/share/acli'])
        self.assertTrue(profile['native']['private_shared_dirs'])
        self.assertNotIn('approval_bypass_env', profile['native'])

    def test_global_skills_require_exact_opt_in_and_are_read_only(self):
        (self.home / '.agents').mkdir()
        (self.home / '.agents/sentinel').write_text('readonly')
        for value in (None, 'true', 'yes', '', '0', '01'):
            with self.subTest(value=value):
                self.log.unlink(missing_ok=True)
                env = {} if value is None else {'HULL_OPAL_AGENTS_DIR': value}
                result = self.run_wrapper(**env)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(any('.agents' in a for a in self.options(self.agent_create(), '--volume')))
        real = self.home / 'agents-real'
        (self.home / '.agents').rename(real)
        (self.home / 'link').symlink_to(real)
        (self.home / '.agents').symlink_to(self.home / 'link')
        result = self.run_wrapper(HULL_OPAL_AGENTS_DIR='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'{real}:/hull-home/.agents:ro', self.options(self.agent_create(), '--volume'))

    def test_missing_global_skills_stops_before_the_engine(self):
        result = self.run_wrapper(HULL_OPAL_AGENTS_DIR='1')
        self.assert_refused_before_engine(result, 'HULL_OPAL_AGENTS_DIR=1', '/.agents')


class ProviderTests(WrapperTests):
    """Provider sessions through a synthetic protected installation."""

    def setUp(self):
        super().setUp()
        self.wrapper = synthetic_install(self.base, ROOT, WRAPPER.name)
        self.policy = self.wrapper.parent / 'agent/policies/default.json'
        self.policy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'agent/policies/default.json', self.policy)
        self.runtime = self.base / 'runtime'
        self.runtime.mkdir(mode=0o700)

    def run_provider(self, profile, **env):
        return self.run_wrapper('-p', 'test', wrapper=self.wrapper, HULL_OPAL_NETWORK='provider',
                                HULL_OPAL_NETWORK_PROFILE=profile,
                                HULL_OPAL_NETWORK_POLICY=str(self.policy),
                                HULL_OPAL_NETWORK_RUNTIME_DIR=str(self.runtime),
                                HULL_OPAL_EGRESS_IMAGE='sha256:' + 'e' * 64,
                                FAKE_NETWORK='1', FAKE_INFO='true linux true',
                                FAKE_PLATFORM=json.dumps({
                                    'kernel': '6.6.87.2-microsoft-standard-WSL2',
                                    'arch': 'aarch64',
                                    'security': {'seccompEnabled': True, 'selinuxEnabled': False,
                                                 'apparmorEnabled': False}}),
                                CONTAINER_HOST='unix:///run/service.sock', **env)

    def test_account_profile_is_exact_and_carries_no_credentials(self):
        result = self.run_provider('rovodev-account', HULL_OPAL_ENV_VARS='ATLASSIAN_API_TOKEN')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        self.assertNotIn('ATLASSIAN_API_TOKEN', self.environment(create))
        self.assertIn('network profile=rovodev-account', result.stderr)
        value = json.loads(self.policy.read_text())
        self.assertEqual(value['profiles']['rovodev-account']['destinations'],
                         [{'host': 'as.atlassian.com', 'port': 443},
                          {'host': 'api.atlassian.com', 'port': 443},
                          {'host': 'api.statsig.com', 'port': 443},
                          {'host': 'mcp.atlassian.com', 'port': 443}])
        self.assertTrue(value['profiles']['rovodev-account']['disable_optional_traffic'])

    def test_undeclared_destination_is_not_in_the_shipped_policy(self):
        value = json.loads((ROOT / 'agent/policies/default.json').read_text())
        hosts = {(d['host'], d['port']) for d in value['profiles']['rovodev-account']['destinations']}
        self.assertEqual(hosts, {('as.atlassian.com', 443), ('api.atlassian.com', 443),
                                 ('api.statsig.com', 443), ('mcp.atlassian.com', 443)})

    def test_old_three_host_policy_is_rejected_when_selected(self):
        value = json.loads(self.policy.read_text())
        value['revision'] = 'rovodev-2026-12-09-v2'
        value['profiles']['rovodev-account']['destinations'] = [
            {'host': 'as.atlassian.com', 'port': 443},
            {'host': 'api.atlassian.com', 'port': 443},
            {'host': 'api.statsig.com', 'port': 443},
        ]
        self.policy.write_text(json.dumps(value))
        # The shared synthetic control helper only records arguments. Install a
        # variant that applies the copied host-side validator to the selected
        # policy, so this checks the wrapper's real preflight gate.
        (self.wrapper.parent / 'network/control.py').write_text('''import pathlib,sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import agent_profile, policy
args=sys.argv[1:]
if '--policy' in args:
    try:
        profile=agent_profile.load()
        policy.load(args[args.index('--policy')+1], profile.policy_rules())
    except policy.PolicyError as error:
        print(agent_profile.message_prefix()+'network policy preflight failed: '+str(error), file=sys.stderr)
        sys.exit(1)
print('fixture-policy')
''')
        result = self.run_provider('rovodev-account')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('network policy preflight failed', result.stderr)
        self.assertIn('required authentication hosts', result.stderr)
        self.assertFalse([c for c in self.calls() if c[0] == 'create'])

    # The unrestricted cases of the parent run once, there.
    test_help_documents_provider_hosts_and_skills_opt_in = None
    test_help_has_no_engine_or_state_side_effects = None
    test_arguments_are_forwarded_after_the_protected_prefix = None
    test_account_login_uses_rovodev_auth_login = None
    test_shell_mode_never_adds_the_rovodev_prefix = None
    test_state_conflict_stops_before_the_engine = None
    test_shared_configuration_maps_the_discovered_acli_dir = None
    test_global_skills_require_exact_opt_in_and_are_read_only = None
    test_missing_global_skills_stops_before_the_engine = None


if __name__ == '__main__':
    unittest.main()
