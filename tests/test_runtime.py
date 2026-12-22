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
import tempfile
import unittest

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

    def test_shell_mode_is_independent_of_the_application(self):
        result = self.run_app('--hull-shell', '-c', 'printf shell-ok')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('shell-ok', result.stdout)

    def test_openspec_is_not_bundled_in_the_image(self):
        result = self.run_app('--hull-shell', '-c', '! command -v openspec')
        self.assertEqual(result.returncode, 0, result.stderr)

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

    def test_shared_acli_config_is_writable_and_image_home_is_clean(self):
        sentinel = secrets.token_hex(8)
        result = self.run_app('--hull-shell', '-c',
                              'set -eu\n'
                              'test -x /hull-home/.config\n'
                              'test -d /hull-home/.config/acli\n'
                              'test -w /hull-home/.config/acli\n'
                              f'printf %s {sentinel} > /hull-home/.config/acli/.runtime-sentinel\n'
                              'test ! -e /hull-home/.npm\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        host_acli = self.home / '.config/acli'
        self.assertEqual((host_acli / '.runtime-sentinel').read_text(), sentinel)

    def test_acli_plugin_guest_cache_is_writable_executable_and_warm(self):
        marker = secrets.token_hex(8)
        script = (
            'set -eu\n'
            'test -x /hull-home/.local\n'
            'test -x /hull-home/.local/share\n'
            'test -d /hull-home/.local/share/acli\n'
            'test -w /hull-home/.local/share/acli\n'
            'for path in /tmp /hull-home; do\n'
            '    options=$(findmnt --noheadings --output OPTIONS --target "$path")\n'
            '    [[ ",$options," == *",noexec,"* ]]\n'
            'done\n'
            '[[ "$(findmnt --noheadings --output FSTYPE --target /hull-home)" != tmpfs ]]\n'
            'plugin_options=$(findmnt --noheadings --output OPTIONS --target /hull-home/.local/share/acli)\n'
            '[[ ",$plugin_options," != *",noexec,"* ]]\n'
            f'printf %s {marker} > /hull-home/.local/share/acli/.runtime-plugin-sentinel\n'
            'plugin_exec=/hull-home/.local/share/acli/.runtime-plugin-exec\n'
            'printf "#!/bin/sh\\nprintf plugin-ok\\n" > "$plugin_exec"\n'
            'chmod 700 "$plugin_exec"\n'
            '[[ "$("$plugin_exec")" == plugin-ok ]]\n'
            'rm -f "$plugin_exec"\n'
        )
        result = self.run_app('--hull-shell', '-c', script)
        self.assertEqual(result.returncode, 0, result.stderr)
        # The plugin runtime lives in the project's native guest cache, never in host state.
        self.assertFalse((self.home / '.local/share/acli').exists())
        cache_root = Path(self.env.get('XDG_CACHE_HOME') or self.home / '.cache') / 'hull/projects'
        sentinels = list(cache_root.glob('*/shared/dirs/*/.runtime-plugin-sentinel'))
        self.assertEqual([path.read_text() for path in sentinels], [marker])
        self.assertFalse(list(cache_root.glob('*/shared/dirs/*/.runtime-plugin-exec')))
        # A later session of the same project finds the cache warm.
        result = self.run_app('--hull-shell', '-c',
                              f'test "$(cat /hull-home/.local/share/acli/.runtime-plugin-sentinel)" = {marker}')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_global_skills_are_read_only_only_on_exact_opt_in(self):
        (self.home / '.agents').mkdir()
        (self.home / '.agents/marker').write_text('readonly')
        result = self.run_app('--hull-shell', '-c', 'test ! -e "$HOME/.agents"')
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_app('--hull-shell', '-c',
                              'test "$(cat "$HOME/.agents/marker")" = readonly\n'
                              '! touch "$HOME/.agents/write"', HULL_OPAL_AGENTS_DIR='1')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_owned_cleanup_leaves_no_session(self):
        result = self.run_app('--hull-shell', '-c', 'true')
        self.assertEqual(result.returncode, 0, result.stderr)

        prefix = re.sub(r'[^a-zA-Z0-9_.-]+', '-', self.project.name).strip('.-') or 'hull-opal'
        listing = subprocess.run(['podman', 'ps', '--all', '--filter', 'label=io.hull-opal.session',
                                  '--format', '{{.Names}}'], env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(listing.returncode, 0, listing.stderr)
        self.assertEqual([name for name in listing.stdout.splitlines() if name.startswith(prefix + '-')], [])


if __name__ == '__main__':
    unittest.main()
