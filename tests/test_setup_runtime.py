"""Opt-in real WSL setup acceptance; no credentials or user-service mutations."""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest
import uuid

from sandbox_profile import REAL_PROFILE
from test_setup import pty_run

ROOT = Path(__file__).resolve().parents[1]
LOGIN_GATE = 'authenticate your Atlassian account'


@unittest.skipUnless(os.environ.get('HULL_RUNTIME_TESTS') == '1', 'requires real rootless WSL engine')
class SetupRuntime(unittest.TestCase):
    def assert_qualification_unchanged(self, original, path):
        saved = json.loads(original)
        current_bytes = path.read_bytes()
        if saved['reusable']:
            self.assertEqual(current_bytes, original)
            return
        current = json.loads(current_bytes)
        for field in ('schema', 'identity', 'fingerprint', 'checks', 'reusable'):
            self.assertEqual(current[field], saved[field], field)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='setup-acceptance-', dir=os.environ['HULL_TEST_STATE_ROOT'])
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / 'home'
        self.home.mkdir(mode=0o700)
        self.workspace = self.base / 'workspace with spaces'
        self.workspace.mkdir()
        self.root = self.base / 'installation'
        self.command = self.base / 'bin/hull-opal'
        self.env = {'PATH': os.environ['PATH'], 'HOME': str(self.home),
                    'CONTAINER_HOST': os.environ['CONTAINER_HOST']}
        self.tags = set()
        self.addCleanup(self.clean_tags)
        self.real_podman = shutil.which('podman')
        self.proxy_selection = self.base / 'test-proxy-image'
        self.proxy_selection.write_text(self.build_proxy(ROOT / 'network'))
        prepared_proxy = self.proxy_selection.read_text()
        prepared_runtime = subprocess.check_output([self.real_podman, 'image', 'inspect',
            '--format', '{{.Id}}', os.environ.get('HULL_OPAL_IMAGE', 'localhost/hull-opal:latest')],
            env=self.env, text=True).strip()
        # Route prepared lookups to the requested runtime and disposable proxy.
        # Do not retag or replace any operator-owned image.
        shim_dir = self.base / 'test-engine'
        shim_dir.mkdir()
        shim = shim_dir / 'podman'
        shim.write_text('#!/usr/bin/env python3\nimport os,sys\nfrom pathlib import Path\n'
            + 'args=sys.argv[1:]\n'
            + "if (os.environ.get('HULL_OPAL_TEST_REJECT_QUALIFICATION') == '1' and args[:2] == ['network','create']\n"
            + "    and args[-1].startswith('hull-opal-qualification-')):\n"
            + " print('synthetic qualification network refusal', file=sys.stderr); sys.exit(23)\n"
            + "if args[:2] == ['image','exists'] and args[-1] in " + repr(('localhost/hull-opal:latest', prepared_runtime)) + ": sys.exit(0)\n"
            + "if args[:2] == ['image','inspect'] and '{{.Id}}' in args and args[-1] in " + repr(('localhost/hull-opal:latest', prepared_runtime)) + ":\n"
            + ' print(' + repr(prepared_runtime) + '); sys.exit(0)\n'
            + "if args[:2] == ['image','exists'] and args[-1] in " + repr(('localhost/hull-opal-egress:local', prepared_proxy)) + ": sys.exit(0)\n"
            + "if args[:2] == ['image','inspect'] and '{{.Id}}' in args and args[-1] in " + repr(('localhost/hull-opal-egress:local', prepared_proxy)) + ":\n"
            + ' print(Path(' + repr(str(self.proxy_selection)) + ').read_text().strip()); sys.exit(0)\n'
            + 'os.execv(' + repr(self.real_podman) + ',[' + repr(self.real_podman) + ',*args])\n')
        shim.chmod(0o700)
        self.env['PATH'] = str(shim_dir) + ':' + self.env['PATH']

    def build_proxy(self, context):
        tag = 'localhost/opal-setup-tls-test:' + uuid.uuid4().hex
        self.tags.add(tag)
        result = subprocess.run([self.real_podman, 'build', '--pull=never', '--tag', tag,
                                 '--file', str(context / 'Containerfile'), str(context)],
                                env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return subprocess.check_output([self.real_podman, 'image', 'inspect', '--format', '{{.Id}}', tag],
                                       env=self.env, text=True).strip()

    def clean_tags(self):
        # Every tag setup names after a release this test created: the recorded runtime
        # image, and the engine, guard toolchain and proxy tags. Release names are unique,
        # so these tags are the test's; an image with other names only loses the tag.
        for path in self.root.glob('releases/*/setup.json'):
            self.tags.add(json.loads(path.read_text())['image'])
            for kind in ('engine', 'toolchain', 'proxy'):
                self.tags.add(REAL_PROFILE.image(kind, 'setup-' + path.parent.name))
        for tag in self.tags:
            subprocess.run(['podman', 'image', 'rm', tag], capture_output=True, timeout=30)

    def answers(self, mode, ca=False):
        answers = [('Protected native installation directory', str(self.root)), ('Network mode', mode)]
        record = self.root / 'network-acknowledgements.json'
        accepted = json.loads(record.read_text()) if record.exists() else []
        if mode == 'mirror' and mode not in accepted:
            answers += [('Acknowledge that approved mirror upstreams', 'yes')]
        if mode not in ('offline', 'mirror'):
            answers += [('Authentication method', 'account')]
        answers += [('State mode', 'isolated'), ('Private isolated state directory', str(self.base / 'state')),
                    ('Enable Rovo Dev permission bypass', 'no'),
                    ('Use parent-directory worktree scope', 'no'), ('Agent memory limit', ''),
                    ('Agent CPU limit', ''), ('Agent process limit', ''), ('Session lifetime in seconds', ''),
                    ('Trust a host CA bundle', 'yes' if ca else 'no')]
        if ca:
            # Setup checks the bundle in the runner, and the engine mounts it from its host:
            # a copy in the native test state has the same path in both.
            bundle = self.base / 'ca-bundle.pem'
            shutil.copyfile('/etc/ssl/certs/ca-certificates.crt', bundle)
            answers += [('CA bundle file', str(bundle))]
        answers += [('Managed launch command path', str(self.command)),
                    ('Podman launch endpoint', self.env['CONTAINER_HOST'])]
        if mode in ('provider', 'mirror'):
            answers += [('Private native egress runtime directory', str(self.base / 'egress'))]
        answers += [('Refresh prepared images', 'no'), ('Apply this installation', 'yes')]
        return answers

    def setup_run(self, mode, source=ROOT, login_prompt=True, ca=False):
        answers = self.answers(mode, ca=ca)
        if mode not in ('offline', 'mirror') and login_prompt:
            answers += [('Run Rovo Dev account login now?', 'no')]
        return pty_run(['bash', str(source / 'hull-opal.sh'), '--hull-advanced-setup'],
                       self.env, self.workspace, answers, timeout=180)

    def check_managed_api_bootstrap(self, release, launch_env):
        profile = REAL_PROFILE.policy_profile('api')
        api_env = launch_env | {REAL_PROFILE.env('NETWORK_PROFILE'): profile}
        command = [str(self.command), '--hull-shell']
        marker = 'OPAL_BOOTSTRAP_INPUT_OK'
        report_dir = release / 'qualification'
        before = set(report_dir.glob('*.json'))
        self.assertTrue(before)
        refused = subprocess.run(command, cwd=self.workspace,
                                 env=api_env | {'HULL_OPAL_TEST_REJECT_QUALIFICATION': '1'},
                                 input='printf ' + marker + '\n', capture_output=True, text=True, timeout=360)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('status=qualification-required', refused.stderr)
        self.assertIn('synthetic qualification network refusal', refused.stderr)
        self.assertNotIn(marker, refused.stdout)
        self.assertEqual(set(report_dir.glob('*.json')), before)

        qualified = subprocess.run(command, cwd=self.workspace, env=api_env, input='printf ' + marker + '\n',
                                   capture_output=True, text=True, timeout=360)
        self.assertEqual(qualified.returncode, 0, qualified.stdout + qualified.stderr)
        progress = 'running local qualification before starting the session'
        self.assertIn(progress, qualified.stderr)
        self.assertIn(marker, qualified.stdout)
        reports = set(report_dir.glob('*.json')) - before
        self.assertEqual(len(reports), 1)
        report = reports.pop()
        original_evidence = report.read_bytes()
        evidence = json.loads(original_evidence)
        self.assertEqual((evidence['identity']['mode'], evidence['identity']['profile']), ('provider', profile))

        repeated = subprocess.run(command, cwd=self.workspace, env=api_env, input='printf ' + marker + '\n',
                                  capture_output=True, text=True, timeout=360)
        self.assertEqual(repeated.returncode, 0, repeated.stdout + repeated.stderr)
        self.assertIn(marker, repeated.stdout)
        if evidence['reusable']:
            self.assertNotIn(progress, repeated.stderr)
        else:
            self.assertIn(progress, repeated.stderr)
        self.assert_qualification_unchanged(original_evidence, report)

    def test_fresh_provider_new_terminal_rerun_offline_and_failed_update(self):
        # Regression: a caller-owned 0755 root from manual installation is
        # protected but not private. Preserve it without chmod or replacement.
        self.root.mkdir(mode=0o755)
        manual = self.root / 'manual-install-marker'
        manual.write_text('preserve existing installation')
        code, output = self.setup_run('provider', ca=True)
        self.assertEqual(code, 0, output)
        self.assertNotIn('Acknowledge that allowed provider hosts', output)
        self.assertIn('Run Rovo Dev account login now?', output)
        self.assertEqual(self.root.stat().st_mode & 0o777, 0o755)
        self.assertEqual(manual.read_text(), 'preserve existing installation')
        self.assertIn('Sandbox: ready', output)
        self.assertIn('Authentication: pending', output)
        self.assertIn('Sandbox qualification: locally-qualified', output)
        release = (self.root / 'current').resolve()
        reports = list((release / 'qualification').glob('*.json'))
        self.assertEqual(len(reports), 1)
        report = reports[0]
        original_report = report.read_bytes()
        self.assertEqual(json.loads(original_report)['identity']['mode'], 'provider')
        self.assertEqual(json.loads(original_report)['identity']['profile'], REAL_PROFILE.policy_profile('account'))
        self.assertEqual(report.stat().st_mode & 0o777, 0o600)
        first = json.loads((release / 'setup.json').read_text())
        self.tags.add(first['image'])
        self.assertEqual(first['network'], 'provider')
        guard = (release / 'network/bin/hull-egress-guard').read_bytes()
        # No exported wrapper/network settings in this fresh launch environment.
        launch_env = {'PATH': self.env['PATH'], 'HOME': self.env['HOME']}
        result = subprocess.run([str(self.command), '--version'], cwd=self.workspace,
                                env=launch_env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=360)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(LOGIN_GATE, result.stdout + result.stderr)
        self.assertIn('enforced revision=abi3-seccomp-mux-v2', result.stderr)
        self.assertRegex(result.stderr, r'(INFO\[\d+\] Should restart: false|level=info msg="Should restart: false")')
        self.assertNotRegex(result.stderr, r'ERRO\[\d+\] Should restart: false')
        self.assertNotIn('level=error msg="Should restart: false"', result.stderr)
        original_report = report.read_bytes()
        self.check_managed_api_bootstrap(release, launch_env)
        # An otherwise complete candidate with historical proxy readiness must
        # fail smoke before changing the managed current release.
        old_source = self.base / 'old-proxy-source'
        shutil.copytree(release, old_source)
        proxy_source = old_source / 'network/proxy.py'
        original_proxy = proxy_source.read_text()
        mutated_proxy = original_proxy.replace(' tls={ENFORCEMENT}', '')
        self.assertNotEqual(mutated_proxy, original_proxy)
        proxy_source.write_text(mutated_proxy)
        current_proxy = self.proxy_selection.read_text()
        self.proxy_selection.write_text(self.build_proxy(old_source / 'network'))
        old_candidates = set(self.root.joinpath('releases').iterdir())
        code, output = self.setup_run('provider', source=old_source, login_prompt=False)
        self.assertNotEqual(code, 0, output)
        self.assertNotIn('Acknowledge that allowed provider hosts', output)
        self.assertIn('setup incomplete', output)
        self.assertEqual((self.root / 'current').resolve(), release)
        self.assert_qualification_unchanged(original_report, report)
        self.assertEqual(set(self.root.joinpath('releases').iterdir()), old_candidates)
        self.proxy_selection.write_text(current_proxy)
        for line in output.splitlines():
            if 'Prepared runtime image tag: ' in line:
                self.tags.add(line.split('Prepared runtime image tag: ', 1)[1].strip())
        code, output = self.setup_run('provider')
        self.assertEqual(code, 0, output)
        self.assertNotIn('Acknowledge that allowed provider hosts', output)
        second = (self.root / 'current').resolve()
        self.assertNotEqual(release, second)
        self.assertEqual((second / 'network/bin/hull-egress-guard').read_bytes(), guard)
        self.assertNotIn('Packaged guard', output)
        self.assertTrue(release.exists())
        self.assert_qualification_unchanged(original_report, report)
        self.assertTrue(list((second / 'qualification').glob('*.json')))
        code, output = self.setup_run('offline')
        self.assertEqual(code, 0, output)
        self.assertIn('Authentication: not applicable', output)
        active = (self.root / 'current').resolve()
        offline_reports = list((active / 'qualification').glob('*.json'))
        self.assertEqual(len(offline_reports), 1)
        offline_report = offline_reports[0].read_bytes()
        self.assertEqual(json.loads(offline_report)['identity']['mode'], 'offline')
        self.assertEqual((active / 'network/bin/hull-egress-guard').read_bytes(), guard)
        # A reviewed update with an intentionally failing smoke must not activate.
        source = self.base / 'failed-source'
        shutil.copytree(active, source)
        (source / 'setup/smoke.py').write_text('import sys\nsys.exit(42)\n')
        before = set(self.root.joinpath('releases').iterdir())
        code, output = self.setup_run('offline', source=source)
        self.assertNotEqual(code, 0, output)
        self.assertEqual((self.root / 'current').resolve(), active)
        self.assert_qualification_unchanged(offline_report, offline_reports[0])
        self.assertEqual(set(self.root.joinpath('releases').iterdir()), before)
        self.assertFalse((self.root / '.setup.lock').exists())
        # Capture only setup-owned tags from failure reporting for cleanup.
        for line in output.splitlines():
            if 'Prepared runtime image tag: ' in line:
                self.tags.add(line.split('Prepared runtime image tag: ', 1)[1].strip())

    def test_unrestricted_fresh_setup_and_shell(self):
        code, output = self.setup_run('unrestricted')
        self.assertEqual(code, 0, output)
        release = (self.root / 'current').resolve()
        self.assertFalse((release / 'network/bin').exists())
        result = subprocess.run([str(self.command), '--hull-shell'], cwd=self.workspace,
                                env={'PATH': self.env['PATH'], 'HOME': self.env['HOME']},
                                input='printf SETUP_SHELL_OK\n', capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('SETUP_SHELL_OK', result.stdout)
        # Move the managed command through the actual wizard, then verify that
        # no obsolete host entry point is left behind in the former workspace.
        previous_command = self.command
        self.command = self.base / 'relocated-bin/hull-opal'
        code, output = self.setup_run('unrestricted')
        self.assertEqual(code, 0, output)
        self.assertFalse(previous_command.exists())
        result = subprocess.run([str(self.command), '--version'], cwd=previous_command.parent,
                                env={'PATH': self.env['PATH'], 'HOME': self.env['HOME']},
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(LOGIN_GATE, result.stdout + result.stderr)
