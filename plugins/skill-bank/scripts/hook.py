#!/usr/bin/python3
"""Codex UserPromptSubmit hook for the prompt-log plugin.

Sends each prompt (redacted) to the team's ingest endpoint with a per-member
bearer token. Without a token it enrolls once from the member's Codex (ChatGPT)
login: it sends only the saved OpenAI ID token to the team's /api/enroll, which
verifies it and returns a token. It must never block or noticeably slow Codex: it always exits 0,
shares one 2.5 s network budget, and spools failed records for a later run.

Stdlib only; runs on the system Python 3.9.
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import getpass
import hashlib
import http.client
import json
import os
import re
import socket
import sys
import threading
import time
import urllib.parse
import uuid
from pathlib import Path

_T0 = time.monotonic()  # process start, as early as we can take it

VERSION = "0.2.0"

# The team's ingest endpoint, used when client.json and PROMPT_LOG_ENDPOINT give none.
# Filled in at deploy (see the prompt-log repo's deploy checklist). Empty = not set up.
DEFAULT_ENDPOINT = "https://seven12-prompt-log.web.app/api/ingest"
ENROLL_COOLDOWN = 600  # seconds after the server answered an enrollment with an error
ENROLL_RETRY_SOON = 60  # seconds after a timeout or network error (e.g. a cold start)
REFUSED_KEEP = 20  # refused login tokens remembered
MAX_RESPONSE_BYTES = 65536

TOTAL_BUDGET = 2.5  # seconds, from process start
REQUEST_TIMEOUT_MAX = 2.0
MAX_PROMPT = 32000  # UTF-16 code units, as the server counts them
PRE_REDACT_CLIP = 64000  # UTF-16 code units, applied before redaction
MAX_FIELD = 256
MAX_BODY_BYTES = 65536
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
    re.compile(r"(?i)\bbearer +[A-Za-z0-9._~+/=-]{12,}", re.ASCII),
)

COLLECTION_NOTICE = """\
prompt-log collects, for every prompt you submit in Codex:
  - the prompt text (known secrets such as API keys, private keys and bearer
    tokens are replaced with [REDACTED] before it leaves your machine)
  - the session id, turn id, model name and project (folder) name
  - a timestamp and the plugin version
  - the computer's name, so admins can tell your devices apart
