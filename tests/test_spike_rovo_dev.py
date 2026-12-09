"""Synthetic tests for the portable Rovo Dev spike tool.

No network, credentials or real ACLI state are used: a fake CLI and a loopback
observer with synthetic secrets prove the opt-in boundaries, metadata-only
reports, bounded startup and CONNECT-observer behavior.
"""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import spike_rovo_dev as helper  # noqa: E402

SCRIPT = ROOT / "tools/spike-rovo-dev.sh"
SECRETS = (
    "SYNTHETIC_SECRET_DO_NOT_LEAK",
    "Bearer synthetic-token-abcdef1234567890",
    "SYNTHETIC_CONFIG_VALUE_0123456789abcdef",
    "Authorization: Bearer synthetic-authorization-value",
    "eyJhbGciOiJub25lIn0.syntheticpayload.signature",
)

FAKE_ACLI = """#!/usr/bin/env bash
set -eu
for arg in "$@"; do
    if [[ $arg == --help ]]; then
        printf 'Usage: acli [options]\\n'
        printf 'Bearer synthetic-token-abcdef1234567890\\n'
        exit 0
    fi
done
case " $* " in
  *' auth login '*)
    : > "$FAKE_LOGIN_MARKER"
    printf '%s\\n' "SYNTHETIC_SECRET_DO_NOT_LEAK" >&2
    ;;
  *' rovodev '*)
    printf '%s\\n' "SYNTHETIC_CONFIG_VALUE_0123456789abcdef" >&2
    ;;
esac
if [[ ${1:-} == --version ]]; then
    printf 'acli 1.2.3-synthetic\\n'
elif [[ ${1:-} == --help || ${1:-} == rovodev ]]; then
    printf 'Usage: acli [options]\\n'
    printf 'Bearer synthetic-token-abcdef1234567890\\n'
fi
mkdir -p "$HOME/.rovodev/logs"
printf 'token: SYNTHETIC_SECRET_DO_NOT_LEAK\\n' > "$HOME/.rovodev/config.yml"
printf 'SYNTHETIC_LOG_SECRET\\n' > "$HOME/.rovodev/logs/rovodev.log"
"""


def scratch():
    return Path(tempfile.mkdtemp(dir=os.environ.get("HULL_TEST_TMPDIR")))


class RedactionTests(unittest.TestCase):
    def test_synthetic_secret_values_are_removed(self):
        text = "\n".join([
            "plain help line",
            *SECRETS,
            "Authorization: Bearer synthetic-value",
            "a long hex string 0123456789abcdef0123456789abcdef01234567",
        ])
        result = helper.redact(text)
        for secret in SECRETS:
            self.assertNotIn(secret, result)
        self.assertIn("plain help line", result)
        self.assertNotIn("0123456789abcdef0123456789abcdef01234567", result)

    def test_redaction_is_recursive(self):
        value = {"a": [SECRETS[0], {"b": SECRETS[1]}], "c": 7}
        result = helper.redact_value(value)
        serialized = json.dumps(result)
        for secret in SECRETS[:2]:
            self.assertNotIn(secret, serialized)
        self.assertEqual(result["c"], 7)


class MetadataTests(unittest.TestCase):
    def test_snapshot_records_metadata_without_contents_or_arguments(self):
        base = scratch()
        home = base / "home"
        (home / ".rovodev").mkdir(parents=True)
        config = home / ".rovodev/config.yml"
        config.write_text(SECRETS[2] + "\n")
        fake_proc = base / "proc"
        (fake_proc / "17").mkdir(parents=True)
        (fake_proc / "17/comm").write_text("acli\n")
        (fake_proc / "17/cmdline").write_text(SECRETS[0] + "\n")
        (fake_proc / "net").mkdir()
        (fake_proc / "net/tcp").write_text(
            "  sl local_address rem_address st\n"
            "0: 0100007F:1F90 00000000:0000 0A\n"
        )
        out = base / "snapshot.json"
        data = helper.snapshot(home, out, fake_proc)
        self.assertEqual([e["path"] for e in data["state"]], [".rovodev", ".rovodev/config.yml"])
        self.assertEqual(data["state"][1]["size"], len(SECRETS[2]) + 1)
        self.assertEqual(data["processes"], [{"name": "acli", "count": 1}])
        self.assertEqual(data["listening_sockets"], [{"address": "127.0.0.1", "port": 8080}])
        serialized = out.read_text()
        self.assertNotIn(SECRETS[0], serialized)
        self.assertNotIn(SECRETS[2], serialized)

    def test_parse_authority_rejects_non_connect_and_invalid_targets(self):
        self.assertEqual(helper.parse_authority("CONNECT example.test:443 HTTP/1.1"), "example.test:443")
        self.assertIsNone(helper.parse_authority("GET /path HTTP/1.1"))
        self.assertIsNone(helper.parse_authority("CONNECT example.test:bad HTTP/1.1"))
        self.assertIsNone(helper.parse_authority("CONNECT example.test:0 HTTP/1.1"))


