"""Ponte local para o submod Conversar livremente."""
import json
import hashlib
import datetime
if __package__:
    from . import relationship as rel
else:
    import relationship as rel
import os
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit, quote
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

if __package__:
    from .i18n import ROOT, select, tr
else:
    from i18n import ROOT, select, tr
DEFAULTS = {
    "ollama": ("http://127.0.0.1:11434/v1", "llama3.2"),
    "openai-compat": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "grok": ("https://api.x.ai/v1", "grok-4.3"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta", "gemini-3.5-flash-lite"),
    "aionlabs": ("https://api.aionlabs.ai/v1", "aion-labs/aion-3.0-mini"),
}
EXPRESSIONS = ('1eua', '1hua', '1eka', '1hksdlb', '1wud', '1ekc', '1hub', '1eub', '1ekbsa', '1rksdla', '1tuu', '1esc', '1euc', '1dkc')
MAX_BODY = 65536


class Invalid(ValueError):
    pass


def field(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise Invalid()
    value.encode("utf-8")
    return value.strip()


def configure(data):
    if not isinstance(data, dict):
        raise Invalid()
    provider = field(data.get("provider", "ollama"), 32)
    if provider not in DEFAULTS:
        raise Invalid()
    base, model = DEFAULTS[provider]
    url = field(data.get("base_url", base), 512).rstrip("/")
    parsed = urlsplit(url)
    local = parsed.hostname in ("127.0.0.1", "localhost", "::1")
    if (parsed.scheme not in ("http", "https") or not parsed.hostname
            or parsed.username is not None or parsed.query or parsed.fragment
            or (not local and parsed.scheme != "https") or parsed.port == 0):
        raise Invalid()
    if provider in ("grok", "aionlabs") and url != base:
        raise Invalid()
    if provider == "ollama" and not local:
        raise Invalid()
    cfg = dict(provider=provider, base_url=url, cloud=not local,
               model=field(data.get("model", model), 120),
               language=field(data.get("language", "en"), 40))
    for name, default, low, high in [
        ("max_tokens", 512, 32, 1024), ("timeout", 25, 1, 60), ("port", 8765, 1024, 65535)
    ]:
        value = data.get(name, default)
        if type(value) is not int or not low <= value <= high:
            raise Invalid()
        cfg[name] = value
    cfg["quick"] = data.get("quick") is True
    key = data.get("api_key", "")
    if url == base and not local:
        env = {"gemini": "GEMINI_API_KEY", "grok": "XAI_API_KEY",
               "aionlabs": "AIONLABS_API_KEY"}.get(provider, "OPENAI_API_KEY")
        key = key or os.getenv(env)
    if key and provider != "ollama":
        cfg["key"] = field(key, 4096)
    return cfg


def messages(body):
    if not isinstance(body, dict) or not isinstance(body.get("historico", []), list):
        raise Invalid()
    history = []
    for item in body.get("historico", [])[-10:]:
        if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
            raise Invalid()
        history.append(dict(role=item["role"], content=field(item.get("content"), 1000)))
    return history + [dict(role="user", content=field(body.get("mensagem"), 1000))]


def provider_request(cfg, turns, extra=""):
    prompt = tr("persona") + " " + extra
    headers = {"Content-Type": "application/json"}
    url = cfg["base_url"]
    key = cfg.get("key")
    if cfg["provider"] == "gemini":
        url += "/models/" + quote(cfg["model"], safe="") + ":generateContent"
        if key:
            headers["x-goog-api-key"] = key
        payload = {
            "systemInstruction": {"parts": [{"text": prompt}]},
            "contents": [
                {"role": "model" if t["role"] == "assistant" else "user",
                 "parts": [{"text": t["content"]}]} for t in turns
            ],
            "generationConfig": {"maxOutputTokens": cfg["max_tokens"],
                                 "responseMimeType": "application/json"},
        }
        if cfg["model"] == "gemini-2.5-flash":
            payload["generationConfig"]["thinkingConfig"] = {"thinkingBudget": 0}
    else:
        url += "/chat/completions"
        if key:
            headers["Authorization"] = "Bearer " + key
        payload = {"model": cfg["model"], "stream": False,
                   "messages": [{"role": "system", "content": prompt}] + turns}
        limit = "max_completion_tokens" if cfg["base_url"] == DEFAULTS["openai-compat"][0] else "max_tokens"
        payload[limit] = cfg["max_tokens"]
        if cfg["provider"] == "grok" and cfg["model"] == "grok-4.3":
            payload["reasoning_effort"] = "none"
            payload["response_format"] = {"type": "json_object"}
        if cfg["provider"] == "aionlabs":
            # Modelos Aion 2.0/3.0 aceitam "none"; 3.5 e RP recusam ou não usam.
            model = cfg["model"].lower()
            if "aion-2.0" in model or "aion-3.0" in model:
                payload["reasoning_effort"] = "none"
    return Request(url, json.dumps(payload).encode(), headers)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(request, timeout):
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(request, timeout=timeout) as response:
        raw = response.read(MAX_BODY + 1)
    if len(raw) > MAX_BODY:
        raise ValueError()
    return json.loads(raw)


def decode(data, provider):
    if provider == "gemini":
        parts = data["candidates"][0]["content"]["parts"]
        raw = "".join(p["text"] for p in parts if not p.get("thought"))
    else:
        raw = data["choices"][0]["message"]["content"]
    raw = raw.strip()
    if raw.startswith("```") and raw.endswith("```"):
        raw = raw[3:-3].strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()
    result = json.loads(raw) if raw.startswith(("{", "[")) else {"texto": raw}
    items = result if isinstance(result, list) else result.get("falas", [result])
    if not isinstance(items, list):
        raise ValueError()
    lines, codes = [], []
    remaining = 600
    for item in items[:5]:
        if isinstance(item, str):
            item = {"texto": item}
        if not isinstance(item, dict) or not isinstance(item.get("texto"), str):
            raise ValueError()
        text = item["texto"].strip()
        text.encode("utf-8")
        code = item.get("expressao")
        for paragraph in text.splitlines():
            line = paragraph.strip()
            if not line or remaining <= 0 or len(lines) >= 5:
                continue
            lines.append(line[:remaining])
            codes.append(code if code in EXPRESSIONS else "1eua")
            remaining -= len(lines[-1]) + 1
    if not lines:
        raise ValueError()
    output = {"texto": "\n".join(lines), "expressao": codes[0]}
    if len(lines) > 1:
        output["expressoes"] = codes
    return output



PUBLIC = ("provider", "base_url", "model", "language", "max_tokens")


def save(path, value):
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf8")
    temp.replace(path)


def effective(base, options):
    if not options:
        return base
    if not isinstance(options, dict) or set(options) != set(PUBLIC):
        raise Invalid()
    cfg = configure(dict(options, timeout=base["timeout"], port=base["port"]))
    if base.get("quick") and identity(base) != identity(cfg):
        return base
    if (cfg["provider"], cfg["base_url"]) == (base["provider"], base["base_url"]) and base.get("key"):
        cfg["key"] = base["key"]
    return cfg


def identity(cfg):
    return hashlib.sha256((cfg["provider"]+"|"+cfg["base_url"]).encode()).hexdigest()


def remember(previous, turns):
    # Resumo extrativo local, sem uma segunda chamada à API.
    notes = previous.splitlines()
    for turn in turns[:-10]:
        if turn["role"] == "user":
            line = " ".join(turn["content"].split()).split(". ")[0][:140]
            if line and line not in notes:
                notes.append(line)
    return {"resumo": "\n".join(notes[-10:]), "historico": turns[-10:]}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Não registrar mensagens, URLs ou credenciais.

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def reply(self, status, data):
        if "erro" in data:
            data["mensagem"] = tr("err_" + data["erro"])
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def allowed(self):
        return ("Origin" not in self.headers and
                self.headers.get("Host") == "127.0.0.1:%d" % self.server.server_port)

    def do_GET(self):
        if not self.allowed() or self.path != "/status":
            return self.reply(404, {"erro": "rota"})
        cfg = self.server.cfg
        self.reply(200, {k: cfg[k] for k in ("provider", "cloud", "model")})

    def do_POST(self):
        if not self.allowed() or self.path != "/chat":
            return self.reply(404, {"erro": "rota"})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"erro": "formato"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BODY:
                return self.reply(413, {"erro": "tamanho"})
            body = json.loads(self.rfile.read(size).decode("utf-8"))
            if not isinstance(body, dict):
                raise Invalid()
            cfg = effective(self.server.cfg, body.get("opcoes"))
            language = body.get("idioma", cfg["language"])
            if language not in ("en","pt-BR","auto"):
                raise Invalid()
            target = select(language, str(body.get("mensagem", "")))
            cfg = dict(cfg, language=language)
            if body.get("acao") == "config":
                info = {k: cfg[k] for k in PUBLIC}
                info.update(cloud=cfg["cloud"], destino=identity(cfg), demo=self.server.demo)
                return self.reply(200, info)
            if body.get("acao") == "apagar":
                if not self.server.slot.acquire(False):
                    return self.reply(429, {"erro": "ocupado"})
                try:
                    self.server.memory.unlink(missing_ok=True)
                    return self.reply(200, {"ok": True})
                except OSError:
                    return self.reply(500, {"erro": "arquivo"})
                finally:
                    self.server.slot.release()
            if body.get("acao") in ("memoria", "esquecer"):
                if not self.server.slot.acquire(False):
                    return self.reply(429, {"erro": "ocupado"})
                try:
                    path = self.server.memory
                    records = json.loads(path.read_text(encoding="utf8")) if path and path.exists() else {}
                    if body["acao"] == "esquecer":
                        rel.forget(records, field(body.get("termo"), 500))
                        if records:
                            save(path, records)
                        return self.reply(200, {"ok": True})
                    items = rel.describe(records.get(identity(cfg), {}))
                    page = int(body.get("pagina", 0))
                    return self.reply(200, {"ok": True, "itens": items[page:page+4], "mais": len(items)>page+4})
                except OSError:
                    return self.reply(500, {"erro":"arquivo"})
                finally:
                    self.server.slot.release()
            state = body.get("estado", "NORMAL")
            if state not in rel.STATES or not isinstance(body.get("contexto",""), str):
                raise Invalid()
            turns = messages(body)
            mode, fallback = rel.policy(state, turns[-1]["content"])
            if mode == "recusa":
                # A fixed-size counter per language and boundary. No player text retained.
                with self.server.refusal_lock:
                    count = self.server.refusals.get((target, fallback), 0)
                    self.server.refusals[target, fallback] = (count + 1) % 4
                fallback = rel.variant(fallback, count)
            if mode in ("cuidado", "limite"):
                return self.reply(200, {"texto":fallback, "expressao":"1ekc"})
        except (ValueError, RecursionError, socket.timeout):
            return self.reply(400, {"erro": "entrada"})
        if cfg["cloud"] and (body.get("consentimento") is not True or
                             body.get("destino", identity(cfg)) != identity(cfg)):
            return self.reply(403, {"erro": "consentimento"})
        if not self.server.demo and cfg["base_url"] in (DEFAULTS["gemini"][0], DEFAULTS["openai-compat"][0], DEFAULTS["grok"][0], DEFAULTS["aionlabs"][0]) and not cfg.get("key"):
            return self.reply(503, {"erro": "chave_ausente"})
        if not self.server.slot.acquire(False):
            return self.reply(429, {"erro": "ocupado"})
        try:
            path = self.server.memory
            records = {}
            key = identity(cfg)
            if path and path.exists():
                records = json.loads(path.read_text(encoding="utf8"))
            record = records.get(key, {})
            summary = record.get("resumo", "")
            turns = (record.get("historico", []) + turns)[-11:]
            context = list(turns)
            if summary:
                context[0] = dict(context[0], content=tr("summary") +
                                  summary[:1500] +  "\n" + tr("message") + context[0]["content"])
            msg = turns[-1]["content"]
            extra, mode, _ = rel.instruction(state, body.get("contexto",""), record, msg)
            req = provider_request(cfg, context, extra)
            output = decode(fetch(req, cfg["timeout"]), cfg["provider"])
            if rel.wrong_language(output["texto"], target):
                output = ({"texto": fallback, "expressao": "1ekc"} if mode else
                          {"texto": tr("wrongLang"), "expressao": "1eka"})
            elif rel.unsafe(output["texto"]):
                output = ({"texto": fallback, "expressao": "1ekc"} if mode else
                          {"texto": tr("unsafe"), "expressao": "1ekc"})
            elif mode:
                # A IA escreve a própria recusa; se concordar ou fugir do tom, usa a fala reserva.
                if rel.refusal_ok(output["texto"], target):
                    codes = output.get("expressoes") or [output["expressao"]]
                    codes = [c if c in rel.REFUSAL_CODES else "1ekc" for c in codes]
                    output = {"texto": output["texto"], "expressao": codes[0]}
                    if len(codes) > 1:
                        output["expressoes"] = codes
                else:
                    output = {"texto": fallback, "expressao": "1ekc"}
            if mode:
                output["recusa"] = True
            if path:
                record.update(remember(summary, turns + [{"role": "assistant", "content": output["texto"]}]))
                if not mode:
                    rel.annotate(record, msg)
                record["ultima"] = datetime.date.today().isoformat()
                record["turnos"] = record.get("turnos", 0) + 1
                records[key] = record
                save(path, records)
            status = 200
        except (TimeoutError, socket.timeout):
            status, output = 504, {"erro": "timeout"}
        except URLError as exc:
            print(tr("serviceError") % getattr(exc, "code", tr("network")), flush=True)
            status = 504 if isinstance(exc.reason, socket.timeout) else 502
            output = {"erro": "timeout" if status == 504 else "provedor"}
        except Exception:
            status, output = 502, {"erro": "provedor"}
        finally:
            self.server.slot.release()
        if mode and status != 200:
            return self.reply(200, {"texto":fallback, "expressao":"1ekc", "recusa":True})
        self.reply(status, output)


def make_server(cfg, port=None, memory=None, demo=False):
    server = ThreadingHTTPServer(("127.0.0.1", cfg["port"] if port is None else port), Handler)
    server.cfg = cfg
    server.memory = memory
    server.demo = demo
    server.refusal_lock = threading.Lock()
    server.refusals = {}
    server.slot = threading.Lock()
    return server


def main():
    import sys
    select("pt-BR" if "pt-BR" in sys.argv else "en")
    path = ROOT / "config.json"
    try:
        cfg = configure(json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {})
        with make_server(cfg, memory=ROOT / "memory.json") as server:
            print(tr("listening") % (cfg["port"], cfg["provider"]), flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError, RecursionError):
        raise SystemExit(tr("startup"))


if __name__ == "__main__":
    main()
