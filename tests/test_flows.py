import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.client import HTTPConnection
from urllib.error import HTTPError
from unittest.mock import patch
from bridge import server as s


class Flow(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "memory.json"
        self.cfg = s.configure({})
        self.http = s.make_server(self.cfg, 0, self.file)
        self.addCleanup(self.http.server_close)
        self.addCleanup(self.http.shutdown)
        threading.Thread(
            target=self.http.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
        ).start()
        fetch = patch.object(
            s, "fetch", return_value={"choices": [{"message": {"content": "Hello"}}]}
        )
        self.fetch = fetch.start()
        self.addCleanup(fetch.stop)

    def post(self, **data):
        conn = HTTPConnection(*self.http.server_address, timeout=3)
        try:
            conn.request(
                "POST", "/chat", json.dumps(data), {"Content-Type": "application/json"}
            )
            response = conn.getresponse()
            return response.status, json.loads(response.read())
        finally:
            conn.close()

    def op(self, op, value=""):
        status, data = self.post(
            acao="club", values=dict(op=op, input=value, affection="NORMAL")
        )
        self.assertEqual(status, 200)
        return data

    def test_retry(self):
        self.assertEqual(self.post(mensagem="Hello")[0], 200)
        token = self.post(acao="retryInfo")[1]["token"]
        before = self.file.read_bytes()
        self.fetch.return_value = {
            "choices": [{"message": {"content": '{"text":"oops'}}]
        }
        self.assertEqual(
            self.post(
                acao="retry", confirm=True, token=token, destino=s.identity(self.cfg)
            )[0],
            502,
        )
        self.assertEqual(before, self.file.read_bytes())
        self.assertEqual(self.fetch.call_count, 2)

    def test_legacy(self):
        dirty = '{"text":"hello","expression":"1hua"}'
        record = {
            "historico": [
                dict(role="user", content="hi"),
                dict(role="assistant", content=dirty),
            ],
            "album": [dict(question="", answer=dirty, date="")],
        }
        s.save(self.file, {s.identity(self.cfg): record})
        raw = self.file.read_bytes()
        for name in ("history", "album"):
            self.assertEqual(self.post(acao=name)[1]["entry"]["answer"], "hello")
        self.assertEqual(self.file.read_bytes(), raw)
        self.post(mensagem="again")
        self.assertEqual(
            json.loads(self.fetch.call_args.args[0].data)["messages"][-2]["content"],
            "hello",
        )

    def test_limit(self):
        self.op("limit", "1")
        self.op("toggle:economy")
        self.assertTrue(self.post(mensagem="Hi")[1]["local"])
        self.fetch.assert_not_called()
        self.assertEqual(self.post(mensagem="first")[0], 200)
        self.assertEqual(self.post(mensagem="second")[1]["erro"], "limit")
        self.fetch.assert_called_once()

    def test_race(self):
        self.op("limit", "1")
        start = threading.Event()
        end = threading.Event()

        def wait(*args):
            start.set()
            end.wait(2)
            return {"choices": [{"message": {"content": "yes"}}]}

        self.fetch.side_effect = wait
        thread = threading.Thread(target=self.post, kwargs=dict(mensagem="first"))
        thread.start()
        try:
            self.assertTrue(start.wait(2))
            self.assertEqual(self.post(mensagem="hello")[0], 429)
        finally:
            end.set()
            thread.join()
        self.assertEqual(s.usage(self.http)["count"], 1)

    def test_http(self):
        for code, msg, kind in [
            (400, b"API_KEY_INVALID", "auth"),
            (401, b"", "auth"),
            (400, b"model not found", "endpoint"),
            (429, b"", "quota"),
            (500, b"", "service"),
        ]:
            self.fetch.side_effect = HTTPError(
                "https://example.org", code, "", {}, io.BytesIO(msg)
            )
            self.assertEqual(self.post(mensagem="test")[1]["erro"], kind)
        self.fetch.side_effect = TimeoutError()
        self.assertEqual(self.post(mensagem="test")[1]["erro"], "timeout")

    def test_poem(self):
        self.op("begin:poem", "Ocean")
        self.post(mensagem="waves")
        self.assertIn("Ocean", str(json.loads(self.fetch.call_args.args[0].data)))
        self.op("keep")
        self.op("finish")
        self.assertIn("waves", self.op("read:poems:0")["body"])
        self.post(mensagem="hi")
        self.assertNotIn("Ocean", str(json.loads(self.fetch.call_args.args[0].data)))

    def test_backup_restore(self):
        self.cfg["key"] = "fake-value-test"
        self.op("add:5", "fake-value-test")
        raw = s.backup(self.http, self.cfg, "export")
        self.assertNotIn(self.cfg["key"], raw)
        self.op("add:5", "hiking")
        token = s.backup(self.http, self.cfg, "inspect", raw)
        s.backup(self.http, self.cfg, "restore", raw, token)
        self.assertNotIn("hiking", self.file.read_text())
        undo = s.recovery_path(self.file).read_text()
        token = s.backup(self.http, self.cfg, "undoInfo", undo)
        s.backup(self.http, self.cfg, "undo", undo, token)
        self.assertIn("hiking", self.file.read_text())

    def test_reserve(self):
        self.http.config_path = self.file.with_name("config.json")
        s.save(self.http.config_path, dict(provider="groq", api_key="key-one"))
        s.store_reserve(
            self.http.config_path, dict(provider="gemini", api_key="key-two")
        )
        self.post(acao="extras", values={"reserve": "gemini"})
        self.fetch.side_effect = [
            HTTPError("https://example.org", 429, "", {}, io.BytesIO()),
            {"candidates": [{"content": {"parts": [{"text": "hi"}]}}]},
        ]
        data = dict(mensagem="message", consentimento=True)
        offer = self.post(**data)[1]["offer"]
        self.fetch.assert_called_once()
        self.assertNotIn("key-two", str(self.fetch.call_args.args[0].headers))
        status, out = self.post(
            **data,
            reserveConsent=dict(allow=True, token=offer["token"], dest=offer["dest"]),
        )
        self.assertEqual(status, 200)
        self.assertEqual(out["texto"], "hi")
        self.assertNotIn("key-one", str(self.fetch.call_args.args[0].headers))

    def test_attachments(self):
        for ext in ("txt", "md", "csv", "json"):
            self.assertEqual(s.validate_document("a." + ext, b"sample"), "sample")
        for ext, head in (
            ("png", b"\x89PNG\r\n\x1a\n"),
            ("webp", b"RIFF1234WEBP"),
            ("jpg", b"\xff\xd8\xff"),
        ):
            self.assertIn("mime", s.validate_document("a." + ext, head + bytes(50)))
        for name in (
            "config.json",
            "reserve.json",
            "memory.json",
            "bad.png",
            "bad.jpg",
            "bad.docx",
            "bad.pdf",
        ):
            with self.assertRaises(ValueError):
                s.validate_document(name, b"bad")
        with self.assertRaises(ValueError):
            s.validate_document("big.txt", bytes(s.FILE_LIMIT + 1))

    def test_provider_types(self):
        for provider in s.DEFAULTS:
            cfg = s.configure(dict(provider=provider, api_key="example"))
            req = s.provider_request(cfg, [dict(role="user", content="hello")])
            self.assertTrue(req.full_url.startswith(s.DEFAULTS[provider][0] + "/"))
            if provider == "gemini":
                self.assertEqual(
                    json.loads(req.data)["generationConfig"]["responseSchema"], s.SCHEMA
                )
            else:
                self.assertIn("messages", json.loads(req.data))

    def test_context_request(self):
        self.op("toggle:contextual")
        self.assertEqual(self.post(mensagem="first")[0], 200)
        self.assertIn("month_day", str(json.loads(self.fetch.call_args.args[0].data)))
        self.assertEqual(self.post(mensagem="second")[0], 200)
        self.assertNotIn(
            "month_day", str(json.loads(self.fetch.call_args.args[0].data))
        )

    def test_suggestion(self):
        self.post(mensagem="Tomorrow I have an exam")
        proposal = self.op("mem")["buttons"][0][1]
        self.assertTrue(proposal.startswith("approve:"))
        self.assertNotIn("due", self.file.read_text())
        self.op(proposal)
        self.assertIn("due", self.file.read_text())
        self.post(mensagem="Tomorrow I have a hospital exam")
        self.assertFalse(self.op("mem")["buttons"][0][1].startswith("approve:"))

    def test_notice(self):
        self.op("limit", "1")
        self.assertIn("1 / 1", self.post(mensagem="test")[1]["notice"])