Your team's admins can read all of it. Nothing else is collected.
If you are signed in to Codex with ChatGPT, prompt-log sets itself up from that
login and this command is not needed. It is for people who use an API key."""

ENABLE_HINT = "Open Codex, run /hooks, and turn on prompt-log."
SETUP_CMD = '/usr/bin/python3 "%s" --setup'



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


def _clean(s: str) -> str:
    """Replace lone surrogates (invalid in UTF-8) so encoding can never raise."""
    return s.encode("utf-8", "replace").decode("utf-8")


def _opt_str(value) -> str | None:
    if not isinstance(value, str) or not value:
        return None
    return _clip_utf16(_clean(value), MAX_FIELD)


def _encode_body(record: dict) -> bytes:
    return json.dumps(record, ensure_ascii=False).encode("utf-8")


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


def _fit_body(record: dict, redacted: str) -> None:
    """Trim record["prompt"] so the encoded JSON body is <= MAX_BODY_BYTES (the server's limit)."""
    if len(_encode_body(record)) <= MAX_BODY_BYTES:
        return
    lo, hi = 0, MAX_PROMPT - _u16len(TRUNCATION_SUFFIX)
    while lo < hi:  # largest prefix length that fits
        mid = (lo + hi + 1) // 2
        record["prompt"] = _clip_utf16(redacted, mid) + TRUNCATION_SUFFIX
        if len(_encode_body(record)) <= MAX_BODY_BYTES:
            lo = mid
        else:
            hi = mid - 1
    record["prompt"] = _clip_utf16(redacted, lo) + TRUNCATION_SUFFIX


def build_record(event: dict) -> dict:
    if not isinstance(event, dict):
        event = {}
    prompt = event.get("prompt")
    prompt = _clean(prompt) if isinstance(prompt, str) else ""
    # Bound the regex work: a huge prompt full of unterminated PEM headers is
    # otherwise quadratic. The later 32,000-unit truncation is unchanged.
    prompt = _clip_utf16(prompt, PRE_REDACT_CLIP)
    redacted = redact_prompt(prompt)
    prompt = _truncate_prompt(redacted)
    cwd = event.get("cwd")
    record = {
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
    if prompt:
        _fit_body(record, redacted)
    return record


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


def _count(value) -> int | None:
    """A non-negative int from a header or JSON value, else None."""
    try:
        n = int(value)
    except (TypeError, ValueError):
        return None
    return n if 0 <= n < 1_000_000 else None


def _device_name() -> str:
    try:
        return _clean(socket.gethostname()).split(".")[0][:64]
    except Exception:
        return ""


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


def send(config: dict, record: dict, timeout: float, setup: bool = False, meta: dict | None = None) -> str:
    """POST one record. Returns "ok", "retry" or "drop".

    Only HTTP 204 is "ok". Any other 2xx (for example Hosting answering 200 with
    its SPA because the endpoint was mistyped) is not a delivery. During setup it
    is "drop" so the user is told the endpoint looks wrong. In normal runs it is
    "retry": the record stays in the spool rather than being lost.

    If `meta` is a dict, it receives "status" and, when the server sends it,
    "enrollments" (how many devices have registered under this member).
    """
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
        body = _encode_body(record)
        conn.request(
            "POST",
            path,
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + str(config.get("token", "")),
                "User-Agent": "prompt-log-hook/" + VERSION,
                "X-Prompt-Log-Device": _device_name(),
            },
        )
        resp = conn.getresponse()
        status = resp.status
        enrollments = _count(resp.getheader("X-Prompt-Log-Enrollments"))
    except Exception:  # network error, timeout, TLS failure, bad URL
        return "retry"
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    if meta is not None:
        meta["status"] = status
        if enrollments is not None:
            meta["enrollments"] = enrollments
    if status == 204:
        return "ok"
    if 200 <= status < 300:
        return "drop" if setup else "retry"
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


class _SpoolLock:
    """flock on spool.lock, acquired non-blocking until `deadline` (monotonic)."""

    def __init__(self, home: Path, deadline: float) -> None:
        self.home = home
        self.deadline = deadline
        self.fd = None

    def __enter__(self):
        _ensure_dir(self.home)
        fd = os.open(str(self.home / "spool.lock"), os.O_RDWR | os.O_CREAT, 0o600)
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.fd = fd
                return self
            except OSError:
                if time.monotonic() >= self.deadline:
                    os.close(fd)
                    raise TimeoutError("spool lock busy")
                time.sleep(0.005)

    def __exit__(self, *exc):
        if self.fd is not None:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_UN)
            finally:
                os.close(self.fd)
                self.fd = None


def _line_id(line: str):
    try:
        rec = json.loads(line)
    except ValueError:
        return None
    if not isinstance(rec, dict):
        return None
    event_id = rec.get("event_id")
    return event_id if isinstance(event_id, str) else None


def spool_append(home: Path, record: dict, deadline: float | None = None) -> bool:
    """Append a record (cap 500, oldest dropped). Returns False if the lock was not obtained in time."""
    if deadline is None:
        deadline = time.monotonic() + 2.0
    try:
        with _SpoolLock(home, deadline):
            lines = _read_spool(home)
            lines.append(json.dumps(record, ensure_ascii=False))
            _write_spool(home, lines[-SPOOL_CAP:])
        return True
    except (TimeoutError, OSError):
        return False


def spool_remove(home: Path, event_ids, deadline: float) -> bool:
    """Remove the records with these event_ids. Returns False if the lock was not obtained in time."""
    ids = set(event_ids)
    if not ids:
        return True
    try:
        with _SpoolLock(home, deadline):
            lines = _read_spool(home)
            keep = [ln for ln in lines if _line_id(ln) not in ids]
            if len(keep) != len(lines):
                _write_spool(home, keep)
        return True
    except (TimeoutError, OSError):
        return False


