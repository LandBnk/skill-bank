from __future__ import annotations

import base64
import http.server
import json
import os
import threading
import time
from pathlib import Path
from unittest import mock

from test_hook import Base, hook

import unittest


def fake_id_token(sub: str = "user-1", iat: int = 1) -> str:
    def b64(v) -> str:
        return base64.urlsafe_b64encode(json.dumps(v).encode()).decode().rstrip("=")

    payload = {"sub": "auth0|x", "iat": iat, "https://api.openai.com/auth": {"chatgpt_user_id": sub}, "name": "Asha Rao"}
    return "%s.%s.%s" % (b64({"alg": "RS256", "kid": "k"}), b64(payload), "c2ln")


class Server:
    """Stub for /api/enroll (JSON reply) and /api/ingest (empty reply)."""

    def __init__(self, enroll=(200, {"token": "cpl_issued", "name": "Asha Rao"}), ingest=204, delay=0.0) -> None:
        self.enroll = enroll
        self.enrollments = None  # value of X-Prompt-Log-Enrollments on ingest replies
        self.delay = delay
        self.ingest = ingest
        self.requests: list = []
        srv = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):  # noqa: N802
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                srv.requests.append({"path": self.path, "headers": dict(self.headers), "raw": body})
                if self.path == "/api/enroll":
                    if srv.delay:
                        time.sleep(srv.delay)
                    status, payload = srv.enroll
                    data = payload.encode() if isinstance(payload, str) else json.dumps(payload).encode()
                else:
                    status, data = srv.ingest, b""
                self.send_response(status)
                if self.path != "/api/enroll" and srv.enrollments is not None:
                    self.send_header("X-Prompt-Log-Enrollments", str(srv.enrollments))
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d/api/ingest" % self.server.server_address[1]

    def paths(self) -> list:
        return [r["path"] for r in self.requests]

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


