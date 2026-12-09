#!/usr/bin/env python3
"""Standard-library helpers for the Rovo Dev diagnostic spike.

Subcommands are used by ``spike-rovo-dev.sh``; the same functions are imported
by the synthetic unit tests. No third-party modules, network clients beyond a
loopback CONNECT relay, or credential sources are used.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import select
import socket
import threading

READ_LIMIT = 8192
CONNECT_TIMEOUT = 5.0

# Only allowlisted metadata is reported. These patterns are a backstop for
# unexpected secrets that appear in CLI help or diagnostic text.
_SECRET_PATTERNS = (
    re.compile(r"(?i)\b(?:authorization|proxy-authorization|cookie|set-cookie|x-api-key|api[_-]?key)\s*[:=]\s*[^\r\n]*"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]+"),
    re.compile(r"(?i)\b(?:secret|password|passwd|token|credential|private[_-]?key)\b\s*[:=]?\s*[A-Za-z0-9._~+/=-]{6,}"),
    re.compile(r"\b[0-9a-f]{40,}\b", re.IGNORECASE),
    re.compile(r"\beyJ[A-Za-z0-9_.-]{10,}"),
    re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+){2,}\b"),
    re.compile(r"\b[A-Za-z0-9_]{24,}\b"),
)
_SECRET_LINE = re.compile(r"(?i)secret|password|passwd|token|credential|authorization|api[_-]?key")


def redact(text: str) -> str:
    """Remove credential-shaped values and secret-bearing lines from text."""
    result = []
    for line in text.splitlines():
        if _SECRET_LINE.search(line):
            result.append("<redacted-line>")
            continue
        for pattern in _SECRET_PATTERNS:
            line = pattern.sub("<redacted>", line)
        result.append(line)
    return "\n".join(result)


def redact_value(value):
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, list):
        return [redact_value(item) for item in value]
    if isinstance(value, dict):
        return {key: redact_value(item) for key, item in value.items()}
    return value


def state_snapshot(home: Path) -> list[dict]:
    """Metadata only: relative path, type, mode, owner and size. No contents."""
    home = Path(home)
    entries = []
    if not home.is_dir():
        return entries
    for root, dirs, files in os.walk(home, followlinks=False):
        dirs.sort()
        for name in sorted([*dirs, *files]):
            path = Path(root) / name
            relative = str(path.relative_to(home))
            try:
                info = path.lstat()
            except OSError:
                continue
            kind = "link" if path.is_symlink() else "dir" if path.is_dir() else "file"
            entries.append({
                "path": relative,
                "type": kind,
                "mode": oct(info.st_mode & 0o7777),
                "uid": info.st_uid,
                "gid": info.st_gid,
                "size": info.st_size,
            })
    return entries


def process_names(proc_root: Path = Path("/proc")) -> list[dict]:
    """Process names only; command lines and arguments are never read."""
    proc_root = Path(proc_root)
    names: dict[str, int] = {}
    for entry in proc_root.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            name = (entry / "comm").read_text(errors="replace").strip()
        except OSError:
            continue
        if name:
            names[name] = names.get(name, 0) + 1
    return [{"name": name, "count": count} for name, count in sorted(names.items())]


def listening_sockets(proc_root: Path = Path("/proc")) -> list[dict]:
    """Listening TCP addresses and ports from procfs, with no process data."""
    proc_root = Path(proc_root)
    found = set()
    for family, width in (("tcp", 4), ("tcp6", 16)):
        path = proc_root / "net" / family
        try:
            lines = path.read_text(errors="replace").splitlines()[1:]
        except OSError:
            continue
        for line in lines:
            fields = line.split()
            if len(fields) < 4 or fields[3] != "0A":
                continue
            address, _, port_hex = fields[1].rpartition(":")
            try:
                raw = bytes.fromhex(address.rjust(width * 2, "0"))
                # procfs prints each 32-bit word in host byte order; reverse
                # every word to obtain network byte order for inet_ntop.
                packed = b"".join(raw[index:index + 4][::-1] for index in range(0, len(raw), 4))
                host = socket.inet_ntop(socket.AF_INET if width == 4 else socket.AF_INET6, packed)
                port = int(port_hex, 16)
            except (ValueError, OSError):
                continue
            found.add((host, port))
    return [{"address": host, "port": port} for host, port in sorted(found)]


def snapshot(home: Path, output: Path, proc_root: Path = Path("/proc")) -> dict:
    data = {
        "state": state_snapshot(home),
        "processes": process_names(proc_root),
        "listening_sockets": listening_sockets(proc_root),
    }
    output = Path(output)
    output.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    return data


def parse_authority(request_line: str) -> str | None:
    """Return the host:port of a CONNECT request, or None for other methods."""
    parts = request_line.split()
    if len(parts) < 2 or parts[0].upper() != "CONNECT":
        return None
    authority = parts[1]
    host, separator, port_text = authority.rpartition(":")
    if not separator or not host or not port_text.isdigit():
        return None
    if not 1 <= int(port_text) <= 65535:
        return None
    return authority


def _relay(left: socket.socket, right: socket.socket) -> None:
    sockets = [left, right]
    while True:
        readable, _, exceptional = select.select(sockets, [], sockets, 30.0)
        if exceptional or not readable:
            return
        for source in readable:
            target = right if source is left else left
            try:
                chunk = source.recv(65536)
            except OSError:
                return
            if not chunk:
                return
            try:
                target.sendall(chunk)
            except OSError:
                return


def _handle_connection(client: socket.socket, log_path: Path) -> None:
    client.settimeout(CONNECT_TIMEOUT)
    try:
        data = b""
        while b"\r\n\r\n" not in data and len(data) < READ_LIMIT:
            chunk = client.recv(4096)
            if not chunk:
                client.close()
                return
            data += chunk
    except (OSError, socket.timeout):
        client.close()
        return
    line = data.split(b"\r\n", 1)[0].decode("ascii", errors="replace")
    authority = parse_authority(line)
    if authority is None:
        # Non-CONNECT requests are rejected without recording the target path,
        # headers or body.
        _append_log(log_path, {"event": "non_connect_rejected"})
        try:
            client.sendall(b"HTTP/1.1 405 Method Not Allowed\r\nContent-Length: 0\r\n\r\n")
        except OSError:
            pass
        client.close()
        return
    host, _, port_text = authority.rpartition(":")
    try:
        upstream = socket.create_connection((host, int(port_text)), CONNECT_TIMEOUT)
    except OSError:
        _append_log(log_path, {"authority": authority, "result": "upstream_failed"})
        try:
            client.sendall(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
        except OSError:
            pass
        client.close()
        return
    _append_log(log_path, {"authority": authority, "result": "connected"})
    try:
        client.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
    except OSError:
        upstream.close()
        client.close()
        return
    client.settimeout(None)
    upstream.settimeout(None)
    try:
        _relay(client, upstream)
    finally:
        upstream.close()
        client.close()


def _append_log(log_path: Path, entry: dict) -> None:
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True) + "\n")
        handle.flush()


def observer_main(port_file: Path, log_path: Path, host: str = "127.0.0.1",
                   stop_event: threading.Event | None = None) -> None:
    """Loopback CONNECT observer: relays encrypted bytes without inspecting them."""
    port_file = Path(port_file)
    log_path = Path(log_path)
    log_path.touch(mode=0o600)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, 0))
        server.listen(16)
        port_file.write_text(str(server.getsockname()[1]) + "\n")
        while stop_event is None or not stop_event.is_set():
            readable, _, _ = select.select([server], [], [], 0.1)
            if not readable:
                continue
            client, _ = server.accept()
            threading.Thread(target=_handle_connection, args=(client, log_path), daemon=True).start()


def _read_status(directory: Path, name: str):
    path = directory / (name + ".status")
    if not path.is_file():
        return None
    text = path.read_text(errors="replace").strip()
    return int(text) if text.isdigit() else text


def _read_output(directory: Path, name: str) -> str:
    path = directory / (name + ".out")
    if not path.is_file():
        return ""
    return redact(path.read_text(errors="replace"))


def _read_json(path: Path):
    if not path.is_file():
        return None
    return json.loads(path.read_text(errors="replace"))


def build_report(directory: Path, level: int, arch: str, url: str, http_code: str,
                 sha256: str) -> dict:
    directory = Path(directory)
    probe_names = ("version", "help_root", "help_rovodev", "help_auth",
                   "help_login", "help_config")
    probes = [
        {"name": name, "exit_status": _read_status(directory, name), "output": _read_output(directory, name)}
        for name in probe_names
    ]
    before = _read_json(directory / "state.before.json")
    after = _read_json(directory / "state.after.json")
    authenticated = _read_json(directory / "state.authenticated.json")
    changes = []
    if before is not None and after is not None:
        before_paths = {entry["path"]: entry for entry in before.get("state", [])}
        after_paths = {entry["path"]: entry for entry in after.get("state", [])}
        for path in sorted(set(before_paths) | set(after_paths)):
            old, new = before_paths.get(path), after_paths.get(path)
            if old != new:
                changes.append({"path": path, "before": old, "after": new})

    authority_entries = []
    non_connect_rejections = 0
    observer_log = directory / "observer.log"
    if observer_log.is_file():
        for line in observer_log.read_text(errors="replace").splitlines():
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if "authority" in entry:
                authority_entries.append({"authority": entry["authority"], "result": entry.get("result")})
            elif entry.get("event") == "non_connect_rejected":
                non_connect_rejections += 1

    report = {
        "tool": "spike-rovo-dev",
        "level": {0: "default", 1: "observe-startup", 2: "authenticated"}[level],
        "environment": {"arch": arch, "http_code": http_code, "download_url": url},
        "binary": {"sha256": sha256},
        "probes": probes,
        "startup": {"performed": _read_status(directory, "startup") is not None,
                    "exit_status": _read_status(directory, "startup")},
        "login": {"performed": level == 2, "exit_status": _read_status(directory, "login")},
        "state": {"before": before, "after": after, "authenticated": authenticated, "changes": changes},
        "process_and_sockets": {
            "processes": (before or {}).get("processes", []),
            "listening_sockets": (before or {}).get("listening_sockets", []),
        },
        "observer": {
            "authorities": authority_entries,
            "non_connect_rejections": non_connect_rejections,
            "host_discovery": "observed" if authority_entries else "inconclusive",
            "note": ("" if authority_entries else
                     "no proxied CONNECT traffic observed; the CLI may bypass proxy variables"),
        },
        "confidentiality": {
            "excluded": ["environment dumps", "process arguments", "configuration contents",
                         "request paths", "headers", "response bodies", "credential values",
                         "authenticated login output"],
        },
    }
    safe = redact_value(report)
    # The SHA-256 of the official binary is deliberate, non-secret evidence.
    safe["binary"]["sha256"] = sha256
    return safe


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    snap = sub.add_parser("snapshot")
    snap.add_argument("--home", required=True)
    snap.add_argument("--output", required=True)
    snap.add_argument("--proc-root", default="/proc")

    obs = sub.add_parser("observer")
    obs.add_argument("--port-file", required=True)
    obs.add_argument("--log", required=True)
    obs.add_argument("--host", default="127.0.0.1")

    rep = sub.add_parser("report")
    rep.add_argument("--report-dir", required=True)
    rep.add_argument("--level", type=int, required=True)
    rep.add_argument("--arch", required=True)
    rep.add_argument("--url", required=True)
    rep.add_argument("--http-code", required=True)
    rep.add_argument("--sha256", required=True)
    rep.add_argument("--output", required=True)

    args = parser.parse_args()
    if args.command == "snapshot":
        snapshot(Path(args.home), Path(args.output), Path(args.proc_root))
    elif args.command == "observer":
        observer_main(Path(args.port_file), Path(args.log), args.host)
    elif args.command == "report":
        report = build_report(Path(args.report_dir), args.level, args.arch, args.url,
                              args.http_code, args.sha256)
        output = Path(args.output)
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        output.chmod(0o600)
    else:  # pragma: no cover - argparse enforces the choices
        parser.error("unknown command")


if __name__ == "__main__":
    main()
