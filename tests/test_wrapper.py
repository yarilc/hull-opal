"""Rovo Dev-specific launcher checks: command dispatch, login, state and skills.

Shared launcher behavior is tested by tests/test_launcher.py with fixture
profiles. These cases exercise what only hull-opal's own profile and agent part
show: the `acli rovodev` prefix, the account login arguments, the private
`.rovodev`/`.config/acli` boundary, the executable `.local/share/acli` guest
cache and the read-only global-skills opt-in, which the shared core now owns.
"""
import json
import os
from pathlib import Path
import shutil
import socket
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
            # Sessions start without their container engine (always-start-session-engine,
            # design D8); HULL_OPAL_TOOLCHAINS=0 alone keeps it.
            'HULL_OPAL_ENGINE': '0',
        }
        fstype = subprocess.run(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(self.base)],
                                text=True, capture_output=True).stdout.strip()
        if fstype in ('virtiofs', 'drvfs', '9p', 'vboxsf', 'fuse.osxfs'):
            # The core keeps guest cache and scratch off host shares, as the reference's test_wrapper.py does.
            native_tmp = tempfile.TemporaryDirectory(prefix='hull-opal-native-')
            self.addCleanup(native_tmp.cleanup)
            native_base = Path(native_tmp.name)
            (native_base / 'cache').mkdir(mode=0o700)
            (native_base / 'state').mkdir(mode=0o700)
            self.env['XDG_CACHE_HOME'] = str(native_base / 'cache')
            self.env['XDG_STATE_HOME'] = str(native_base / 'state')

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
        # The opt-in is a core variable now: one line in the shared section, none from agent/help.txt.
        self.assertEqual(result.stdout.count('HULL_OPAL_AGENTS_DIR'), 1)
        self.assertIn('rovodev-account: as.atlassian.com, api.atlassian.com, api.statsig.com, '
                      'mcp.atlassian.com, acli.atlassian.com', result.stdout)
        self.assertLess(result.stdout.index('HULL_OPAL_NETWORK'), result.stdout.index('HULL_OPAL_YOLO'))
        self.assertLess(result.stdout.index('HULL_OPAL_AGENTS_DIR'), result.stdout.index('HULL_OPAL_YOLO'))
        self.assertIn('Atlassian data', result.stdout)
        self.assertIn('MCP', result.stdout)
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

    def test_yolo_flag_is_added_only_for_bare_and_explicit_run_sessions(self):
        for value, expected in (('1', ['rovodev', 'run', '--yolo']),
                                ('TRUE', ['rovodev', 'run', '--yolo']),
                                ('yes', ['rovodev', 'run', '--yolo']),
                                ('', ['rovodev']), ('0', ['rovodev']),
                                ('false', ['rovodev']), ('NO', ['rovodev'])):
            with self.subTest(value=value):
                self.log.unlink(missing_ok=True)
                result = self.run_wrapper(HULL_OPAL_YOLO=value)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.agent_create()[-len(expected):], expected)

    def test_explicit_run_is_consumed_and_arguments_keep_their_boundaries(self):
        for arguments in (('',), ('-p', 'hello world', ''), ('--', 'run', '')):
            with self.subTest(arguments=arguments):
                self.log.unlink(missing_ok=True)
                result = self.run_wrapper('run', *arguments, HULL_OPAL_YOLO='1')
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = ['rovodev', 'run', '--yolo', *arguments]
                self.assertEqual(self.agent_create()[-len(expected):], expected)

    def test_native_permission_flags_are_forwarded_without_the_managed_flag(self):
        for flag in ('--yolo', '--disable-permission-checks'):
            with self.subTest(flag=flag):
                self.log.unlink(missing_ok=True)
                result = self.run_wrapper('run', flag, HULL_OPAL_YOLO='0')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.agent_create()[-3:], ['rovodev', 'run', flag])

    def test_other_native_commands_ignore_the_approval_preference(self):
        for arguments in (('auth', 'login'), ('config',), ('--help',)):
            with self.subTest(arguments=arguments):
                self.log.unlink(missing_ok=True)
                result = self.run_wrapper(*arguments, HULL_OPAL_YOLO='1')
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = ['rovodev', *arguments]
                self.assertEqual(self.agent_create()[-len(expected):], expected)

    def test_shell_mode_ignores_the_approval_preference(self):
        result = self.run_wrapper('--hull-shell', '-c', 'echo ok', HULL_OPAL_YOLO='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        self.assertNotIn('rovodev', create)
        self.assertNotIn('--yolo', create)
        self.assertEqual(create[-2:], ['-c', 'echo ok'])

    def test_yolo_does_not_change_container_construction(self):
        options = ('--cap-drop', '--security-opt', '--network', '--read-only', '--userns',
                   '--pids-limit', '--memory', '--cpu-quota', '--env')
        constructions = []
        for value in ('0', '1'):
            with self.subTest(value=value):
                self.log.unlink(missing_ok=True)
                result = self.run_wrapper(HULL_OPAL_YOLO=value)
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                constructions.append({option: self.options(create, option) for option in options})
        self.assertEqual(constructions[0], constructions[1])

    def test_invalid_yolo_value_stops_before_the_engine(self):
        result = self.run_wrapper(HULL_OPAL_YOLO='maybe')
        self.assert_refused_before_engine(result, 'HULL_OPAL_YOLO must be 0, 1, true, false, yes, or no')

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
        self.assertEqual(profile['native']['shared_dirs'], ['.config/acli'])
        self.assertEqual(profile['native']['cache_dirs'], [{'path': '.local/share/acli', 'exec': True}])
        self.assertEqual(profile['native'].get('scratch_dirs', []), [])
        self.assertTrue(profile['native']['private_shared_dirs'])
        self.assertEqual(profile['native']['approval_bypass_env'], 'HULL_OPAL_YOLO')

    def test_plugin_runtime_is_an_executable_project_guest_cache(self):
        cache_root = Path(self.env.get('XDG_CACHE_HOME') or self.home / '.cache') / 'hull/projects'
        self.state.mkdir(mode=0o700)
        for env in ({}, {'HULL_OPAL_STATE_DIR': str(self.state)}):
            with self.subTest(env=env):
                self.log.unlink(missing_ok=True)
                result = self.run_wrapper(**env)
                self.assertEqual(result.returncode, 0, result.stderr)
                volumes = self.options(self.agent_create(), '--volume')
                plugin = [v for v in volumes if ':/hull-home/.local/share/acli:' in v]
                self.assertEqual(len(plugin), 1, volumes)
                source, _, options = plugin[0].split(':')
                self.assertTrue(Path(source).is_relative_to(cache_root), plugin)
                self.assertEqual(options.split(',')[:3], ['rw', 'nosuid', 'nodev'])
                self.assertNotIn('noexec', options.split(','))
                self.assertFalse([v for v in volumes if v.startswith(f'{self.home}/.local/share/acli:')], volumes)
        self.assertFalse((self.home / '.local/share/acli').exists())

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
        self.assertIn(f'{real}:/hull-home/.agents:ro,nosuid,nodev', self.options(self.agent_create(), '--volume'))

    def test_missing_global_skills_stops_before_the_engine(self):
        result = self.run_wrapper(HULL_OPAL_AGENTS_DIR='1')
        self.assert_refused_before_engine(result, 'HULL_OPAL_AGENTS_DIR=1 requires an existing directory',
                                          f'{self.home}/.agents')
        self.assertFalse((self.home / '.agents').exists())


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

    def run_provider(self, profile, *args, bare=False, **env):
        # A bare session is the case that admits `run --yolo`; the default
        # arguments keep the other provider cases on a normal prompt session.
        arguments = () if bare else (args or ('-p', 'test'))
        return self.run_wrapper(*arguments, wrapper=self.wrapper, HULL_OPAL_NETWORK='provider',
                                HULL_OPAL_NETWORK_PROFILE=profile,
                                HULL_OPAL_NETWORK_POLICY=str(self.policy),
                                HULL_OPAL_NETWORK_RUNTIME_DIR=str(self.runtime),
                                HULL_OPAL_EGRESS_IMAGE='sha256:' + 'e' * 64,
                                FAKE_NETWORK='1', FAKE_INFO='true linux true',
                                FAKE_PLATFORM=json.dumps({
                                    'kernel': '6.6.87.2-microsoft-standard-WSL2',
                                    'arch': os.uname().machine,
                                    'security': {'seccompEnabled': True, 'selinuxEnabled': False,
                                                 'apparmorEnabled': False}}),
                                CONTAINER_HOST='unix:///run/service.sock', **env)

    def require_proxy_socket(self):
        """Skip this case unless it can bind a fresh socket inside its own test storage."""
        directory = Path(tempfile.mkdtemp(prefix='proxy-probe-', dir=self.base))
        try:
            descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
            try:
                with socket.socket(socket.AF_UNIX) as sock:
                    sock.bind(f'/proc/self/fd/{descriptor}/probe.sock')
            finally:
                os.close(descriptor)
        except OSError as error:
            self.skipTest('synthetic egress readiness needs a Unix socket bind unavailable in this session: '
                          + str(error))
        finally:
            shutil.rmtree(directory)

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
                          {'host': 'mcp.atlassian.com', 'port': 443},
                          {'host': 'acli.atlassian.com', 'port': 443}])
        self.assertTrue(value['profiles']['rovodev-account']['disable_optional_traffic'])

    def test_undeclared_destination_is_not_in_the_shipped_policy(self):
        value = json.loads((ROOT / 'agent/policies/default.json').read_text())
        hosts = {(d['host'], d['port']) for d in value['profiles']['rovodev-account']['destinations']}
        self.assertEqual(hosts, {('as.atlassian.com', 443), ('api.atlassian.com', 443),
                                 ('api.statsig.com', 443), ('mcp.atlassian.com', 443),
                                 ('acli.atlassian.com', 443)})

    def test_old_three_and_four_host_policies_are_rejected_when_selected(self):
        shipped = json.loads(self.policy.read_text())
        earlier = [{'host': 'as.atlassian.com', 'port': 443},
                   {'host': 'api.atlassian.com', 'port': 443},
                   {'host': 'api.statsig.com', 'port': 443},
                   {'host': 'mcp.atlassian.com', 'port': 443}]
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
        # rovodev-2026-12-09-v2 had three hosts; rovodev-2026-12-09-v3 added the
        # MCP host but lacked the plugin download host acli.atlassian.com.
        for revision, destinations in (('rovodev-2026-12-09-v2', earlier[:3]),
                                       ('rovodev-2026-12-09-v3', earlier)):
            with self.subTest(revision=revision):
                value = json.loads(json.dumps(shipped))
                value['revision'] = revision
                value['profiles']['rovodev-account']['destinations'] = destinations
                self.policy.write_text(json.dumps(value))
                self.log.unlink(missing_ok=True)
                result = self.run_provider('rovodev-account')
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn('network policy preflight failed', result.stderr)
                self.assertIn('required authentication hosts', result.stderr)
                self.assertFalse([c for c in self.calls() if c[0] == 'create'])

    def test_provider_yolo_flag_follows_the_run_subcommand(self):
        self.require_proxy_socket()
        result = self.run_provider('rovodev-account', bare=True, HULL_OPAL_YOLO='yes')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.agent_create()[-3:], ['rovodev', 'run', '--yolo'])
        self.log.unlink(missing_ok=True)
        result = self.run_provider('rovodev-account', 'run', 'review', HULL_OPAL_YOLO='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.agent_create()[-4:], ['rovodev', 'run', '--yolo', 'review'])

    def test_provider_yolo_does_not_change_hardening_or_policy(self):
        self.require_proxy_socket()
        constructions = []
        for value in ('0', '1'):
            with self.subTest(value=value):
                self.log.unlink(missing_ok=True)
                result = self.run_provider('rovodev-account', HULL_OPAL_YOLO=value)
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                environment = [entry for entry in self.environment(create)
                               if entry.startswith(('HULL_OPAL_NETWORK_PROFILE=', 'HULL_OPAL_NETWORK_POLICY='))]
                constructions.append((environment, {
                    option: self.options(create, option) for option in
                    ('--cap-drop', '--security-opt', '--network', '--pids-limit', '--memory', '--cpu-quota')}))
        self.assertEqual(constructions[0], constructions[1])

    # The unrestricted cases of the parent run once, there.
    test_help_documents_provider_hosts_and_skills_opt_in = None
    test_help_has_no_engine_or_state_side_effects = None
    test_arguments_are_forwarded_after_the_protected_prefix = None
    test_yolo_flag_is_added_only_for_bare_and_explicit_run_sessions = None
    test_explicit_run_is_consumed_and_arguments_keep_their_boundaries = None
    test_native_permission_flags_are_forwarded_without_the_managed_flag = None
    test_other_native_commands_ignore_the_approval_preference = None
    test_shell_mode_ignores_the_approval_preference = None
    test_yolo_does_not_change_container_construction = None
    test_invalid_yolo_value_stops_before_the_engine = None
    test_account_login_uses_rovodev_auth_login = None
    test_shell_mode_never_adds_the_rovodev_prefix = None
    test_state_conflict_stops_before_the_engine = None
    test_shared_configuration_maps_the_discovered_acli_dir = None
    test_plugin_runtime_is_an_executable_project_guest_cache = None
    test_global_skills_require_exact_opt_in_and_are_read_only = None
    test_missing_global_skills_stops_before_the_engine = None


if __name__ == '__main__':
    unittest.main()
