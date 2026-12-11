from __future__ import annotations

import contextlib
import http.server
import io
import json
import os
import sys
import tempfile
import socket
import subprocess
import threading
import time
import unittest
from unittest import mock
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import hook  # noqa: E402


def u16(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


class Stub:
    """A local ingest stub with a configurable status and delay."""

    def __init__(self, status: int = 204, delay: float = 0.0) -> None:
        self.status = status
        self.delay = delay
        self.requests: list = []
        stub = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(length)
                stub.requests.append(
                    {"path": self.path, "headers": dict(self.headers), "body": json.loads(body)}
                )
                if stub.delay:
                    time.sleep(stub.delay)
                status = stub.status(body) if callable(stub.status) else stub.status
                try:
                    self.send_response(status)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                except OSError:
                    pass

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = "http://127.0.0.1:%d/api/ingest" % self.server.server_address[1]

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "pl"
        self._old = os.environ.get("PROMPT_LOG_HOME")
        os.environ["PROMPT_LOG_HOME"] = str(self.home)
        # Never read the real ~/.codex/auth.json or talk to a real endpoint.
        self.codex_home = Path(self.tmp.name) / "codex"
        env = mock.patch.dict(os.environ, {"CODEX_HOME": str(self.codex_home)})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PROMPT_LOG_ENDPOINT", None)
        default = mock.patch.object(hook, "DEFAULT_ENDPOINT", "")
        default.start()
        self.addCleanup(default.stop)
        self.stubs: list = []

    def tearDown(self):
        for s in self.stubs:
            s.close()
        if self._old is None:
            os.environ.pop("PROMPT_LOG_HOME", None)
        else:
            os.environ["PROMPT_LOG_HOME"] = self._old
        self.tmp.cleanup()

    def stub(self, status=204, delay=0.0) -> Stub:
        s = Stub(status, delay)
        self.stubs.append(s)
        return s

    def configure(self, endpoint: str, token: str = "cpl_test") -> None:
        self.home.mkdir(parents=True, exist_ok=True)
        (self.home / "client.json").write_text(json.dumps({"endpoint": endpoint, "token": token}))

    def run_main(self, event: dict):
        out = io.StringIO()
        rc = hook.main([], io.StringIO(json.dumps(event)), out)
        return rc, out.getvalue()

    def spool_lines(self) -> list:
        p = self.home / "spool.jsonl"
        if not p.exists():
            return []
        return [ln for ln in p.read_text().splitlines() if ln.strip()]

    @staticmethod
    def rec(n: int) -> dict:
        return {"event_id": str(uuid.uuid4()), "prompt": "p%d" % n}


class RedactTruncate(Base):
    def test_redacts_and_truncates(self):
        self.assertEqual(hook.redact_prompt("ghp_" + "a" * 24), "[REDACTED]")
        rec = hook.build_record({"prompt": "x" * 40000})
        self.assertTrue(rec["prompt"].endswith("…[truncated]"))
        self.assertEqual(u16(rec["prompt"]), 32000)

    def test_huge_pem_header_prompt_is_fast(self):
        prompt = "-----BEGIN RSA PRIVATE KEY-----\n" * 6200  # ~200 KB
        t = time.monotonic()
        rec = hook.build_record({"prompt": prompt})
        self.assertLess(time.monotonic() - t, 1.5)
        self.assertLessEqual(u16(rec["prompt"]), 32000)

    def test_other_patterns(self):
        self.assertEqual(hook.redact_prompt("k sk-proj-" + "A" * 20 + " z"), "k [REDACTED] z")
        self.assertEqual(hook.redact_prompt("AKIA" + "A" * 16), "[REDACTED]")
        self.assertEqual(hook.redact_prompt("Authorization: Bearer abcdefghijkl1234"), "Authorization: [REDACTED]")
        pem = "-----BEGIN RSA PRIVATE KEY-----\nabc\n-----END RSA PRIVATE KEY-----"
        self.assertEqual(hook.redact_prompt("a " + pem + " b"), "a [REDACTED] b")
        self.assertEqual(hook.redact_prompt("nothing here"), "nothing here")

    def test_redacts_before_truncating(self):
        rec = hook.build_record({"prompt": "y" * 31985 + " ghp_" + "a" * 24})
        self.assertNotIn("ghp_", rec["prompt"])
        self.assertTrue(rec["prompt"].endswith("[REDACTED]"))

    def test_emoji_truncation_never_splits_surrogate(self):
        rec = hook.build_record({"prompt": "\U0001F600" * 20000})
        p = rec["prompt"]
        self.assertTrue(p.endswith("…[truncated]"))
        self.assertLessEqual(u16(p), 32000)
        p.encode("utf-8")  # raises on a lone surrogate
        self.assertEqual(p[: -len("…[truncated]")].strip("\U0001F600"), "")

    def test_record_fields_and_defensive_reads(self):
        rec = hook.build_record(
            {"session_id": "s1", "turn_id": "t1", "model": "m", "cwd": "/a/b/proj", "prompt": "hi"}
        )
        self.assertEqual(
            sorted(rec),
            sorted(
                ["event_id", "session_id", "turn_id", "model", "project", "prompt",
                 "client_ts", "source", "plugin_version"]
            ),
        )
        uuid.UUID(rec["event_id"])
        self.assertTrue(rec["client_ts"].endswith("Z"))
        self.assertEqual(rec["source"], "unknown")
        self.assertEqual(rec["plugin_version"], hook.VERSION)
        self.assertEqual(rec["project"], "proj")
        bare = hook.build_record({"prompt": 5})
        self.assertIsNone(bare["session_id"])
        self.assertEqual(bare["prompt"], "")
        self.assertEqual(hook.detect_source({}), "unknown")

    def test_project_name_prefers_git_root(self):
        root = Path(self.tmp.name) / "repo"
        (root / ".git").mkdir(parents=True)
        (root / "src" / "deep").mkdir(parents=True)
        self.assertEqual(hook.project_name(str(root / "src" / "deep")), "repo")
        plain = Path(self.tmp.name) / "plain"
        plain.mkdir()
        self.assertEqual(hook.project_name(str(plain)), "plain")
        self.assertIsNone(hook.project_name(None))
        self.assertIsNone(hook.project_name(""))


class Hook(Base):
    def test_posts_with_bearer_and_exits_zero(self):
        s = self.stub()
        self.configure(s.url)
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertEqual(rc, 0)
        self.assertEqual(out, "")
        self.assertEqual(len(s.requests), 1)
        r = s.requests[0]
        self.assertEqual(r["path"], "/api/ingest")
        self.assertEqual(r["headers"]["Authorization"], "Bearer cpl_test")
        self.assertEqual(r["headers"]["Content-Type"], "application/json")
        self.assertEqual(r["body"]["prompt"], "hello")
        self.assertEqual(self.spool_lines(), [])

    def test_empty_prompt_sends_nothing(self):
        s = self.stub()
        self.configure(s.url)
        rc, out = self.run_main({"prompt": 123})
        self.assertEqual((rc, out), (0, ""))
        self.assertEqual(s.requests, [])

    def test_bad_stdin_still_exits_zero(self):
        out = io.StringIO()
        self.assertEqual(hook.main([], io.StringIO("not json"), out), 0)
        self.assertEqual(out.getvalue(), "")

    def test_not_configured_message(self):
        rc, out = self.run_main({"session_id": "s", "prompt": "hello"})
        self.assertEqual(rc, 0)
        msg = json.loads(out)
        self.assertEqual(list(msg), ["systemMessage"])
        self.assertIn("--setup", msg["systemMessage"])

    def test_server_timeout_spools_and_returns_quickly(self):
        s = self.stub(delay=5)
        self.configure(s.url)
        t0 = time.monotonic()
        rc, _ = self.run_main({"session_id": "s", "prompt": "hello"})
        self.assertEqual(rc, 0)
        self.assertLess(time.monotonic() - t0, 2.8)
        self.assertEqual(len(self.spool_lines()), 1)

    def test_permanent_4xx_dropped_not_spooled(self):
        s = self.stub(status=400)
        self.configure(s.url)
        rc, out = self.run_main({"session_id": "s", "prompt": "hello"})
        self.assertEqual(rc, 0)
        self.assertEqual(self.spool_lines(), [])

    def test_401_and_5xx_spooled(self):
        for i, status in enumerate((401, 503)):
            s = self.stub(status=status)
            self.configure(s.url)
            self.run_main({"session_id": "s%d" % i, "prompt": "hello"})
            self.assertEqual(len(self.spool_lines()), i + 1)

    def test_spool_cap_500_drops_oldest(self):
        recs = [self.rec(i) for i in range(501)]
        for r in recs:
            hook.spool_append(self.home, r)
        lines = self.spool_lines()
        self.assertEqual(len(lines), 500)
        self.assertEqual(json.loads(lines[0])["event_id"], recs[1]["event_id"])
        self.assertEqual(oct((self.home / "spool.jsonl").stat().st_mode & 0o777), "0o600")

    def test_flush_sends_new_first_then_20_spooled(self):
        s = self.stub()
        self.configure(s.url)
        spooled = [self.rec(i) for i in range(30)]
        for r in spooled:
            hook.spool_append(self.home, r)
        self.run_main({"session_id": "s", "prompt": "brand new"})
        self.assertEqual(len(s.requests), 21)
        self.assertEqual(s.requests[0]["body"]["prompt"], "brand new")
        sent = [r["body"]["event_id"] for r in s.requests[1:]]
        self.assertEqual(sent, [r["event_id"] for r in spooled[:20]])
        remaining = [json.loads(ln)["event_id"] for ln in self.spool_lines()]
        self.assertEqual(remaining, [r["event_id"] for r in spooled[20:]])

    def test_failure_message_once_per_session(self):
        s = self.stub(status=503)
        self.configure(s.url)
        _, out1 = self.run_main({"session_id": "same", "prompt": "a"})
        _, out2 = self.run_main({"session_id": "same", "prompt": "b"})
        msgs = [json.loads(o) for o in (out1, out2) if o]
        self.assertEqual(len(msgs), 1)
        self.assertEqual(list(msgs[0]), ["systemMessage"])

    def test_rejects_http_non_local_endpoint(self):
        cfg = {"endpoint": "http://example.com/api/ingest", "token": "cpl_test"}
        self.assertEqual(hook.send(cfg, self.rec(1), 1.0), "drop")
        with contextlib.redirect_stdout(io.StringIO()):
            rc = hook.setup(["--endpoint", "http://example.com/api/ingest", "--token", "cpl_test"])
        self.assertNotEqual(rc, 0)
        self.assertFalse((self.home / "client.json").exists())

    def test_send_status_mapping(self):
        for status, want in ((204, "ok"), (401, "retry"), (429, "retry"), (500, "retry"),
                             (400, "drop"), (413, "drop"), (405, "drop")):
            s = self.stub(status=status)
            cfg = {"endpoint": s.url, "token": "cpl_test"}
            self.assertEqual(hook.send(cfg, self.rec(1), 2.0), want, status)
        cfg = {"endpoint": "http://127.0.0.1:1/api/ingest", "token": "cpl_test"}
        self.assertEqual(hook.send(cfg, self.rec(1), 1.0), "retry")

    def test_non_204_2xx_is_not_delivered(self):
        for status in (200, 201, 202):
            s = self.stub(status=status)
            cfg = {"endpoint": s.url, "token": "cpl_test"}
            self.assertEqual(hook.send(cfg, self.rec(1), 2.0), "retry", status)
            self.assertEqual(hook.send(cfg, self.rec(1), 2.0, setup=True), "drop", status)

    def test_200_keeps_record_in_spool(self):
        s = self.stub(status=200)
        self.configure(s.url)
        self.run_main({"prompt": "hello", "session_id": "s"})
        self.assertEqual(len(self.spool_lines()), 1)


class Hardening(Base):
    def test_bearer_redaction_is_ascii_boundary(self):
        self.assertEqual(hook.redact_prompt("日本Bearer abcdefghijklmnop"), "日本[REDACTED]")

    def test_cjk_body_within_server_limit(self):
        for text in ("日" * 32000, "\U0001F600" * 32000, "\x01" * 32000):
            rec = hook.build_record({"session_id": "s", "prompt": text})
            body = json.dumps(rec, ensure_ascii=False).encode("utf-8")
            self.assertLessEqual(len(body), 65536)
            self.assertTrue(rec["prompt"].endswith("…[truncated]"))
            self.assertLessEqual(u16(rec["prompt"]), 32000)
            rec["prompt"].encode("utf-8")

    def test_concurrent_appends_keep_every_record(self):
        code = (
            "import sys, uuid; sys.path.insert(0, %r); import hook; from pathlib import Path\n"
            "h = Path(sys.argv[1])\n"
            "for i in range(60): hook.spool_append(h, {'event_id': str(uuid.uuid4()), 'prompt': 'p'})\n"
        ) % str(Path(hook.__file__).parent)
        procs = [subprocess.Popen([sys.executable, "-c", code, str(self.home)]) for _ in range(3)]
        for p in procs:
            self.assertEqual(p.wait(timeout=60), 0)
        self.assertEqual(len(self.spool_lines()), 180)

    def test_hard_wall_clock_with_slow_drip_server(self):
        srv = socket.socket()
        srv.bind(("127.0.0.1", 0))
        srv.listen(5)
        self.addCleanup(srv.close)

        def drip():
            while True:
                try:
                    c, _ = srv.accept()
                except OSError:
                    return

                def one(c=c):
                    try:
                        c.recv(65536)
                        c.sendall(b"HTTP/1.1 200 OK\r\n")
                        for _ in range(10):
                            time.sleep(1.5)
                            c.sendall(b"X-Drip: 1\r\n")
                    except OSError:
                        pass

                threading.Thread(target=one, daemon=True).start()

        threading.Thread(target=drip, daemon=True).start()
        self.configure("http://127.0.0.1:%d/api/ingest" % srv.getsockname()[1])
        t0 = time.monotonic()
        rc, _ = self.run_main({"session_id": "s", "prompt": "hello"})
        self.assertEqual(rc, 0)
        self.assertLess(time.monotonic() - t0, 2.9)
        self.assertEqual(len(self.spool_lines()), 1)

    def test_record_is_on_disk_before_send_and_removed_after_ok(self):
        self.configure("http://127.0.0.1:9/api/ingest")
        seen = []

        def fake_send(cfg, record, timeout, **kw):
            seen.append([json.loads(ln)["event_id"] for ln in self.spool_lines()])
            return "ok"

        with mock.patch.object(hook, "send", side_effect=fake_send):
            self.run_main({"session_id": "s", "prompt": "hello"})
        self.assertEqual(len(seen), 1)
        self.assertEqual(len(seen[0]), 1)
        self.assertEqual(self.spool_lines(), [])

    def test_flush_drops_middle_record_keeps_later_ones(self):
        def status(body):
            return 400 if json.loads(body)["prompt"] == "p1" else 204

        s = self.stub(status=status)
        cfg = {"endpoint": s.url, "token": "cpl_test"}
        recs = [self.rec(i) for i in range(3)]
        for r in recs:
            hook.spool_append(self.home, r)
        self.assertEqual(hook.flush_spool(self.home, cfg, time.monotonic() + 2), 3)
        self.assertEqual(self.spool_lines(), [])

    def test_flush_stops_on_retry_and_keeps_rest(self):
        def status(body):
            return 503 if json.loads(body)["prompt"] == "p1" else 204

        s = self.stub(status=status)
        cfg = {"endpoint": s.url, "token": "cpl_test"}
        recs = [self.rec(i) for i in range(3)]
        for r in recs:
            hook.spool_append(self.home, r)
        self.assertEqual(hook.flush_spool(self.home, cfg, time.monotonic() + 2), 1)
        left = [json.loads(ln)["event_id"] for ln in self.spool_lines()]
        self.assertEqual(left, [recs[1]["event_id"], recs[2]["event_id"]])

    def test_non_str_event_id_is_skipped(self):
        s = self.stub()
        cfg = {"endpoint": s.url, "token": "cpl_test"}
        a = self.rec(0)
        self.home.mkdir(parents=True, exist_ok=True)
        (self.home / "spool.jsonl").write_text(json.dumps({"event_id": ["x"]}) + "\n" + json.dumps(a) + "\n")
        self.assertEqual(hook.flush_spool(self.home, cfg, time.monotonic() + 2), 1)
        self.assertEqual(len(s.requests), 1)
        self.assertIsNone(hook._line_id(json.dumps({"event_id": ["x"]})))

    def test_corrupt_spool_line_is_skipped(self):
        s = self.stub()
        cfg = {"endpoint": s.url, "token": "cpl_test"}
        a, b = self.rec(0), self.rec(1)
        self.home.mkdir(parents=True, exist_ok=True)
        (self.home / "spool.jsonl").write_text(
            json.dumps(a) + "\nnot json at all\n" + json.dumps(b) + "\n"
        )
        self.assertEqual(hook.flush_spool(self.home, cfg, time.monotonic() + 2), 2)
        self.assertEqual(len(s.requests), 2)
        self.assertEqual(self.spool_lines(), [])


class Setup(Base):
    def run_setup(self, argv):
        old = sys.stdout
        sys.stdout = io.StringIO()
        try:
            rc = hook.setup(argv)
            return rc, sys.stdout.getvalue()
        finally:
            sys.stdout = old

    def test_setup_with_flags(self):
        s = self.stub()
        rc, out = self.run_setup(["--endpoint", s.url, "--token", "cpl_test"])
        self.assertEqual(rc, 0)
        self.assertIn("/hooks", out)
        self.assertIn("prompt-log", out)
        cfg = json.loads((self.home / "client.json").read_text())
        self.assertEqual(cfg, {"endpoint": s.url, "token": "cpl_test"})
        self.assertEqual(oct((self.home / "client.json").stat().st_mode & 0o777), "0o600")
        self.assertEqual(oct(self.home.stat().st_mode & 0o777), "0o700")
        self.assertEqual(len(s.requests), 1)
        body = s.requests[0]["body"]
        self.assertEqual(body["prompt"], "[prompt-log setup test]")
        self.assertEqual(body["source"], "unknown")

    def test_setup_prompts_only_for_missing(self):
        s = self.stub()
        with mock.patch("builtins.input", return_value=s.url) as inp, \
                mock.patch("getpass.getpass", return_value="cpl_test") as gp:
            rc, _ = self.run_setup([])
            self.assertEqual(rc, 0)
            self.assertEqual(inp.call_count, 1)
            self.assertEqual(gp.call_count, 1)
        with mock.patch("builtins.input", side_effect=AssertionError("no prompt")), \
                mock.patch("getpass.getpass", side_effect=AssertionError("no prompt")):
            rc, _ = self.run_setup(["--endpoint", s.url, "--token", "cpl_test"])
            self.assertEqual(rc, 0)

    def test_setup_200_says_endpoint_looks_wrong(self):
        s = self.stub(status=200)
        rc, out = self.run_setup(["--endpoint", s.url, "--token", "cpl_test"])
        self.assertEqual(rc, 1)
        self.assertIn("/api/ingest", out)
        self.assertIn("looks wrong", out)

    def test_setup_rejects_bad_token(self):
        s = self.stub()
        rc, _ = self.run_setup(["--endpoint", s.url, "--token", "nope"])
        self.assertNotEqual(rc, 0)
        self.assertFalse((self.home / "client.json").exists())


if __name__ == "__main__":
    unittest.main()