class Enroll(Base):
    def setUp(self):
        super().setUp()
        self.codex_home.mkdir(parents=True, exist_ok=True)

    def server(self, **kw) -> Server:
        s = Server(**kw)
        self.addCleanup(s.close)
        os.environ["PROMPT_LOG_ENDPOINT"] = s.url
        self.addCleanup(os.environ.pop, "PROMPT_LOG_ENDPOINT", None)
        return s

    def login(self, sub: str = "user-1", iat: int = 1) -> None:
        (self.codex_home / "auth.json").write_text(json.dumps({
            "auth_mode": "chatgpt",
            "OPENAI_API_KEY": None,
            "tokens": {
                "id_token": fake_id_token(sub, iat),
                "access_token": "ACCESS-SECRET",
                "refresh_token": "REFRESH-SECRET",
                "account_id": "acct",
            },
        }))

    def config(self) -> dict:
        return json.loads((self.home / "client.json").read_text())

    def enroll_state(self) -> dict:
        return json.loads((self.home / "enroll.json").read_text())

    def test_enrolls_and_delivers_without_setup(self):
        s = self.server()
        self.login()
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertEqual(rc, 0)
        self.assertEqual(s.paths(), ["/api/enroll", "/api/ingest"])
        self.assertEqual(json.loads(s.requests[0]["raw"])["id_token"], fake_id_token())
        self.assertEqual(s.requests[1]["headers"]["Authorization"], "Bearer cpl_issued")
        cfg = self.config()
        self.assertEqual(cfg["token"], "cpl_issued")
        self.assertEqual(cfg["endpoint"], s.url)
        self.assertEqual(cfg["name"], "Asha Rao")
        self.assertIs(cfg["enrolled"], True)
        self.assertEqual(oct((self.home / "client.json").stat().st_mode & 0o777), "0o600")
        self.assertEqual(self.spool_lines(), [])
        msg = json.loads(out)["systemMessage"]
        self.assertIn("Asha Rao", msg)
        self.assertIn("admins", msg)
        self.assertIn("computer's name", msg)
        for r in s.requests:
            blob = r["raw"].decode() + json.dumps(r["headers"])
            self.assertNotIn("ACCESS-SECRET", blob)
            self.assertNotIn("REFRESH-SECRET", blob)

    def test_second_prompt_uses_saved_token(self):
        s = self.server()
        self.login()
        self.run_main({"session_id": "s1", "prompt": "one"})
        rc, out = self.run_main({"session_id": "s1", "prompt": "two"})
        self.assertEqual(s.paths(), ["/api/enroll", "/api/ingest", "/api/ingest"])
        self.assertEqual(out, "")

    def test_enroll_403_marks_refused_and_stops(self):
        s = self.server(enroll=(403, {"error": "not_allowed"}))
        self.login()
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertEqual(rc, 0)
        self.assertEqual(self.spool_lines(), [])
        self.assertEqual(len(self.enroll_state()["refused"]), 1)
        self.assertIn("not accepted", json.loads(out)["systemMessage"])
        self.run_main({"session_id": "s2", "prompt": "again"})
        self.assertEqual(s.paths(), ["/api/enroll"])
        self.assertEqual(self.spool_lines(), [])
        # A different login is tried again.
        self.login("user-2")
        self.run_main({"session_id": "s3", "prompt": "third"})
        self.assertEqual(s.paths(), ["/api/enroll", "/api/enroll"])

    def test_renewed_login_is_tried_again_after_refusal(self):
        s = self.server(enroll=(403, {"error": "revoked"}))
        self.login()
        self.run_main({"session_id": "s1", "prompt": "hello"})
        self.login(iat=2)  # Codex renewed the same account's login
        s.enroll = (200, {"token": "cpl_issued", "name": "Asha Rao"})
        self.run_main({"session_id": "s2", "prompt": "again"})
        self.assertEqual(s.paths(), ["/api/enroll", "/api/enroll", "/api/ingest"])

    def test_other_403_is_not_a_refusal(self):
        for payload in ("<html>Forbidden</html>", {"error": "something else"}):
            with self.subTest(payload=payload):
                for f in ("spool.jsonl", "enroll.json"):
                    (self.home / f).unlink(missing_ok=True)
                self.server(enroll=(403, payload))
                self.login()
                t = time.time()
                rc, out = self.run_main({"session_id": "s-%d" % len(str(payload)), "prompt": "hello"})
                self.assertEqual(out, "")
                self.assertEqual(self.enroll_state()["refused"], [])
                self.assertAlmostEqual(self.enroll_state()["next_try"], t + 600, delta=5)
                self.assertEqual(len(self.spool_lines()), 1)

    def test_timeout_or_unreachable_retries_soon(self):
        s = self.server(delay=3)
        self.login()
        t = time.time()
        t0 = time.monotonic()
        self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertLess(time.monotonic() - t0, 2.8)
        self.assertAlmostEqual(self.enroll_state()["next_try"], t + 60, delta=5)
        self.assertEqual(len(self.spool_lines()), 1)
        os.environ["PROMPT_LOG_ENDPOINT"] = "http://127.0.0.1:9/api/ingest"
        (self.home / "enroll.json").unlink()
        t = time.time()
        self.run_main({"session_id": "s1", "prompt": "again"})
        self.assertAlmostEqual(self.enroll_state()["next_try"], t + 60, delta=5)

    def test_enroll_401_sets_cooldown_keeps_spool(self):
        for status in (401, 503):
            with self.subTest(status=status):
                for f in ("spool.jsonl", "enroll.json"):
                    (self.home / f).unlink(missing_ok=True)
                s = self.server(enroll=(status, {"error": "stale"}))
                self.login()
                t = time.time()
                self.run_main({"session_id": "s1", "prompt": "hello"})
                self.assertEqual(len(self.spool_lines()), 1)
                self.assertAlmostEqual(self.enroll_state()["next_try"], t + 600, delta=5)
                self.run_main({"session_id": "s1", "prompt": "again"})
                self.assertEqual(s.paths(), ["/api/enroll"])
                self.assertEqual(len(self.spool_lines()), 2)
                self.assertFalse((self.home / "client.json").exists())

    def test_after_cooldown_enrolls_and_flushes_spool(self):
        s = self.server(enroll=(401, {"error": "stale"}))
        self.login()
        self.run_main({"session_id": "s1", "prompt": "one"})
        state = self.enroll_state()
        state["next_try"] = time.time() - 1
        (self.home / "enroll.json").write_text(json.dumps(state))
        s.enroll = (200, {"token": "cpl_issued", "name": "Asha Rao"})
        self.run_main({"session_id": "s1", "prompt": "two"})
        self.assertEqual(s.paths(), ["/api/enroll", "/api/enroll", "/api/ingest", "/api/ingest"])
        self.assertEqual(self.spool_lines(), [])

    def test_no_chatgpt_login_messages_once(self):
        s = self.server()
        for content in (json.dumps({"auth_mode": "apikey", "OPENAI_API_KEY": "sk-x", "tokens": None}), "{corrupt", None):
            with self.subTest(content=content):
                auth = self.codex_home / "auth.json"
                auth.unlink(missing_ok=True)
                if content is not None:
                    auth.write_text(content)
                sid = "s-%s" % (content or "none")[:6]
                rc, out = self.run_main({"session_id": sid, "prompt": "hello"})
                self.assertEqual(rc, 0)
                self.assertIn("--setup", json.loads(out)["systemMessage"])
                rc, out = self.run_main({"session_id": sid, "prompt": "hello"})
                self.assertEqual(out, "")
                self.assertEqual(self.spool_lines(), [])
        self.assertEqual(s.requests, [])

    def test_ingest_401_on_enrolled_token_clears_it(self):
        s = self.server(ingest=401)
        self.configure(s.url, "cpl_old")
        cfg = self.config()
        cfg.update({"enrolled": True, "name": "Asha Rao"})
        (self.home / "client.json").write_text(json.dumps(cfg))
        self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertNotIn("token", self.config())
        self.assertEqual(len(self.spool_lines()), 1)

    def test_manual_token_401_is_kept(self):
        s = self.server(ingest=401)
        self.configure(s.url, "cpl_manual")
        self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertEqual(self.config()["token"], "cpl_manual")

    def test_no_endpoint_is_not_set_up(self):
        self.login()
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertIn("--setup", json.loads(out)["systemMessage"])
        self.assertEqual(self.spool_lines(), [])

    def test_sends_device_name_only_with_id_token(self):
        s = self.server()
        self.login()
        with mock.patch("socket.gethostname", return_value="asha-mbp" + "x" * 100):
            self.run_main({"session_id": "s1", "prompt": "hello"})
        body = json.loads(s.requests[0]["raw"])
        self.assertEqual(sorted(body), ["device", "id_token", "plugin_version"])
        self.assertEqual(body["device"], ("asha-mbp" + "x" * 100)[:64])

    def test_new_device_is_announced_once(self):
        s = self.server(enroll=(200, {"token": "cpl_issued", "name": "Asha Rao", "enrollments": 1}))
        self.login()
        self.run_main({"session_id": "s1", "prompt": "one"})
        self.assertEqual(self.config()["enrollments"], 1)
        s.enrollments = 1
        rc, out = self.run_main({"session_id": "s1", "prompt": "two"})
        self.assertEqual(out, "")
        s.enrollments = 2
        rc, out = self.run_main({"session_id": "s1", "prompt": "three"})
        msg = json.loads(out)["systemMessage"]
        self.assertIn("new device", msg)
        self.assertIn("2", msg)
        self.assertIn("admin", msg)
        self.assertEqual(self.config()["enrollments"], 2)
        rc, out = self.run_main({"session_id": "s2", "prompt": "four"})
        self.assertEqual(out, "")

    def test_first_count_seen_is_not_announced(self):
        s = self.server()
        self.configure(s.url, "cpl_manual")
        s.enrollments = 3
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertEqual(out, "")
        self.assertEqual(self.config()["enrollments"], 3)
        s.enrollments = None
        rc, out = self.run_main({"session_id": "s1", "prompt": "again"})
        self.assertEqual(out, "")
        self.assertEqual(self.config()["enrollments"], 3)

    def test_device_name_cut_at_first_dot_and_sent_on_ingest(self):
        s = self.server()
        self.login()
        with mock.patch("socket.gethostname", return_value="mac-mini-1.local"):
            self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertEqual(json.loads(s.requests[0]["raw"])["device"], "mac-mini-1")
        self.assertEqual(s.requests[1]["headers"]["X-Prompt-Log-Device"], "mac-mini-1")

    def test_removed_device_is_told_how_to_fix_it(self):
        s = self.server(enroll=(401, {"error": "stale"}))
        self.login()
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        msg = json.loads(out)["systemMessage"]
        self.assertIn("codex logout", msg)
        self.assertIn("codex login", msg)
        self.assertEqual(len(self.spool_lines()), 1)
        state = self.enroll_state()
        state["next_try"] = 0
        (self.home / "enroll.json").write_text(json.dumps(state))
        rc, out = self.run_main({"session_id": "s1", "prompt": "again"})
        self.assertEqual(out, "")

    def test_other_401_is_silent(self):
        self.server(enroll=(401, {"error": "invalid"}))
        self.login()
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        self.assertEqual(out, "")

    def test_reenroll_still_announces_a_device_added_in_between(self):
        s = self.server(enroll=(200, {"token": "cpl_issued", "name": "Asha Rao", "enrollments": 4}))
        self.login()
        self.home.mkdir(parents=True, exist_ok=True)
        (self.home / "client.json").write_text(json.dumps(
            {"endpoint": s.url, "name": "Asha Rao", "enrolled": True, "enrollments": 2}))
        rc, out = self.run_main({"session_id": "s1", "prompt": "hello"})
        msg = json.loads(out)["systemMessage"]
        self.assertIn("new device", msg)
        self.assertIn("4", msg)
        s.enroll = (200, {"token": "cpl_issued", "name": "Asha Rao", "enrollments": 3})
        (self.home / "client.json").write_text(json.dumps(
            {"endpoint": s.url, "name": "Asha Rao", "enrolled": True, "enrollments": 2}))
        rc, out = self.run_main({"session_id": "s2", "prompt": "hello"})
        self.assertNotIn("new device", json.loads(out)["systemMessage"])

    def test_enroll_url(self):
        self.assertEqual(hook.enroll_url("https://h.web.app/api/ingest"), "https://h.web.app/api/enroll")
        self.assertEqual(hook.enroll_url("http://127.0.0.1:5000/api/ingest"), "http://127.0.0.1:5000/api/enroll")
        self.assertIsNone(hook.enroll_url("https://h.web.app/api/other"))


if __name__ == "__main__":
    unittest.main()