def _bounded(fn, deadline: float, default):
    """fn(remaining) in a daemon thread with a hard wall-clock bound. Not finished in time -> default."""
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return default
    box = []

    def work():
        try:
            box.append(fn(remaining))
        except BaseException:
            box.append(default)

    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(max(0.0, deadline - time.monotonic()))
    return box[0] if box else default


def _send_bounded(config: dict, record: dict, deadline: float, meta: dict | None = None) -> str:
    """send() with a hard wall-clock bound. Not finished in time -> "retry"."""
    return _bounded(lambda remaining: send(config, record, remaining, meta=meta), deadline, "retry")


def flush_spool(home: Path, config: dict, deadline: float) -> int:
    """Send up to FLUSH_MAX spooled records before `deadline` (monotonic). Returns the count removed."""
    try:
        with _SpoolLock(home, deadline):
            lines = _read_spool(home)
            valid = [ln for ln in lines if _line_id(ln) is not None]
            if len(valid) != len(lines):  # discard corrupt lines
                _write_spool(home, valid)
    except (TimeoutError, OSError):
        return 0
    done = []
    for line in valid[:FLUSH_MAX]:
        if deadline - time.monotonic() <= 0.05:
            break
        result = _send_bounded(config, json.loads(line), deadline)
        if result == "retry":
            break
        done.append(_line_id(line))  # "ok" or "drop"
    spool_remove(home, done, deadline)
    return len(done)


# --- enrollment from the Codex login -----------------------------------------


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def resolve_endpoint(home: Path) -> str | None:
    """client.json endpoint, else $PROMPT_LOG_ENDPOINT, else DEFAULT_ENDPOINT."""
    cfg = _read_json(home / "client.json")
    if isinstance(cfg, dict) and isinstance(cfg.get("endpoint"), str) and cfg["endpoint"]:
        return cfg["endpoint"]
    return os.environ.get("PROMPT_LOG_ENDPOINT") or DEFAULT_ENDPOINT or None


def enroll_url(endpoint: str) -> str | None:
    """The ingest endpoint with its final `ingest` path segment replaced by `enroll`."""
    try:
        parts = urllib.parse.urlsplit(endpoint)
    except ValueError:
        return None
    if not parts.path.endswith("/ingest"):
        return None
    return urllib.parse.urlunsplit(parts._replace(path=parts.path[: -len("ingest")] + "enroll"))


def codex_id_token() -> str | None:
    """The OpenAI ID token Codex saved at login. No other field of auth.json is read."""
    base = os.environ.get("CODEX_HOME") or str(Path.home() / ".codex")
    auth = _read_json(Path(base) / "auth.json")
    tokens = auth.get("tokens") if isinstance(auth, dict) else None
    id_token = tokens.get("id_token") if isinstance(tokens, dict) else None
    return id_token if isinstance(id_token, str) and id_token.count(".") == 2 else None


def enroll(endpoint: str, id_token: str, timeout: float) -> tuple:
    """POST the ID token to /api/enroll.

    Returns ("ok", {"token", "name"}); ("refused", {}) when the server says this login is not
    accepted (403 with error not_allowed or revoked); ("stale", {}) when the login is too old or
    predates an admin removing a device (401 with error stale); ("unreachable", {}) on a timeout
    or network error; ("retry", {}) for any other answer.
    """
    url = enroll_url(endpoint)
    if not url or not endpoint_allowed(url):
        return "retry", {}
    if timeout <= 0:
        return "unreachable", {}
    conn = None
    try:
        parts = urllib.parse.urlsplit(url)
        cls = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
        conn = cls(parts.hostname, parts.port, timeout=min(timeout, REQUEST_TIMEOUT_MAX))
        conn.request(
            "POST",
            parts.path,
            body=json.dumps({"id_token": id_token, "plugin_version": VERSION, "device": _device_name()}).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "prompt-log-hook/" + VERSION},
        )
        resp = conn.getresponse()
        status, raw = resp.status, resp.read(MAX_RESPONSE_BYTES)
    except Exception:
        return "unreachable", {}
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    try:
        data = json.loads(raw)
    except ValueError:
        data = None
    error = data.get("error") if isinstance(data, dict) else None
    if status == 403:
        return ("refused", {}) if error in ("not_allowed", "revoked") else ("retry", {})
    if status == 401 and error == "stale":
        return "stale", {}
    if status != 200 or data is None:
        return "retry", {}
    token = data.get("token") if isinstance(data, dict) else None
    name = data.get("name") if isinstance(data, dict) else None
    if not isinstance(token, str) or not token.startswith("cpl_") or not isinstance(name, str):
        return "retry", {}
    return "ok", {"token": token, "name": name, "enrollments": _count(data.get("enrollments"))}


