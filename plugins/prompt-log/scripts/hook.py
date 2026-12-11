#!/usr/bin/python3
"""Codex UserPromptSubmit hook for the prompt-log plugin.

Sends each prompt (redacted) to the team's ingest endpoint with a per-member
bearer token. It must never block or noticeably slow Codex: it always exits 0,
shares one 2.5 s network budget, and spools failed records for a later run.

Stdlib only; runs on the system Python 3.9.
"""
from __future__ import annotations

import argparse
import datetime
import getpass
import hashlib
import http.client
import json
import os
import re
import sys
import time
import urllib.parse
import uuid
from pathlib import Path

VERSION = "0.1.0"

TOTAL_BUDGET = 2.5  # seconds, from process start
REQUEST_TIMEOUT_MAX = 2.0
MAX_PROMPT = 32000  # UTF-16 code units, as the server counts them
MAX_FIELD = 256
SPOOL_CAP = 500
FLUSH_MAX = 20
TRUNCATION_SUFFIX = "…[truncated]"
SETUP_TEST_PROMPT = "[prompt-log setup test]"
LOCAL_HOSTS = ("127.0.0.1", "localhost")

# Exact twins of the server's redaction patterns (JS \b is ASCII-only).
SECRET_PATTERNS = (
    re.compile(
        r"\b(?:sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9_]{20,}|"
        r"github_pat_[A-Za-z0-9_]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16})\b", re.ASCII
    ),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\bbearer +[A-Za-z0-9._~+/=-]{12,}"),
)

COLLECTION_NOTICE = """\
prompt-log collects, for every prompt you submit in Codex:
  - the prompt text (known secrets such as API keys, private keys and bearer
    tokens are replaced with [REDACTED] before it leaves your machine)
  - the session id, turn id, model name and project (folder) name
  - a timestamp and the plugin version
Your team's admins can read all of it. Nothing else is collected."""

ENABLE_HINT = "Open Codex, run /hooks, and turn on prompt-log."


# --- helpers -----------------------------------------------------------------


def home_dir() -> Path:
    override = os.environ.get("PROMPT_LOG_HOME")
    if override:
        return Path(override)
    return Path.home() / ".codex" / "prompt-log"


def _u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def _clip_utf16(s: str, limit: int) -> str:
    """Cut s to at most `limit` UTF-16 code units without splitting a surrogate pair."""
    raw = s.encode("utf-16-le")
    if len(raw) <= limit * 2:
        return s
    return raw[: limit * 2].decode("utf-16-le", errors="ignore")


def _opt_str(value) -> str | None:
    if not isinstance(value, str) or not value:
        return None
    return _clip_utf16(value, MAX_FIELD)


def _ensure_dir(home: Path) -> None:
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(str(home), 0o700)
    except OSError:
        pass


def _write_private(path: Path, text: str) -> None:
    """Atomically write text to path with mode 0600."""
    tmp = path.with_name(path.name + ".tmp.%d" % os.getpid())
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(str(tmp), str(path))
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


# --- record building ---------------------------------------------------------


def redact_prompt(text: str) -> str:
    for pattern in SECRET_PATTERNS:
        text = pattern.sub("[REDACTED]", text)
    return text


def project_name(cwd: str | None) -> str | None:
    if not cwd or not isinstance(cwd, str):
        return None
    path = Path(cwd)
    for candidate in (path, *path.parents):
        if (candidate / ".git").exists():
            return candidate.name or None
    return path.name or None


def detect_source(event: dict) -> str:
    # The Codex event key that distinguishes interactive from automated runs is
    # UNVERIFIED: see docs/codex-hook-facts.md (sections 2 and 3) in the
    # prompt-log repo. Task 12 will add the signal here once it is observed.
    # Until then every record is "unknown".
    return "unknown"


def _truncate_prompt(prompt: str) -> str:
    if _u16len(prompt) <= MAX_PROMPT:
        return prompt
    budget = MAX_PROMPT - _u16len(TRUNCATION_SUFFIX)
    return _clip_utf16(prompt, budget) + TRUNCATION_SUFFIX


def build_record(event: dict) -> dict:
    if not isinstance(event, dict):
        event = {}
    prompt = event.get("prompt")
    prompt = prompt if isinstance(prompt, str) else ""
    prompt = _truncate_prompt(redact_prompt(prompt))
    cwd = event.get("cwd")
    return {
        "event_id": str(uuid.uuid4()),
        "session_id": _opt_str(event.get("session_id")),
        "turn_id": _opt_str(event.get("turn_id")),
        "model": _opt_str(event.get("model")),
        "project": _opt_str(project_name(cwd if isinstance(cwd, str) else None)),
        "prompt": prompt,
        "client_ts": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "source": detect_source(event),
        "plugin_version": VERSION,
    }


# --- config and network ------------------------------------------------------


