import unittest
import json
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from bridge import server as s, club as c


class Club(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cfg = s.configure({})
        self.path = Path(temp.name) / "memory.json"
        self.http = s.make_server(self.cfg, 0, self.path)
        self.addCleanup(self.http.server_close)
        self.key = s.identity(self.cfg)
        s.select("en")

    def op(self, op, value=""):
        return c.panel(s, self.http, self.cfg, dict(op=op, input=value))

    def state(self):
        return s.load_records(self.path)[self.key]["club"]

    def test_daily(self):
        self.op("limit", "1")
        with patch.object(
            s, "fetch", return_value={"choices": [{"message": {"content": "OK"}}]}
        ) as f:
            self.assertEqual(s.checked_probe(self.http, self.cfg), s.tr("testOK"))
            self.assertEqual(s.checked_probe(self.http, self.cfg), c.t(c.LIMIT))
            f.assert_called_once()
        s.save(s.usage_file(self.path), {"day": "2020-12-31", "count": 1})
        self.assertEqual(s.usage(self.http)["count"], 0)

    def test_local(self):
        self.op("toggle:economy")
        self.assertTrue(c.local_reply(self.state(), "Olá!"))
        self.assertFalse(c.local_reply(self.state(), "help"))
        with self.assertRaises(ValueError):
            self.op("context", "0")

    def test_diagnostic(self):
        self.cfg.update(key="dummy-private", model="personal")
        self.path.write_text("broken")
        self.op("report")
        report = self.path.with_name("ConversaLivre-diagnostic.json").read_text()
        self.assertFalse(json.loads(report)["memory"])
        for item in ("personal", "dummy-private", "broken", str(self.path)):
            self.assertNotIn(item, report)

    def test_notes(self):
        self.op("add:10", "tomorrow exam")
        self.op("add:10", "Tomorrow exam")
        self.assertEqual(len(self.state()["notes"]), 1)
        n = self.state()["notes"][0]
        self.op("toggle:follow")
        st = self.state()
        self.assertTrue(c.followup(st, n["due"]))
        self.assertFalse(c.followup(st, n["due"]))
        self.op("edit:" + n["id"], "new plan")
        self.op("temp:" + n["id"])
        self.op("pin:" + n["id"])
        self.assertFalse(self.state()["notes"][0]["until"])
        self.op("block:10")
        self.assertEqual(c.active(self.state(), n["due"]), [])
        self.op("drop:" + n["id"])
        self.assertEqual(self.state()["notes"], [])

    def test_dates(self):
        day = c.dt.date(2026, 12, 31)
        for text, due in [
            ("pasado mañana", "02"),
            ("amanhã", "01"),
            ("next week", "07"),
        ]:
            self.assertEqual(c.deadline(text, day), "2027-01-" + due)

    def test_backup(self):
        self.op("add:7", "privacy")
        raw = s.backup(self.http, self.cfg, "export")
        self.assertIn("privacy", raw)
        self.assertEqual(json.loads(raw)["records"][self.key]["club"], self.state())

    def test_books(self):
        self.op("diary")
        records = s.load_records(self.path)
        rec = records[self.key]
        rec["journal"] = [dict(question="Hello", answer="Hi", date="2026-01-01")]
        c.write_day(rec, "2026-01-01", "NORMAL")
        self.assertFalse(rec["club"]["diary"])
        rec["club"]["journalOn"] = True
        for i in range(2):
            c.write_day(rec, "2026-01-01", "NORMAL")
        self.assertEqual(len(rec["club"]["diary"]), 1)
        s.save(self.path, records)
        for i in range(2):
            self.op("compose:letters")
        self.assertEqual(len(self.state()["letters"]), 1)
        self.op("fav:letters:0")
        self.assertTrue(self.state()["letters"][0]["favorite"])
        self.op("erase:letters:0")
        self.assertFalse(self.state()["letters"])

    def test_surprise(self):
        self.assertFalse(self.op("visit")["body"])
        self.op("toggle:surprise")
        self.assertTrue(self.op("visit")["body"])
        self.assertFalse(self.op("visit")["body"])

    def test_faces(self):
        for line in ("haha", "blush", "embarrassed", "worried", "surprise"):
            output = dict(texto=line, expressao="1eua")
            c.enhance(output, {"faces": True, "pauses": True}, "NORMAL")
            self.assertIn(output["expressao"], s.EXPRESSIONS)
            self.assertNotEqual(output["expressao"], "1eua")
        self.assertEqual(c.context({}), {})
        self.assertIn("hour", c.context(dict(club=dict(contextual=True))))
        self.assertEqual(c.context(dict(club=dict(contextual=True), turnos=1)), {})

    def test_events(self):
        for name in c.ACTIVITIES:
            c.panel(
                s,
                self.http,
                self.cfg,
                dict(op="begin:" + name, input="topic", affection="NORMAL"),
            )
            self.assertEqual(self.state()["event"], name)
            self.op("finish")
            self.assertFalse(self.state()["event"])
        with self.assertRaises(ValueError):
            c.panel(
                s,
                self.http,
                self.cfg,
                dict(op="begin:film", input="topic", affection="BROKEN"),
            )

    def test_help(self):
        for lang, cmd in [
            ("pt-BR", "/encontros"),
            ("es", "/encuentros"),
            ("en", "/dates"),
        ]:
            s.select(lang)
            self.assertIn(cmd, self.op("help")["body"])