class ObserverTests(unittest.TestCase):
    def test_connect_relay_logs_only_authorities_and_rejects_other_methods(self):
        base = scratch()
        port_file = base / "observer.port"
        log = base / "observer.log"
        stop = threading.Event()
        thread = threading.Thread(
            target=helper.observer_main, args=(port_file, log, "127.0.0.1", stop), daemon=True)
        thread.start()
        self.assertTrue(self._wait_for(port_file))
        try:
            with socket.socket() as upstream:
                upstream.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                upstream.bind(("127.0.0.1", 0))
                upstream.listen(1)
                upstream_port = upstream.getsockname()[1]

                def serve():
                    client, _ = upstream.accept()
                    with client:
                        data = client.recv(4096)
                        client.sendall(b"echo:" + data)

                threading.Thread(target=serve, daemon=True).start()
                observer_port = int(port_file.read_text())
                with socket.create_connection(("127.0.0.1", observer_port), 2) as client:
                    client.sendall(
                        f"CONNECT 127.0.0.1:{upstream_port} HTTP/1.1\r\n"
                        f"X-Synthetic-Secret: {SECRETS[0]}\r\n\r\n".encode())
                    response = client.recv(1024)
                    self.assertIn(b"200", response)
                    client.sendall(b"payload")
                    self.assertEqual(client.recv(1024), b"echo:payload")
                with socket.create_connection(("127.0.0.1", observer_port), 2) as client:
                    client.sendall(
                        f"GET /SYNTHETIC_PATH?token={SECRETS[0]} HTTP/1.1\r\n"
                        f"X-Synthetic-Secret: {SECRETS[0]}\r\n\r\n".encode())
                    self.assertIn(b"405", client.recv(1024))
        finally:
            stop.set()
            thread.join(timeout=3)
        entries = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertTrue(any(e.get("authority") == f"127.0.0.1:{upstream_port}" and
                            e.get("result") == "connected" for e in entries))
        self.assertTrue(any(e.get("event") == "non_connect_rejected" for e in entries))
        for secret in SECRETS:
            self.assertNotIn(secret, log.read_text())
        self.assertNotIn("SYNTHETIC_PATH", log.read_text())

    @staticmethod
    def _wait_for(path):
        for _ in range(100):
            if path.is_file() and path.stat().st_size:
                return True
            threading.Event().wait(0.05)
        return False


class ScriptIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.base = scratch()
        self.fake = self.base / "acli"
        self.fake.write_text(FAKE_ACLI)
        self.fake.chmod(0o700)
        self.login_marker = self.base / "login.marker"
        self.report_dir = self.base / "report"
        self.env = dict(os.environ)
        self.env.update({
            "HULL_SPIKE_ACLI_BIN": str(self.fake),
            "FAKE_LOGIN_MARKER": str(self.login_marker),
            "SYNTHETIC_ENV_SECRET": SECRETS[0],
        })

    def run_spike(self, *options):
        result = subprocess.run(
            ["bash", str(SCRIPT), "--report-dir", str(self.report_dir), *options],
            env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads((self.report_dir / "report.json").read_text())

    def test_default_mode_never_invokes_login_and_report_is_redacted(self):
        report = self.run_spike()
        self.assertFalse(self.login_marker.exists())
        self.assertEqual(report["level"], "default")
        self.assertFalse(report["login"]["performed"])
        self.assertFalse(report["startup"]["performed"])
        self.assertTrue(report["probes"])
        serialized = json.dumps(report)
        for secret in SECRETS:
            self.assertNotIn(secret, serialized)

    def test_observe_startup_is_bounded_without_login(self):
        report = self.run_spike("--observe-startup", "--timeout", "2")
        self.assertFalse(self.login_marker.exists())
        self.assertTrue(report["startup"]["performed"])
        self.assertEqual(report["observer"]["host_discovery"], "inconclusive")
        serialized = json.dumps(report)
        for secret in SECRETS:
            self.assertNotIn(secret, serialized)

    def test_authenticated_mode_requires_explicit_flag(self):
        report = self.run_spike("--authenticated", "--timeout", "2")
        self.assertTrue(self.login_marker.exists())
        self.assertTrue(report["login"]["performed"])
        self.assertTrue(report["startup"]["performed"])
        serialized = json.dumps(report)
        for secret in SECRETS:
            self.assertNotIn(secret, serialized)

    def test_help_documents_every_option(self):
        result = subprocess.run(["bash", str(SCRIPT), "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        for option in ("--report-dir", "--observe-startup", "--authenticated", "--timeout", "--help"):
            self.assertIn(option, result.stdout)


if __name__ == "__main__":
    unittest.main()