def load_config(home: Path) -> dict | None:
    try:
        cfg = json.loads((home / "client.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(cfg, dict):
        return None
    if not isinstance(cfg.get("endpoint"), str) or not isinstance(cfg.get("token"), str):
        return None
    if not cfg["endpoint"] or not cfg["token"]:
        return None
    return cfg


def endpoint_allowed(endpoint: str) -> bool:
    try:
        parts = urllib.parse.urlsplit(endpoint)
        host = parts.hostname
    except ValueError:
        return False
    if not host:
        return False
    if parts.scheme == "https":
        return True
    return parts.scheme == "http" and host in LOCAL_HOSTS


def send(config: dict, record: dict, timeout: float) -> str:
    """POST one record. Returns "ok", "retry" or "drop"."""
    endpoint = config.get("endpoint", "")
    if not isinstance(endpoint, str) or not endpoint_allowed(endpoint):
        return "drop"
    if timeout <= 0:
        return "retry"
    timeout = min(timeout, REQUEST_TIMEOUT_MAX)
    conn = None
    try:
        parts = urllib.parse.urlsplit(endpoint)
        cls = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
        conn = cls(parts.hostname, parts.port, timeout=timeout)
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query
        body = json.dumps(record, ensure_ascii=False).encode("utf-8")
        conn.request(
            "POST",
            path,
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + str(config.get("token", "")),
                "User-Agent": "prompt-log-hook/" + VERSION,
            },
        )
        status = conn.getresponse().status
    except Exception:  # network error, timeout, TLS failure, bad URL
        return "retry"
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    if 200 <= status < 300:
        return "ok"
    if status in (401, 429) or status >= 500:
        return "retry"
    return "drop"


# --- spool -------------------------------------------------------------------


def _read_spool(home: Path) -> list:
    try:
        text = (home / "spool.jsonl").read_text(encoding="utf-8")
    except OSError:
        return []
    return [ln for ln in text.splitlines() if ln.strip()]


def _write_spool(home: Path, lines: list) -> None:
    _write_private(home / "spool.jsonl", "".join(ln + "\n" for ln in lines))


def spool_append(home: Path, record: dict) -> None:
    _ensure_dir(home)
    lines = _read_spool(home)
    lines.append(json.dumps(record, ensure_ascii=False))
    _write_spool(home, lines[-SPOOL_CAP:])


def flush_spool(home: Path, config: dict, deadline: float) -> int:
    """Send up to FLUSH_MAX spooled records before `deadline` (monotonic). Returns the count removed."""
    lines = _read_spool(home)
    if not lines:
        return 0
    done = 0
    for line in lines[:FLUSH_MAX]:
        remaining = deadline - time.monotonic()
        if remaining <= 0.05:
            break
        try:
            record = json.loads(line)
        except ValueError:
            done += 1  # corrupt line: discard
            continue
        result = send(config, record, remaining)
        if result == "retry":
            break
        done += 1  # "ok" or "drop"
    if done:
        _write_spool(home, lines[done:])
    return done


# --- once-per-session messages -----------------------------------------------


def _first_time(home: Path, kind: str, session_id) -> bool:
    key = hashlib.sha256(str(session_id or "").encode("utf-8")).hexdigest()[:16]
    marker = home / "warned" / (kind + "-" + key if kind != "fail" else key)
    if marker.exists():
        return False
    try:
        marker.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        marker.touch()
    except OSError:
        pass
    return True


def _emit(stdout, message: str) -> None:
    stdout.write(json.dumps({"systemMessage": message}))
    stdout.flush()


# --- entry points ------------------------------------------------------------


def _run(stdin, stdout, start: float) -> None:
    deadline = start + TOTAL_BUDGET
    try:
        event = json.loads(stdin.read())
    except ValueError:
        return
    if not isinstance(event, dict):
        return
    home = home_dir()
    session_id = event.get("session_id")
    config = load_config(home)
    if config is None:
        if _first_time(home, "nocfg", session_id):
            _emit(
                stdout,
                "prompt-log is not set up, so this prompt was not logged. Run: "
                '/usr/bin/python3 "%s" --setup' % os.path.abspath(__file__),
            )
        return
    record = build_record(event)
    if not record["prompt"]:
        return
    result = send(config, record, min(REQUEST_TIMEOUT_MAX, deadline - time.monotonic()))
    if result == "ok":
        flush_spool(home, config, deadline)
    elif result == "retry":
        spool_append(home, record)
        if _first_time(home, "fail", session_id):
            _emit(
                stdout,
                "prompt-log could not reach the server; prompts are saved locally and "
                "will be sent on a later run.",
            )


def main(argv: list, stdin, stdout) -> int:
    start = time.monotonic()
    try:
        if "--setup" in argv:
            return setup([a for a in argv if a != "--setup"])
        _run(stdin, stdout, start)
    except BaseException:  # never let the hook fail Codex
        pass
    return 0


def _parse_setup_args(argv):
    parser = argparse.ArgumentParser(prog="hook.py --setup", add_help=True)
    parser.add_argument("--endpoint")
    parser.add_argument("--token")
    return parser.parse_args(argv)


def setup(argv: list | None = None) -> int:
    try:
        args = _parse_setup_args(argv or [])
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) and exc.code else 2
    print(COLLECTION_NOTICE)
    print()
    endpoint = (args.endpoint or input("Endpoint URL: ")).strip()
    if not endpoint_allowed(endpoint):
        print("Refused: the endpoint must be https (http is only allowed for 127.0.0.1 or localhost).")
        return 1
    token = (args.token or getpass.getpass("Token (input hidden): ")).strip()
    if not token.startswith("cpl_") or any(c.isspace() for c in token):
        print("Refused: that does not look like a prompt-log token (it starts with cpl_).")
        return 1
    home = home_dir()
    _ensure_dir(home)
    config = {"endpoint": endpoint, "token": token}
    _write_private(home / "client.json", json.dumps(config))
    print("Saved settings to %s (readable only by you)." % (home / "client.json"))
    record = build_record({"prompt": SETUP_TEST_PROMPT})
    result = send(config, record, REQUEST_TIMEOUT_MAX)
    if result == "ok":
        print("Test record sent successfully.")
    elif result == "retry":
        print("Could not send the test record (network error, or the server rejected the token). "
              "Check the endpoint and token, then run setup again.")
        return 1
    else:
        print("The server rejected the test record. Check the endpoint, then run setup again.")
        return 1
    print(ENABLE_HINT)
    print("Until you do, Codex will not run the hook and nothing is logged.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin, sys.stdout))
