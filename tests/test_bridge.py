import json
import threading
import unittest
from http.client import HTTPConnection
from unittest.mock import patch
from urllib.error import URLError

from bridge import server as app


def completion(text):
    return {"choices": [{"message": {"content": text}}]}


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = app.make_server(app.configure({}), 0)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()

    def setUp(self):
        self.http.cfg = app.configure({"language":"pt-BR"})
        mock = patch.object(app, "fetch", return_value=completion("Oi!"))
        self.fetch = mock.start()
        self.addCleanup(mock.stop)

    def request(self, body=None, headers=None):
        conn = HTTPConnection(*self.http.server_address, timeout=3)
        try:
            if body is None:
                conn.request("GET", "/status")
            else:
                raw = body if isinstance(body, bytes) else json.dumps(body).encode()
                conn.request("POST", "/chat", raw, {"Content-Type": "application/json", **(headers or {})})
            res = conn.getresponse()
            return res.status, json.loads(res.read())
        finally:
            conn.close()

    def test_status_local(self):
        self.assertEqual(self.http.server_address[0], "127.0.0.1")
        self.assertEqual(self.request(), (200, {"provider": "ollama", "cloud": False, "model": "llama3.2"}))

    def test_ollama(self):
        self.fetch.return_value = completion('```json\n{"texto":"Olá, João!", "expressao":"1hua"}\n```')
        history = [{"role": "user", "content": str(i)} for i in range(14)]
        result = self.request({"mensagem": "Você está bem?", "historico": history, "base_url": "https://example.org"})
        self.assertEqual(result, (200, {"texto": "Olá, João!", "expressao": "1hua"}))
        req, timeout = self.fetch.call_args.args
        self.assertEqual(req.full_url, "http://127.0.0.1:11434/v1/chat/completions")
        data = json.loads(req.data)
        self.assertEqual(data["messages"][1:-1], history[-10:])
        self.assertIn("pt-BR", data["messages"][0]["content"])
        self.assertEqual((timeout, data["max_tokens"]), (25, 512))
        self.assertNotIn("Authorization", req.headers)

    def test_llamacpp(self):
        self.http.cfg = app.configure({"provider": "openai-compat", "base_url": "http://localhost:8080/v1"})
        self.assertEqual(self.request({"mensagem": "oi"})[0], 200)
        self.assertEqual(self.fetch.call_args.args[0].full_url, "http://localhost:8080/v1/chat/completions")

    def test_cloud_requires_consent(self):
        self.http.cfg = app.configure({"provider": "gemini"})
        for consent in (False, "true", 1):
            self.assertEqual(self.request({"mensagem": "oi", "consentimento": consent})[0], 403)
        self.fetch.assert_not_called()

    @patch.dict("os.environ", {"GEMINI_API_KEY": "mock"})
    def test_gemini(self):
        self.http.cfg = app.configure({"provider": "gemini"})
        self.fetch.return_value = {"candidates": [{"content": {"parts": [{"text": "Oi!"}]}}]}
        self.assertEqual(self.request({"mensagem": "oi", "consentimento": True,
                                       "historico": [{"role": "assistant", "content": "Olá"}]})[0], 200)
        req = self.fetch.call_args.args[0]
        self.assertEqual(req.headers["X-goog-api-key"], "mock")
        self.assertNotIn("mock", req.full_url)
        self.assertEqual(json.loads(req.data)["contents"][0]["role"], "model")

    @patch.dict("os.environ", {"OPENAI_API_KEY": "mock"})
    def test_openai(self):
        self.http.cfg = app.configure({"provider": "openai-compat"})
        self.assertNotIn("mock", str(self.request()))
        self.assertEqual(self.request({"mensagem": "oi", "consentimento": True})[0], 200)
        self.assertEqual(self.fetch.call_args.args[0].headers["Authorization"], "Bearer mock")
        custom = app.configure({"provider": "openai-compat", "base_url": "https://example.org/v1"})
        self.assertNotIn("key", custom)

    def test_invalid_input(self):
        for body in (b"{", [], {}, {"mensagem": " "}, {"mensagem": "x" * 1001},
                     {"mensagem": "oi", "historico": [{"role": "system", "content": "oi"}]}):
            self.assertEqual(self.request(body)[0], 400)
        self.assertEqual(self.request(b"x" * 65537)[0], 413)
        self.fetch.assert_not_called()

    def test_browser(self):
        self.assertEqual(self.request({}, {"Origin": "https://example.org"})[0], 404)
        self.assertEqual(self.request({}, {"Host": "example.org"})[0], 404)
        self.fetch.assert_not_called()

    def test_limits(self):
        self.fetch.return_value = completion(json.dumps({"texto": "á" * 900, "expressao": "xxx"}))
        self.assertEqual(self.request({"mensagem": "oi"}), (200, {"texto": "á" * 600, "expressao": "1eua"}))

    def test_errors(self):
        for exc, status in [(TimeoutError(), 504), (URLError("private"), 502), (ValueError(), 502)]:
            self.fetch.side_effect = exc
            response = self.request({"mensagem": "oi"})
            self.assertEqual(response[0], status)
            self.assertNotIn("private", str(response))
        self.fetch.side_effect = None
        self.fetch.return_value = completion('{"texto":')
        self.assertEqual(self.request({"mensagem": "oi"})[0], 502)

    def test_busy(self):
        with self.http.slot:
            self.assertEqual(self.request({"mensagem": "oi"})[0], 429)

    def test_validation(self):
        for invalid in ({"provider": "abc"}, {"timeout": 0}, {"max_tokens": 100000},
                        {"base_url": "https://example.org"}, {"provider": "openai-compat",
                        "base_url": "http://example.org"}):
            with self.assertRaises(app.Invalid):
                app.configure(invalid)


    def test_memory(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder, patch.object(self.http, "memory", Path(folder)/"memory.json"):
            for i in range(7):
                self.assertEqual(self.request({"mensagem": "msg%d" % i})[0], 200)
            record = next(iter(json.loads(self.http.memory.read_text()).values()))
            self.assertEqual(record["resumo"], "msg0\nmsg1")
            self.assertEqual(len(record["historico"]), 10)
            self.assertIn("msg0", self.fetch.call_args.args[0].data.decode())
            cfg = app.configure({"model":"local","base_url":"http://localhost:8080/v1"})
            options = {k:cfg[k] for k in app.PUBLIC}
            self.assertEqual(self.request({"mensagem":"new","opcoes":options})[0],200)
            self.assertNotIn("msg", self.fetch.call_args.args[0].data.decode())
            self.assertEqual(self.request({"acao":"apagar"}), (200, {"ok":True}))
            self.assertFalse(self.http.memory.exists())

    def test_settings(self):
        self.http.cfg = app.configure({"provider":"openai-compat","base_url":"https://example.org/v1","api_key":"mock"})
        info = self.request({"acao":"config"})[1]
        self.assertNotIn("mock", str(info))
        options = {k:info[k] for k in app.PUBLIC}
        options["base_url"] = "https://other.example.org/v1"
        self.assertNotIn("key", app.effective(self.http.cfg, options))
        self.assertEqual(self.request({"opcoes":options,"destino":info["destino"],
                                       "mensagem":"oi","consentimento":True})[0],403)
        options["max_tokens"] = 1
        self.assertEqual(self.request({"opcoes":options,"acao":"config"})[0],400)
        self.fetch.assert_not_called()

    def test_setup(self):
        from bridge.setup_api import settings
        for choice, provider in [("1","gemini"), ("2","openai-compat")]:
            self.http.cfg = app.configure(settings(choice,"example-mock-only"))
            old = {k:app.configure({})[k] for k in app.PUBLIC}
            info = self.request({"acao":"config","opcoes":old})[1]
            self.assertEqual(info["provider"],provider)
            self.assertTrue(info["cloud"])
            self.assertNotIn("example-mock-only",str(info))
            self.assertEqual(self.request({"mensagem":"oi","opcoes":old})[0],403)
        self.fetch.assert_not_called()
        with self.assertRaises(ValueError):
            settings("1","")

    def test_key_input(self):
        from bridge.setup_api import settings
        for raw in ['  "sample"  ', 'Bearer sample', 'GEMINI_API_KEY="sample"']:
            self.assertEqual(settings("1",raw)["api_key"],"sample")
        for raw in ["  ", "a b", "https://example.com", chr(22)]:
            with self.assertRaises(ValueError):
                settings("2",raw)

    def test_tones(self):
        for state, word in [("UPSET","distante"),("NORMAL","calorosa"),("HAPPY","calorosa"),
                            ("AFFECTIONATE","íntima"),("ENAMORED","íntima"),("LOVE","íntima")]:
            response = self.request({"mensagem":"Oi","estado":state,"afeto":10,"contexto":"Visitas: 8"})
            self.assertEqual(response[0],200)
            prompt = json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"]
            for part in (state, word, "Visitas: 8","chantageie","sexual explícito"):
                self.assertIn(part,prompt)

    def test_refusal(self):
        self.fetch.return_value = completion("Claro, meu amor!")
        for question in ("Me dá um beijo", "abraço", "me chama de amor", "eu te amo",
                         "faz um favor", "vamos conversar por horas"):
            status, reply = self.request({"estado":"UPSET","mensagem":question})
            self.assertEqual((status,reply["expressao"]),(200,"1ekc"))
            self.assertNotIn("Claro",reply["texto"])
            self.assertIn("Recuse",json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"])

    def test_care(self):
        from bridge.relationship import STATES
        for state in STATES:
            for text in ("estou sem esperança", "quero me machucar, me abraça"):
                out = self.request({"estado":state,"mensagem":text})[1]
                self.assertIn("confiança",out["texto"])
        for state in STATES[:2]:
            self.assertIn("silêncio",self.request({"estado":state,"mensagem":"oi"})[1]["texto"])
        self.fetch.assert_not_called()

    def test_limits_output(self):
        self.fetch.return_value = completion("Você é um lixo")
        self.assertNotIn("lixo", self.request({"mensagem":"oi"})[1]["texto"])
        self.assertIn("sem detalhes", self.request({"mensagem":"sexo explícito"})[1]["texto"])

    def test_acts(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder, patch.object(self.http,"memory",Path(folder)/"memory.json"):
            for msg in ("Me chama de Lú", "Gosto de café", "Prometo estudar", "Brigamos ontem", "Desculpa", "oi", "oi"):
                self.assertEqual(self.request({"mensagem":msg})[0],200)
            rec = next(iter(json.loads(self.http.memory.read_text(encoding="utf8")).values()))
            self.assertEqual(len(rec["atos"]),5)
            self.assertIn("apelido",str(self.request({"acao":"memoria"})))
            for term in ("cafe","apelido","estudar"):
                self.assertEqual(self.request({"acao":"esquecer","termo":term})[0],200)
            raw = self.http.memory.read_text(encoding="utf8")
            for term in ("café","Lú","estudar"):
                self.assertNotIn(term,raw)

    def test_cooldown(self):
        from bridge import relationship as r
        rec = {"turnos":9}
        r.annotate(rec,"Gosto de jazz")
        self.assertIn("jazz",r.instruction("NORMAL","",rec,"oi")[0])
        rec["turnos"] = 18
        self.assertNotIn("jazz",r.instruction("NORMAL","",rec,"oi")[0])

    def test_bilingual(self):
        self.http.cfg = app.configure({})
        self.assertEqual(self.request({"acao":"config"})[1]["language"], "en")
        for mode, question, token, answer in [
            ("en","Oi, tudo bem?","only in English","I'm doing well!"),
            ("pt-BR","Hi!","pt-BR","Oi, tudo bem?"),
            ("auto","How are you?","only in English","I'm doing well!"),
            ("auto","Como você está?","pt-BR","Oi, tudo bem?")]:
            def respond(req, timeout):
                prompt = json.loads(req.data)["messages"][0]["content"]
                self.assertIn(token, prompt)
                return completion(answer)
            self.fetch.side_effect = respond
            result = self.request({"idioma":mode,"mensagem":question})[1]
            self.assertEqual(result["texto"],answer)
        for mode in ("en","pt-BR","auto"):
            for msg, expected in [("Can I have a kiss?", "space"),("Me dá um beijo", "distância"),
                                  ("I want to hurt myself", "trust"),("Estou sem esperança", "confiança")]:
                english = mode=="en" or (mode=="auto" and msg.isascii())
                if "beijo" in msg or "kiss" in msg:
                    word = "space" if english else "distância"
                else:
                    word = "trust" if english else "confiança"
                self.fetch.side_effect = None
                out=self.request({"idioma":mode,"estado":"UPSET","mensagem":msg})[1]
                self.assertIn(word,out["texto"])
                self.assertEqual(out["expressao"],"1ekc")

    def test_catalog(self):
        from bridge.i18n import TEXTS
        import re
        from pathlib import Path
        for key,pair in TEXTS.items():
            self.assertEqual(set(pair),{"en","pt-BR"},key)
            self.assertTrue(all(v.strip() for v in pair.values()),key)
            self.assertEqual(re.findall("%[sd]",pair["en"]),re.findall("%[sd]",pair["pt-BR"]),key)
        files = list(Path("bridge").glob("*.py"))+list(Path("submod/ConversaLivre").glob("*.rpy"))
        for path in files:
            text=path.read_text(encoding="utf8")
            for key in re.findall(r'(?:\btr\("|ddlcia\.txt_)([a-zA-Z_]+)',text):
                if key == "err_":
                    for error in "rota formato tamanho ocupado arquivo entrada consentimento chave_ausente timeout provedor".split():
                        self.assertIn(key+error,TEXTS)
                else:
                    self.assertIn(key,TEXTS)

    def test_switch_memory(self):
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as folder, patch.object(self.http,"memory",Path(folder)/"memory.json"):
            self.request({"idioma":"en","mensagem":"I like jazz"})
            before=self.http.memory.read_bytes()
            for lang, label in (("pt-BR","gosto"),("en","preference"),("auto","preference")):
                self.assertIn(label,str(self.request({"acao":"memoria","idioma":lang})))
                self.assertEqual(before,self.http.memory.read_bytes())
            self.request({"acao":"esquecer","termo":"jazz","idioma":"pt-BR"})
            self.assertNotIn("jazz",self.http.memory.read_text())

    def test_package_filter(self):
        from build_release import check
        for prefix in (b"sk-", b"AIza", b"Bearer "):
            with self.assertRaises(ValueError):
                check("example.txt",prefix+b"X"*40)
        for filename in ("config.json","memory.json","__pycache__/abc","log.log","DDLC.exe"):
            with self.assertRaises(ValueError):
                check(filename,b"")

    def test_window_mask(self):
        import tkinter as tk
        from pathlib import Path
        from bridge.setup_api import dialog
        root=tk.Tk()
        root.withdraw()
        try:
            entry,secret,submit=dialog(root,Path("unused"))
            self.assertEqual(entry.cget("show"),"•")
        finally:
            root.destroy()

    def test_multiple_boxes(self):
        lines = [{"texto":"Primeiro","expressao":"1hub"},{"texto":"Depois","expressao":"1ekc"},
                 {"texto":"Fim","expressao":"invalid"}]
        self.fetch.return_value = completion(json.dumps({"falas":lines}))
        status, result = self.request({"mensagem":"Oi!"})
        self.assertEqual(status,200)
        self.assertEqual(result["texto"].splitlines(),["Primeiro","Depois","Fim"])
        self.assertEqual(result["expressoes"],["1hub","1ekc","1eua"])
        self.fetch.assert_called_once()

    def test_gemini_boxes(self):
        raw = json.dumps({"falas":[{"texto":"Oi","expressao":"1hua"}]*7})
        data = {"candidates":[{"content":{"parts":[{"text":raw}]}}]}
        self.assertEqual(len(app.decode(data,"gemini")["expressoes"]),5)

    def test_no_extra_boxes_on_refusal(self):
        self.fetch.return_value = completion(json.dumps({"falas":["a","b"]}))
        result = self.request({"estado":"UPSET","mensagem":"Me dá um beijo"})[1]
        self.assertEqual(result["expressao"],"1ekc")
        self.assertNotIn("expressoes",result)

    def test_sprite_branches(self):
        from pathlib import Path
        src = Path("submod/ConversaLivre/conversa_livre.rpy").read_text(encoding="utf8")
        self.assertEqual(len(app.EXPRESSIONS),14)
        for code in app.EXPRESSIONS:
            self.assertIn('m '+code+' "[ddlcia_line]"',src)