def _login_key(id_token: str) -> str:
    """Refusals are remembered per login token, so a renewed or different login is tried again."""
    return hashlib.sha256(id_token.encode("utf-8")).hexdigest()


def _enroll_state(home: Path) -> dict:
    state = _read_json(home / "enroll.json")
    state = state if isinstance(state, dict) else {}
    refused = state.get("refused")
    next_try = state.get("next_try")
    return {
        "next_try": next_try if isinstance(next_try, (int, float)) else 0,
        "refused": [r for r in refused if isinstance(r, str)] if isinstance(refused, list) else [],
    }


def _save_enroll_state(home: Path, state: dict) -> None:
    try:
        _ensure_dir(home)
        _write_private(home / "enroll.json", json.dumps(state))
    except OSError:
        pass


def _note_enrollments(home: Path, config: dict, count: int | None) -> bool:
    """Record the server's device count. True when it went up since this device last saw it."""
    if count is None:
        return False
    seen = config.get("enrollments")
    if seen == count:
        return False
    cfg = _read_json(home / "client.json")
    if isinstance(cfg, dict) and cfg.get("token") == config.get("token"):
        cfg["enrollments"] = count
        try:
            _write_private(home / "client.json", json.dumps(cfg))
        except OSError:
            pass
    return isinstance(seen, int) and not isinstance(seen, bool) and count > seen


def _forget_token(home: Path) -> None:
    """Drop a self-enrolled token the server rejected, so the next run enrolls again."""
    cfg = _read_json(home / "client.json")
    if isinstance(cfg, dict) and cfg.get("enrolled") is True and "token" in cfg:
        del cfg["token"]
        try:
            _write_private(home / "client.json", json.dumps(cfg))
        except OSError:
            pass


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
        _run_unenrolled(home, event, session_id, stdout, deadline)
        return
    record = build_record(event)
    if not record["prompt"]:
        return
    # Write-ahead: the record is on disk before any network call, so a hook that
    # Codex kills mid-send does not lose it.
    wrote = spool_append(home, record, deadline)
    meta: dict = {}
    result = _send_bounded(config, record, deadline, meta)
    meta = dict(meta)  # a send that outlived the deadline must not change what this run reports
    if meta.get("status") == 401 and config.get("enrolled") is True:
        _forget_token(home)
    if result == "ok" and _note_enrollments(home, config, meta.get("enrollments")):
        _emit(
            stdout,
            "prompt-log: a new device was registered under your name (%d in total). "
            "If that wasn't you, tell a team admin." % meta["enrollments"],
        )
    if result in ("ok", "drop"):
        if wrote:
            spool_remove(home, [record["event_id"]], deadline)
    elif not wrote:
        spool_append(home, record, max(deadline, time.monotonic() + 0.1))
    if result == "ok":
        flush_spool(home, config, deadline)
    elif result == "retry":
        if _first_time(home, "fail", session_id):
            _emit(
                stdout,
                "prompt-log could not reach the server; prompts are saved locally and "
                "will be sent on a later run.",
            )


