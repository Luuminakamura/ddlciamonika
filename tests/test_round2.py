import datetime as dt
import json
import unittest
import test_flows
from bridge import server as s, club as c


class RoundTwo(unittest.TestCase):
    setUp = test_flows.Flow.setUp
    post = test_flows.Flow.post
    op = test_flows.Flow.op

    def record(self):
        return s.load_records(self.file)[s.identity(self.cfg)]

    def test_forget_topic(self):
        self.op("begin:poem", "Luar")
        self.post(mensagem="Luar azul")
        self.post(acao="esquecer", termo="Luar")
        self.assertNotIn("Luar", self.file.read_text())
        self.post(mensagem="hello")
        self.assertNotIn(b"Luar", self.fetch.call_args.args[0].data)

    def test_drop_source(self):
        self.op("toggle:journalOn")
        self.post(mensagem="I like jade")
        self.op("add:4", "I like jade")
        key = self.record()["club"]["notes"][0]["id"]
        self.op("drop:" + key)
        self.assertNotIn("jade", self.file.read_text())
        self.assertNotIn("jade", str(self.op("mem")))

    def test_budget(self):
        self.op("limit", "1")
        self.post(mensagem="one")
        self.post(acao="apagar")
        self.assertEqual(s.usage(self.http)["count"], 1)
        self.assertEqual(self.record()["club"]["limit"], 1)
        self.post(mensagem="two")
        self.assertEqual(self.fetch.call_count, 1)

    def test_confirm(self):
        self.op("begin:poem", "river")
        self.post(mensagem="waves")
        self.post(acao="extras", values={"activity": "freeChat"})
        self.assertIn("waves", self.record()["club"]["draft"])
        page = self.op("finish")
        self.assertIn("discard", str(page["buttons"]))
        self.op("discard")
        self.assertFalse(self.record()["club"]["draft"])

    def test_feedback(self):
        self.assertNotEqual(self.op("letters"), self.op("compose:letters"))
        self.op("begin:poem", "river")
        self.assertNotEqual(self.op("dates"), self.op("keep"))

    def test_pages(self):
        rows = [
            dict(title=str(i), body="text", favorite=False, date="2026-01-01")
            for i in range(850)
        ]
        s.save(self.file, {s.identity(self.cfg): dict(club=dict(letters=rows))})
        page = self.op("letters")
        self.assertLess(len(json.dumps(page)), 5000)
        self.assertIn("read:letters:849", str(page))
        self.assertIn("read:letters:837", str(self.op("page:1:letters")))

    def test_sensitive(self):
        self.op("toggle:follow")
        self.op("add:10", "tomorrow hospital")
        self.assertIsNone(c.followup(self.record()["club"], "2099-02-01"))

    def test_disabled(self):
        self.op("block:4")
        self.post(mensagem="I like pastry")
        self.assertFalse(self.record().get("atos"))

    def test_correction(self):
        self.op("add:4", "I like tea")
        self.post(mensagem="I no longer like tea")
        action = next(
            a for _, a, _ in self.op("mem")["buttons"] if a.startswith("replace:")
        )
        self.assertEqual(len(self.record()["club"]["notes"]), 1)
        self.op(action)
        self.assertEqual(
            [n["text"] for n in self.record()["club"]["notes"]],
            ["I no longer like tea"],
        )

    def test_projects(self):
        self.op("toggle:follow")
        self.post(mensagem="Meu projeto de astronomia")
        action = next(
            a for _, a, _ in self.op("mem")["buttons"] if a.startswith("approve:")
        )
        self.op(action)
        self.assertIn("astronomia", c.followup(self.record()["club"], "2099-01-02"))

    def test_future(self):
        self.assertEqual(c.deadline("em 3 dias", dt.date(2026, 12, 30)), "2027-01-02")
        self.assertEqual(c.deadline("2027-02-01", dt.date(2026, 12, 30)), "2027-02-01")

    def test_follow_ai(self):
        self.op("toggle:follow")
        self.op("add:10", "2020-01-01 exam")
        self.op("toggle:followAI")
        self.fetch.return_value = {
            "choices": [{"message": {"content": "How was the exam?"}}]
        }
        answer = self.post(convite=True, mensagem="invite", idioma="en")[1]
        self.assertEqual(answer["texto"], "How was the exam?")
        self.assertIn(b"exam", self.fetch.call_args.args[0].data)
        self.assertTrue(self.record()["club"]["asked"])

    def test_local_day(self):
        self.op("toggle:journalOn")
        self.post(mensagem="I finished my garden")
        self.post(mensagem="I study botany")
        page = self.op("read:diary:0")
        self.assertIn("garden", page["body"])
        self.assertIn("botany", page["body"])
        self.op("add:9", "My medal")
        self.op("compose:letters")
        letter = self.op("read:letters:0")
        self.assertIn("medal", letter["body"])
        self.assertNotIn("Hello", letter["body"])
        self.assertTrue(letter["paper"])

    def test_consent(self):
        self.op("toggle:journalOn")
        self.post(mensagem="My garden")
        for i, kind in enumerate(("diary", "letters", "notes")):
            self.fetch.reset_mock()
            page = self.op("preview:" + kind)
            self.assertIn("garden", page["body"])
            self.assertEqual(self.fetch.call_count, 0)
            action = next(a for _, a, _ in page["buttons"] if a.startswith("generate:"))
            self.fetch.return_value = {
                "choices": [{"message": {"content": "Garden reflection"}}]
            }
            self.assertIn("Garden reflection", str(self.op(action)))
            self.op(action)
            self.assertEqual(self.fetch.call_count, 1)
            self.assertEqual(s.usage(self.http)["count"], i + 2)

    def test_budget_generation(self):
        self.op("limit", "1")
        self.post(mensagem="My garden")
        page = self.op("preview:letters")
        action = next(a for _, a, _ in page["buttons"] if a.startswith("generate:"))
        self.op(action)
        self.assertEqual(self.fetch.call_count, 1)
        self.assertFalse(self.record()["club"].get("letters"))

    def test_faces_transition(self):
        out = dict(texto="Haha!\nThank you", expressao="1eua")
        c.enhance(out, {"faces": True}, "NORMAL", "You're beautiful")
        self.assertEqual(out["expressoes"], ["1hub", "1dka"])
        self.assertTrue({"1dka", "1sua", "1wua"} <= set(s.EXPRESSIONS))
        out = dict(texto="Thanks", expressao="1eua")
        c.enhance(out, {"faces": True}, "NORMAL", "Você é linda")
        self.assertEqual(out["expressao"], "1ekbsa")

    def test_context_mas(self):
        self.post(mensagem="hello", mas_visit=2, mas_games=3)
        self.assertNotIn(b"recent_games", self.fetch.call_args.args[0].data)
        self.op("toggle:contextual")
        rec = self.record()
        rec["turnos"] = 6
        s.save(self.file, {s.identity(self.cfg): rec})
        self.post(mensagem="hello", mas_visit=2, mas_games=3)
        self.assertIn(b"recent_games", self.fetch.call_args.args[0].data)
        self.assertIn(b"days_since_visit", self.fetch.call_args.args[0].data)

    def test_paths(self):
        for event in c.ACTIVITIES:
            page = self.op("begin:" + event, "Sky")
            for i in range(3):
                actions = [a for _, a, _ in page["buttons"] if a.startswith("step:")]
                self.assertEqual(len(actions), 2)
                page = self.op(actions[i % 2])
                self.assertEqual(len(self.record()["club"]["trail"]), i + 1)
            self.assertNotIn("step:", str(page))
            self.assertEqual(self.fetch.call_count, 0)
            self.assertIn("Sky", self.op("finish")["body"])
            self.assertFalse(self.record()["club"]["trail"])

    def test_thread(self):
        self.op("begin:trip", "Madrid")
        self.op("step:trip:0:0")
        self.post(mensagem="Hola", idioma="es")
        self.assertIn(b"choices", self.fetch.call_args.args[0].data)
        self.op("finish")
        self.post(mensagem="Hola")
        self.assertNotIn(b"Madrid", self.fetch.call_args.args[0].data)

    def test_private_turn(self):
        self.op("toggle:journalOn")
        self.post(mensagem="Tenho medo de hospitais.")
        self.assertNotIn("hospitais", self.file.read_text())

    def test_manual_conflict(self):
        self.op("add:4", "gosto de piano")
        page = self.op("add:4", "não gosto mais de piano")
        self.assertEqual(len(self.record()["club"]["notes"]), 1)
        self.assertTrue(any(a.startswith("manual:") for _, a, _ in page["buttons"]))

    def test_deleted_poem(self):
        self.op("begin:poem", "Garden")
        self.post(mensagem="Orchid")
        self.op("keep")
        self.op("erase:poems:0")
        self.op("keep")
        self.assertFalse(self.record()["club"]["poems"])

    def test_truncated_prefix(self):
        self.assertFalse(s.display_answer('Resposta: {"texto":"truncado'))

    def test_priority(self):
        for j in range(6):
            self.op("add:5", "Jazz" + str(j))
        self.op("star:" + self.record()["club"]["notes"][-1]["id"])
        self.op("toggle:share")
        self.post(mensagem="hello")
        self.assertIn(b"Jazz5", self.fetch.call_args.args[0].data)

    def test_reject_reserve(self):
        from urllib.error import HTTPError

        self.http.config_path = self.file.with_name("config.json")
        s.save(self.http.config_path, dict(provider="groq", api_key="dummy"))
        s.store_reserve(
            self.http.config_path, dict(provider="gemini", api_key="dummy2")
        )
        self.post(acao="extras", values={"reserve": "gemini"})
        self.fetch.side_effect = HTTPError("https://example.org", 429, "", {}, None)
        data = dict(mensagem="message", consentimento=True)
        offer = self.post(**data)[1]["offer"]
        approval = dict(allow=False, token=offer["token"], dest=offer["dest"])
        self.assertEqual(self.post(**data, reserveConsent=approval)[0], 403)
        approval["allow"] = True
        self.assertEqual(self.post(**data, reserveConsent=approval)[0], 403)
        self.assertEqual(self.fetch.call_count, 1)
        self.assertEqual(s.usage(self.http)["count"], 1)

    def test_modes_games(self):
        for mode in ("studyMode", "storyMode", "quizMode"):
            self.post(acao="extras", values={"activity": mode})
            self.post(mensagem="hello", idioma="en")
            s.select("en")
            self.assertIn(
                s.tr(mode + "Rule"),
                json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"],
            )
        self.fetch.reset_mock()
        self.post(acao="extras", values={"play": "guess"})
        answer = str(self.record()["games"]["number"])
        self.assertTrue(
            self.post(acao="extras", values={"play": "guess", "value": answer})[1][
                "done"
            ]
        )
        self.assertIn(
            "question",
            self.post(acao="extras", values={"play": "either", "value": "b"})[1],
        )
        self.assertEqual(self.fetch.call_count, 0)

    def test_estimate(self):
        self.post(mensagem="hello")
        self.assertEqual(
            self.http.estimate, (len(self.fetch.call_args.args[0].data) + 3) // 4
        )

    def test_no_vision_expiry(self):
        self.cfg["model"] = "gpt-3.5-turbo"
        s.install_document(self.http, {"image": "test"})
        self.addCleanup(self.http.expiry.cancel)
        self.assertFalse(self.post(acao="anexo")[1]["vision"])
        self.http.attachment = ("abc", "text", 0)
        self.assertFalse(self.post(acao="anexo")[1]["ok"])
        self.assertEqual(
            self.post(mensagem="test", anexo="abc", destino=s.identity(self.cfg))[0],
            400,
        )
        self.assertFalse(self.fetch.called)

    def test_empty_pdf(self):
        import io

        try:
            from pypdf import PdfWriter
        except ImportError:
            self.skipTest("pypdf unavailable in this runtime")
        doc = PdfWriter()
        doc.add_blank_page(width=200, height=200)
        data = io.BytesIO()
        doc.write(data)
        with self.assertRaisesRegex(s.DocumentError, "emptyPDF"):
            s.pdf_text(data.getvalue())

    def test_special(self):
        self.assertEqual(
            len(
                s.greeting(
                    dict(birthday="12-25", since="2024-12-25"), dt.date(2025, 12, 25)
                )
            ),
            3,
        )

    def test_clients_optional_stop(self):
        import time, textwrap
        from types import SimpleNamespace as Obj
        from pathlib import Path

        for base in ("android", "submod"):
            src = Path(base + "/ConversaLivre/conversa_livre.rpy").read_text()
            store = Obj(
                persistent=Obj(), mas_curr_affection=4, _mas_getAffection=lambda: 0
            )
            env = dict(
                store=store,
                time=time,
                session_start=time.time(),
                player_name=lambda: "mock",
                tr=lambda k: "%s",
                STATES=s.rel.STATES,
            )
            for a, b in (
                ("    def snapshot(", "    def plain("),
                ("    def interrupt(", "    def pages("),
                ("    def run(", "default persistent."),
            ):
                i = src.index(a)
                exec(textwrap.dedent(src[i : src.index(b, i)]), env)
            self.assertEqual(env["snapshot"]()["estado"], "NORMAL")
            job = Obj(start=lambda: None, done=lambda: False)
            store.mas_threading = Obj(MASAsyncWrapper=lambda *args, **kw: job)
            store.renpy = Obj(pause=lambda *args, **kw: env["interrupt"]())
            env.update(send=lambda: None, interrupted=False)
            self.assertIsNone(env["run"](env["send"], (), 1))
            self.assertTrue(env["interrupted"])

    def test_alias_delete(self):
        self.op("add:9", "promise")
        self.op("drop:" + self.record()["club"]["notes"][0]["id"])
        self.assertFalse(self.record()["club"]["notes"])

    def test_recovery(self):
        self.op("add:4", "I like tea")
        raw = s.backup(self.http, self.cfg, "export")
        token = s.backup(self.http, self.cfg, "inspect", raw)
        s.backup(self.http, self.cfg, "restore", raw, token)
        self.post(acao="esquecer", termo="tea")
        self.assertNotIn("tea", s.recovery_path(self.file).read_text())
        self.assertNotIn("tea", self.file.read_text())

    def test_no_revival(self):
        self.op("toggle:journalOn")
        self.post(mensagem="garden")
        self.op("erase:diary:0")
        self.post(mensagem="second")
        self.assertFalse(self.record()["club"]["diary"])

    def test_spontaneous_visit(self):
        self.op("toggle:surprise")
        self.op("toggle:follow")
        self.op("add:9", "I finished my garden")
        self.assertIn("garden", self.op("visit")["body"])
        self.assertFalse(self.op("visit")["body"])
        self.fetch.assert_not_called()

    def test_generation_denied(self):
        self.post(mensagem="Orchid")
        page = self.op("preview:letters")
        action = next(a for _, a, _ in page["buttons"] if a.startswith("generate:"))
        self.post(acao="esquecer", termo="Orchid")
        self.op(action)
        self.assertEqual(self.fetch.call_count, 1)

    def test_important_return(self):
        yesterday = (dt.date.today() - dt.timedelta(days=1)).isoformat()
        rec = dict(ultima=yesterday, club=dict(contextual=True, importantDay=yesterday))
        self.assertTrue(c.context(rec)["after_important_chat"])

    def test_ai_fallback(self):
        self.op("add:10", "2020-01-01 exam")
        self.op("toggle:follow")
        self.op("toggle:followAI")
        self.fetch.side_effect = TimeoutError()
        self.assertIn("exam", self.post(convite=True, mensagem="test")[1]["texto"])
        self.assertEqual(self.fetch.call_count, 1)

    def test_review_before_save(self):
        self.op("toggle:journalOn")
        self.post(mensagem="I finished my book")
        for kind in ("diary", "letters"):
            before = self.record()["club"].get(kind, [])
            page = self.op("preview:" + kind)
            generate = next(
                a for _, a, _ in page["buttons"] if a.startswith("generate:")
            )
            draft = self.op(generate)
            self.assertEqual(before, self.record()["club"].get(kind, []))
            save = next(a for _, a, _ in draft["buttons"] if a.startswith("accept:"))
            self.op(save)
            self.assertIn("Hello", self.record()["club"][kind][0]["body"])
            self.assertEqual(self.fetch.call_count, 2 if kind == "diary" else 3)
