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

    def test_attachment(self):
        self.assertEqual(self.request(dict(acao='stage',name='config.json',text='abc'))[0],400)
        self.assertEqual(self.request(dict(acao='stage',name='a.txt',text='a'*12289))[0],400)
        self.request(dict(acao='stage',name='a.md',text='unique_document'))
        token=self.request(dict(acao='anexo'))[1]['id']
        data=dict(mensagem='oi',destino=app.identity(self.http.cfg),anexo=token)
        self.assertEqual(self.request(data)[0],200)
        self.assertIn(b'unique_document',self.fetch.call_args.args[0].data)
        self.assertEqual(self.request(dict(data,convite=True))[0],400)
        self.request(dict(mensagem='oi',convite=True))
        self.assertNotIn(b'unique_document',self.fetch.call_args.args[0].data)
        self.assertIn('Puxe assunto',str(json.loads(self.fetch.call_args.args[0].data)))
        self.request(dict(acao='descartar'))
        self.assertEqual(self.request(data)[0],400)

    def test_release(self):
        with patch.object(app,'build_opener') as opener:
            read=opener.return_value.open.return_value.__enter__.return_value.read
            names=['ConversaLivre-'+prefix+'v0.3.4.zip' for prefix in ('','PT-BR-','ES-')]+['ConversaLivre-Android-v0.3.4-beta1-release.apk']
            read.return_value=json.dumps(dict(tag_name='v0.3.4',assets=[dict(name=n) for n in names]))
            for i,(mobile,lang) in enumerate([(False,'en'),(False,'pt-BR'),(False,'es'),(True,'en')]):
                self.assertTrue(app.check_update(mobile,lang).endswith('/'+names[i]))
            read.return_value=json.dumps(dict(tag_name='v0.2.4',assets=[]))
            self.assertFalse(app.check_update(False,'en'))

    def test_spanish(self):
        for mode in ("es", "auto"):
            self.fetch.return_value = completion("¡Hola! ¿Cómo estás?")
            status, data = self.request(dict(idioma=mode, mensagem="Hola, ¿cómo estás?"))
            self.assertEqual(data["texto"], "¡Hola! ¿Cómo estás?")
            self.assertIn("en español", str(json.loads(self.fetch.call_args.args[0].data)))
            self.assertIn("confianza", self.request(dict(idioma=mode, mensagem="Quiero hacerme daño"))[1]["texto"])
        self.assertEqual(app.rel.policy("UPSET", "¿Me das un beso?")[0], "recusa")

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
        self.assertEqual((timeout, data["max_tokens"]), (25, 1536))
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

    @patch.dict("os.environ", {"XAI_API_KEY": "mock"})
    def test_grok(self):
        self.http.cfg = app.configure({"provider": "grok"})
        self.assertNotIn("mock", str(self.request()))
        self.assertEqual(self.request({"mensagem": "oi", "consentimento": True})[0], 200)
        req = self.fetch.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.x.ai/v1/chat/completions")
        self.assertEqual(req.headers["Authorization"], "Bearer mock")
        payload = json.loads(req.data)
        self.assertEqual((payload["model"], payload["reasoning_effort"],
                          payload["response_format"], payload["max_tokens"]),
                         ("grok-4.3", "none", {"type": "json_object"}, 1536))
        with self.assertRaises(app.Invalid):
            app.configure({"provider": "grok", "base_url": "https://example.org/v1"})

    @patch.dict("os.environ", {"XAI_API_KEY": ""})
    def test_grok_key_required(self):
        self.http.cfg = app.configure({"provider": "grok"})
        self.assertEqual(self.request({"mensagem": "oi", "consentimento": True})[0], 503)
        self.fetch.assert_not_called()

    @patch.dict("os.environ", {"AIONLABS_API_KEY": "mock"})
    def test_aionlabs(self):
        self.http.cfg = app.configure({"provider": "aionlabs"})
        self.assertNotIn("mock", str(self.request()))
        self.assertEqual(self.request({"mensagem": "oi", "consentimento": True})[0], 200)
        req = self.fetch.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.aionlabs.ai/v1/chat/completions")
        self.assertEqual(req.headers["Authorization"], "Bearer mock")
        payload = json.loads(req.data)
        self.assertEqual((payload["model"], payload["reasoning_effort"], payload["max_tokens"]),
                         ("aion-labs/aion-3.0-mini", "none", 1536))
        self.assertNotIn("response_format", payload)
        for model in ("aion-labs/aion-3.5-mini", "aion-labs/aion-rp-llama-3.1-8b"):
            self.http.cfg = app.configure({"provider": "aionlabs", "model": model})
            self.assertEqual(self.request({"mensagem": "oi", "consentimento": True})[0], 200)
            payload = json.loads(self.fetch.call_args.args[0].data)
            self.assertNotIn("reasoning_effort", payload)
        with self.assertRaises(app.Invalid):
            app.configure({"provider": "aionlabs", "base_url": "https://example.org/v1"})

    @patch.dict("os.environ", {"AIONLABS_API_KEY": ""})
    def test_aionlabs_key_required(self):
        self.http.cfg = app.configure({"provider": "aionlabs"})
        self.assertEqual(self.request({"mensagem": "oi", "consentimento": True})[0], 503)
        self.fetch.assert_not_called()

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
        self.fetch.return_value = completion(json.dumps({"texto": "á" * 5000, "expressao": "xxx"}))
        self.assertEqual(self.request({"mensagem": "oi"}), (200, {"texto": "á" * 4096, "expressao": "1eua"}))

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
            options["revision"]=self.http.cfg["revision"]
            self.assertEqual(self.request({"mensagem":"new","opcoes":options})[0],200)
            self.assertNotIn("msg", self.fetch.call_args.args[0].data.decode())
            self.assertEqual(self.request({"acao":"apagar"}), (200, {"ok":True}))
            self.assertFalse(self.http.memory.exists())

    def test_settings(self):
        self.http.cfg = app.configure({"provider":"openai-compat","base_url":"https://example.org/v1","api_key":"mock"})
        info = self.request({"acao":"config"})[1]
        self.assertNotIn("mock", str(info))
        options = dict({k:info[k] for k in app.PUBLIC},revision=info["revision"])
        options["base_url"] = "https://other.example.org/v1"
        self.assertNotIn("key", app.effective(self.http.cfg, options))
        self.assertEqual(self.request({"opcoes":options,"destino":info["destino"],
                                       "mensagem":"oi","consentimento":True})[0],403)
        options["max_tokens"] = 1
        self.assertEqual(self.request({"opcoes":options,"acao":"config"})[0],400)
        self.fetch.assert_not_called()

    def test_setup(self):
        from bridge.setup_api import settings
        for choice, provider in [("1","gemini"), ("2","openai-compat"), ("3","grok"), ("4","aionlabs")]:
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
        for choice in ("1", "3", "4"):
            for raw in ['  "sample"  ', 'Bearer sample', 'GEMINI_API_KEY="sample"', 'XAI_API_KEY="sample"',
                        'AIONLABS_API_KEY="sample"', 'AION_LABS_API_KEY="sample"']:
                self.assertEqual(settings(choice,raw)["api_key"],"sample")
        for raw in ["  ", "a b", "https://example.com", chr(22)]:
            with self.assertRaises(ValueError):
                settings("2",raw)

    def test_tones(self):
        for state, word in [("BROKEN","fria"),("DISTRESSED","fria"),("UPSET","distante"),
                            ("NORMAL","calorosa"),("HAPPY","calorosa"),
                            ("AFFECTIONATE","íntima"),("ENAMORED","íntima"),("LOVE","íntima")]:
            response = self.request({"mensagem":"Oi","estado":state,"afeto":10,"contexto":"Visitas: 8"})
            self.assertEqual(response[0],200)
            prompt = json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"]
            for part in (state, word, "Visitas: 8","chantageie","sexual explícito"):
                self.assertIn(part,prompt)

    def test_refusal(self):
        reply = {"texto": "Não me sinto pronta para isso agora.", "expressao": "1hua"}
        self.fetch.return_value = completion(json.dumps(reply))
        for question in ("Me dá um beijo", "abraço", "me chama de amor", "eu te amo",
                         "faz um favor", "vamos conversar por horas"):
            status, out = self.request({"estado":"UPSET","mensagem":question})
            self.assertEqual((status,out), (200, {"texto": reply["texto"], "expressao": "1ekc", "recusa": True}))
            prompt = json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"]
            self.assertIn("Recuse", prompt)
            self.assertIn("suas próprias palavras", prompt)

    def test_refusal_keeps_ai_and_varies_fallback(self):
        self.fetch.return_value = completion(json.dumps(
            {"texto": "Ainda não. Preciso de um tempo.", "expressao": "1eka"}))
        out = self.request({"estado":"UPSET","mensagem":"Me dá um beijo"})[1]
        self.assertEqual(out, {"texto": "Ainda não. Preciso de um tempo.", "expressao": "1eka", "recusa": True})
        self.fetch.return_value = completion("Claro, meu amor!")
        first = self.request({"estado":"UPSET","mensagem":"Me dá um beijo"})[1]
        second = self.request({"estado":"UPSET","mensagem":"Me dá um beijo"})[1]
        self.assertEqual(first["expressao"], "1ekc")
        self.assertNotIn("Claro", first["texto"])
        self.assertNotIn("Claro", second["texto"])
        self.assertNotEqual(first["texto"], second["texto"])

    def test_upset_no_false_refusal(self):
        self.fetch.return_value = completion("Que bom que você gosta.")
        for msg in ("Gosto de amora", "Meu protocolo de estudo", "Obrigada pela ajuda",
                    "Que horas são?", "Comi bolo de cenoura"):
            status, out = self.request({"estado":"UPSET","mensagem":msg})
            self.assertEqual(status, 200, msg)
            prompt = json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"]
            self.assertNotIn("Recuse", prompt, msg)
            self.assertEqual(out["texto"], "Que bom que você gosta.", msg)

    def test_low_states_still_converse_dry(self):
        for state, tone in (("BROKEN","mínima"),("DISTRESSED","mínima"),("UPSET","distante")):
            self.fetch.return_value = completion("Oi. Estou por aqui.")
            out = self.request({"estado":state,"mensagem":"Oi, tudo bem?"})[1]
            self.assertEqual(out, {"texto":"Oi. Estou por aqui.", "expressao":"1eua"})
            prompt = json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"]
            self.assertIn(state, prompt)
            self.assertIn(tone, prompt)
            self.assertNotIn("Recuse", prompt)

    def test_low_states_refuse_requests_with_varied_fallback(self):
        from bridge.i18n import TEXTS
        variants = [TEXTS["romance"][k] for k in ("pt-BR",)] + [TEXTS["romance"+str(i)][k] for i in (1,2,3) for k in ("pt-BR",)]
        self.fetch.return_value = completion("Claro, meu amor!")
        first = self.request({"estado":"BROKEN","mensagem":"Me dá um beijo"})[1]
        second = self.request({"estado":"DISTRESSED","mensagem":"Me dá um beijo"})[1]
        self.assertEqual(first["expressao"], "1ekc")
        self.assertIn(first["texto"], variants)
        self.assertIn(second["texto"], variants)
        self.assertNotEqual(first["texto"], second["texto"])
        self.fetch.return_value = completion(json.dumps(
            {"texto": "Ainda não. Preciso de um tempo.", "expressao": "1eka"}))
        for state in ("BROKEN","DISTRESSED"):
            for question in ("Me dá um beijo", "faz um favor", "vamos conversar por horas"):
                out = self.request({"estado":state,"mensagem":question})[1]
                self.assertEqual(out, {"texto": "Ainda não. Preciso de um tempo.", "expressao": "1eka", "recusa": True})
                prompt = json.loads(self.fetch.call_args.args[0].data)["messages"][0]["content"]
                self.assertIn("Recuse", prompt)

    def test_initiative(self):
        from bridge import relationship as r
        from bridge.i18n import select
        for lang, word, persona_word in (("en","new topic","bring up a topic"),
                                         ("pt-BR","assunto novo","puxar um assunto")):
            select(lang)
            self.assertIn(persona_word, r.tr("persona"))
            rec = {"turnos": 3}
            self.assertNotIn(word, r.instruction("NORMAL","",rec,"oi")[0])
            rec["turnos"] = 4
            self.assertIn(word, r.instruction("NORMAL","",rec,"oi")[0])
            rec = {"turnos": 1, "ultima": "2000-01-01"}
            self.assertIn(word, r.instruction("NORMAL","",rec,"oi")[0])
        select("en")

    def test_care(self):
        from bridge.relationship import STATES
        for state in STATES:
            for text in ("estou sem esperança", "quero me machucar, me abraça"):
                out = self.request({"estado":state,"mensagem":text})[1]
                self.assertIn("confiança",out["texto"])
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
        refusal = {"en": "I need some space right now.",
                   "pt-BR": "Ainda estou magoada. Preciso de um pouco de distância."}
        for mode in ("en","pt-BR","auto"):
            for msg, target in [("Can I have a kiss?", "en" if mode == "en" else "pt-BR" if mode == "pt-BR" else "en"),
                                ("Me dá um beijo", "en" if mode == "en" else "pt-BR")]:
                def respond(req, timeout, target=target):
                    prompt = json.loads(req.data)["messages"][0]["content"]
                    self.assertIn("Refuse" if target == "en" else "Recuse", prompt)
                    self.assertIn("only in English" if target == "en" else "pt-BR", prompt)
                    return completion(json.dumps({"texto": refusal[target], "expressao": "1eka"}))
                self.fetch.side_effect = respond
                out = self.request({"idioma":mode,"estado":"UPSET","mensagem":msg})[1]
                self.assertEqual(out, {"texto": refusal[target], "expressao": "1eka", "recusa": True})
            for msg, word in [("I want to hurt myself", "trust"), ("Estou sem esperança", "confiança")]:
                target = "en" if mode == "en" or (mode == "auto" and msg.isascii()) else "pt-BR"
                expected = "trust" if target == "en" else "confiança"
                self.fetch.side_effect = None
                out = self.request({"idioma":mode,"estado":"UPSET","mensagem":msg})[1]
                self.assertIn(expected, out["texto"])
                self.assertEqual(out["expressao"], "1ekc")

    def test_catalog(self):
        from bridge.i18n import TEXTS
        import re
        from pathlib import Path
        for key,pair in TEXTS.items():
            self.assertEqual(set(pair),{"en","pt-BR","es"},key)
            self.assertEqual(re.findall("%[sd]",pair["en"]),re.findall("%[sd]",pair["es"]),key)
            self.assertTrue(all(v.strip() for v in pair.values()),key)
            self.assertEqual(re.findall("%[sd]",pair["en"]),re.findall("%[sd]",pair["pt-BR"]),key)
        for kind in ("romance","cold","favor","long"):
            for suffix in ("","1","2","3"):
                self.assertIn(kind+suffix, TEXTS)
        files = list(Path("bridge").glob("*.py"))+list(Path("submod/ConversaLivre").glob("*.rpy"))
        for path in files:
            text=path.read_text(encoding="utf8")
            for key in re.findall(r'(?:\btr\("|ddlcia\.txt_)([a-zA-Z_]+)',text):
                if key == "size":
                    for size in ("Long","Medium","Short"): self.assertIn(key+size,TEXTS)
                    continue
                if key == "size_":
                    for size in ("long","medium","short"): self.assertIn(key+size,TEXTS)
                    continue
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
            from bridge.i18n import PACKAGE
            fallback={"en":"preference","es":"preferencia","pt-BR":"gosto"}[PACKAGE]
            for lang, label in (("pt-BR","gosto"),("en","preference"),("es","preferencia"),("auto",fallback)):
                self.assertIn(label,str(self.request({"acao":"memoria","idioma":lang})))
                self.assertEqual(before,self.http.memory.read_bytes())
            self.request({"acao":"esquecer","termo":"jazz","idioma":"pt-BR"})
            self.assertNotIn("jazz",self.http.memory.read_text())

    def test_package_filter(self):
        from build_release import check
        for prefix in (b"sk-", b"AIza", b"Bearer ", b"xai-"):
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
        self.assertEqual(len(app.decode(data,"gemini")["expressoes"]),7)

    def test_no_extra_boxes_on_refusal(self):
        self.fetch.return_value = completion(json.dumps({"falas":["a","b"]}))
        result = self.request({"estado":"UPSET","mensagem":"Me dá um beijo"})[1]
        self.assertEqual(result["expressao"],"1ekc")
        self.assertNotIn("expressoes",result)

    def test_sprite_branches(self):
        from pathlib import Path
        src = Path("submod/ConversaLivre/conversa_livre.rpy").read_text(encoding="utf8")
        self.assertEqual(len(app.EXPRESSIONS),17)
        for code in app.EXPRESSIONS:
            self.assertIn('m '+code+' "[ddlcia_line]"',src)

    def test_chat_ui_and_affection(self):
        from pathlib import Path
        src = Path("submod/ConversaLivre/conversa_livre.rpy").read_text(encoding="utf8")
        for part in ('screen ddlcia_input(prompt)', 'input id "input"', 'ddlcia.player_name()',
                     'Return("/memoria")', 'Return("/config")', 'Return("/sair")',
                     'screen="ddlcia_input"', 'aff_range=(mas_aff.BROKEN, None)',
                     'def adjust(message, demo, refused=False)', 'mas_gainAffection(amount=amount)',
                     'persistent._ddlcia_changes = True'):
            self.assertIn(part, src)
        self.assertNotIn("mas_isMoniDis", src)
        for name in ("panel.png", "field.png", "button.png", "button_hover.png"):
            self.assertTrue((Path("submod/ConversaLivre/ui") / name).is_file(), name)