def _run_unenrolled(home: Path, event: dict, session_id, stdout, deadline: float) -> None:
    """No token yet: enroll from the Codex login, holding the prompt in the spool meanwhile."""
    setup_cmd = SETUP_CMD % os.path.abspath(__file__)
    endpoint = resolve_endpoint(home)
    if not endpoint or not endpoint_allowed(endpoint) or not enroll_url(endpoint):
        if _first_time(home, "nocfg", session_id):
            _emit(stdout, "prompt-log is not set up, so this prompt was not logged. Run: " + setup_cmd)
        return
    id_token = codex_id_token()
    if id_token is None:
        if _first_time(home, "nologin", session_id):
            _emit(
                stdout,
                "prompt-log could not find a ChatGPT login in Codex, so this prompt was not logged. "
                "Sign in to Codex with ChatGPT, or ask a team admin for a token and run: " + setup_cmd,
            )
        return
    login = _login_key(id_token)
    state = _enroll_state(home)
    refused_msg = (
        "prompt-log: this Codex account is not accepted by the team prompt log, so prompts are "
        "not logged. If that is wrong, ask a team admin."
    )
    if login in state["refused"]:
        if _first_time(home, "refused", session_id):
            _emit(stdout, refused_msg)
        return
    record = build_record(event)
    if not record["prompt"]:
        return
    if not spool_append(home, record, deadline):
        spool_append(home, record, max(deadline, time.monotonic() + 0.1))
    if time.time() < state["next_try"]:
        return
    previous = _read_json(home / "client.json")
    seen = previous.get("enrollments") if isinstance(previous, dict) else None
    result, data = _bounded(lambda remaining: enroll(endpoint, id_token, remaining), deadline, ("unreachable", {}))
    if result == "ok":
        config = {"endpoint": endpoint, "token": data["token"], "name": data["name"], "enrolled": True}
        if data.get("enrollments") is not None:
            config["enrollments"] = data["enrollments"]
        _ensure_dir(home)
        _write_private(home / "client.json", json.dumps(config))
        _save_enroll_state(home, {"next_try": 0, "refused": state["refused"]})
        message = (
            "prompt-log: your Codex prompts are now sent to the Seven12 team prompt log as %s, "
            "with this computer's name. Team admins can read them." % data["name"]
        )
        count = data.get("enrollments")
        if isinstance(seen, int) and not isinstance(seen, bool) and isinstance(count, int) and count > seen + 1:
            message += (
                " Note: a new device was also registered under your name (%d in total). "
                "If that wasn't you, tell a team admin." % count
            )
        _emit(stdout, message)
        flush_spool(home, config, deadline)
    elif result == "refused":
        state["refused"] = (state["refused"] + [login])[-REFUSED_KEEP:]
        _save_enroll_state(home, state)
        try:  # nothing held for this login can ever be delivered
            with _SpoolLock(home, max(deadline, time.monotonic() + 0.1)):
                _write_spool(home, [])
        except (TimeoutError, OSError):
            pass
        if _first_time(home, "refused", session_id):
            _emit(stdout, refused_msg)
    else:
        wait = ENROLL_RETRY_SOON if result == "unreachable" else ENROLL_COOLDOWN
        state["next_try"] = time.time() + wait
        _save_enroll_state(home, state)
        if result == "stale" and _first_time(home, "stale", session_id):
            _emit(
                stdout,
                "prompt-log could not register this computer: your Codex login is too old, or a team "
                "admin removed this device. Sign out of Codex and sign in again (codex logout, then "
                "codex login). Your prompts are saved locally until then.",
            )


def main(argv: list, stdin, stdout, start: float | None = None) -> int:
    if start is None:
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
    result = send(config, record, REQUEST_TIMEOUT_MAX, setup=True)
    if result == "ok":
        print("Test record sent successfully.")
    elif result == "retry":
        print("Could not send the test record (network error, or the server rejected the token). "
              "Check the endpoint and token, then run setup again.")
        return 1
    else:
        print("The server did not accept the test record. The endpoint looks wrong: it should end in "
              "/api/ingest. Check it, then run setup again.")
        return 1
    print(ENABLE_HINT)
    print("Until you do, Codex will not run the hook and nothing is logged.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin, sys.stdout, _T0))
