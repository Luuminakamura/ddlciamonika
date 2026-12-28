"""Ponte local para o submod Conversar livremente."""
import json
import hashlib
import datetime
if __package__:
    from . import relationship as rel, club
else:
    import relationship as rel, club
import os
import sys
if getattr(sys,"frozen",False) and hasattr(sys,"_MEIPASS"):
    sys.path.append(os.path.join(sys._MEIPASS,"file_stdlib.zip"))
import socket
import re
from urllib.error import HTTPError
from http.client import HTTPException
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
    "groq": ("https://api.groq.com/openai/v1", "openai/gpt-oss-120b"),
    "openrouter": ("https://openrouter.ai/api/v1", "openrouter/free"),
    "ollama": ("http://127.0.0.1:11434/v1", "llama3.2"),
    "openai-compat": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "grok": ("https://api.x.ai/v1", "grok-4.3"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta", "gemini-3.5-flash-lite"),
    "aionlabs": ("https://api.aionlabs.ai/v1", "aion-labs/aion-3.0-mini"),
}
EXPRESSIONS = ('1eua', '1hua', '1eka', '1hksdlb', '1wud', '1ekc', '1hub', '1eub', '1ekbsa', '1rksdla', '1tuu', '1esc', '1euc', '1dkc', '1dka', '1sua', '1wua')
VERSION = "0.3.3"
MAX_BODY = 65536


class ProviderError(Exception):
    pass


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
    if provider in ("grok", "aionlabs", "groq", "openrouter") and url != base:
        raise Invalid()
    if provider == "ollama" and not local:
        raise Invalid()
    cfg = dict(provider=provider, base_url=url, cloud=not local,
               model=field(data.get("model", model), 120),
               language=field(data.get("language", "en"), 40))
    for name, default, low, high in [
        ("max_tokens", 1536, 32, 4096), ("timeout", 25, 1, 60), ("port", 8765, 1024, 65535)
    ]:
        value = data.get(name, default)
        if type(value) is not int or not low <= value <= high:
            raise Invalid()
        cfg[name] = value
    cfg["revision"] = os.urandom(16).hex()
    cfg["length"] = data.get("length", "medium")
    if cfg["length"] not in ("short", "medium", "long"):
        raise Invalid()
    cfg["paid_choice"] = data.get("paid_choice") is True and provider=="openrouter" and cfg["model"]=="openai/gpt-4o-mini"
    cfg["implicit_model"] = "model" not in data
    cfg["quick"] = data.get("quick") is True
    key = data.get("api_key", "")
    if url == base and not local:
        env = {"groq":"GROQ_API_KEY","openrouter":"OPENROUTER_API_KEY","gemini": "GEMINI_API_KEY", "grok": "XAI_API_KEY",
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


def provider_request(cfg, turns, extra="", testing=False, image=None):
    prompt = "" if testing else tr("persona") + " " + extra + " " + tr("size_" + cfg["length"])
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
        if not testing:
            payload["generationConfig"]["responseSchema"]=SCHEMA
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
        if cfg["provider"] == "groq" and cfg["model"] == "openai/gpt-oss-120b":
            payload["max_completion_tokens"] = payload.pop("max_tokens")
            payload["reasoning_effort"] = "low"
            payload["include_reasoning"] = False
            if not testing:
                payload["response_format"] = {"type":"json_object"}
        if cfg["provider"] == "grok" and cfg["model"] == "grok-4.3":
            payload["reasoning_effort"] = "none"
            payload["response_format"] = {"type": "json_object"}
        if cfg["provider"] == "aionlabs":
            # Modelos Aion 2.0/3.0 aceitam "none"; 3.5 e RP recusam ou não usam.
            model = cfg["model"].lower()
            if "aion-2.0" in model or "aion-3.0" in model:
                payload["reasoning_effort"] = "none"
    if image:
        mime,encoded=image["mime"],image["data"]
        if cfg["provider"]=="gemini":
            payload["contents"][-1]["parts"].append({"inline_data":{"mime_type":mime,"data":encoded}})
        else:
            last=payload["messages"][-1]
            payload["messages"][-1]={"role":"user","content":[{"type":"text","text":last["content"]},
                {"type":"image_url","image_url":{"url":"data:"+mime+";base64,"+encoded}}]}
    if testing:
        payload.pop("systemInstruction", None)
        payload.pop("response_format", None)
        if "generationConfig" in payload:
            payload["generationConfig"].pop("responseMimeType", None)
        else:
            payload["messages"] = turns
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


TEXT_FIELDS = ("texto","text")
CODES = ("expressao","expression","expresion","expresión")
GROUPS = ("falas","lines","dialogue","dialog","dialogo","diálogo","frases","messages","utterances")
DIALOG_KEY = re.compile(r'^\s*[\[{(]*\s*["\'](?:'+"|".join(TEXT_FIELDS+CODES+GROUPS)+r')["\']\s*:',re.I)
SCHEMA = {"type":"OBJECT","required":["falas"],"properties":{"falas":{"type":"ARRAY","items":{
    "type":"OBJECT","required":["texto","expressao"],"properties":{
        "texto":{"type":"STRING"},"expressao":{"type":"STRING","enum":list(EXPRESSIONS)}}}}}}


def dialogue(raw, depth=0):
    if depth>4 or not isinstance(raw,str) or not raw.strip():
        raise ValueError()
    raw=raw.strip()
    fence=re.fullmatch(r"```(?:json)?\s*(.*?)\s*```",raw,re.S|re.I)
    source=fence[1] if fence else raw
    if source.startswith("(") and source.endswith(")") and DIALOG_KEY.match(source):
        source="{"+source[1:-1]+"}"
    try:
        obj=json.loads(source)
    except ValueError:
        source=re.sub(r"^```(?:json)?\s*","",source,flags=re.I)
        if not DIALOG_KEY.match(source) and not re.match(r'^\[\s*"',source):
            if re.match(r'^.{1,48}[:：]\s*\{\s*"(?:text|texto|lines|falas)"\s*:',source,re.I) and not source.endswith("}"):
                raise ValueError()
            prefix=re.match(r'^\s*[\[{(]\s*"([^"]*)"?\s*$',source)
            if prefix and prefix[1] in TEXT_FIELDS+CODES+GROUPS:
                raise ValueError()
            return {"texto":raw}
        # Some providers emit a sequence of complete top-level line objects.
        if re.match(r'^\{\s*"(?:text|texto|expression|expressao|expresion|expresión)"',source):
            paragraphs=[]
            while source:
                obj,pos=json.JSONDecoder().raw_decode(source)
                if not isinstance(obj,dict) or not any(k in obj for k in TEXT_FIELDS):
                    raise ValueError()
                paragraphs.append(obj)
                source=source[pos:].lstrip()
                if source.startswith(","):
                    source=source[1:].lstrip()
            return dialogue(json.dumps(paragraphs),depth+1)
        # Only complete elements of the outer array may be salvaged.
        head=re.match(r'^\s*(?:\{\s*"(?:'+"|".join(GROUPS)+r')"\s*:\s*)?\[\s*',source)
        if not head:
            raise ValueError()
        parts=[]
        pos=head.end()
        while pos<len(source):
            try:
                item,pos=json.JSONDecoder().raw_decode(source,pos)
            except ValueError:
                break
            parts.append(item)
            sep=re.compile(r'\s*,\s*').match(source,pos)
            if not sep:
                break
            pos=sep.end()
        if not parts:
            raise ValueError()
        obj=parts
    if isinstance(obj,str):
        return dialogue(obj,depth+1) if obj.strip().startswith(('{','[','(','```')) else {"texto":obj}
    if isinstance(obj,dict):
        key=next((k for k in GROUPS if k in obj),None)
        if key:
            obj=obj[key]
            if not isinstance(obj,list):
                raise ValueError()
        elif not any(k in obj for k in TEXT_FIELDS+CODES):
            return {"texto":raw}
        else:
            obj=[obj]
    if not isinstance(obj,list):
        return {"texto":raw}
    lines=[]
    for item in obj:
        if isinstance(item,str):
            item={"texto":item}
        if not isinstance(item,dict):
            raise ValueError()
        text=next((item[k] for k in TEXT_FIELDS if k in item),None)
        if not isinstance(text,str) or not text.strip():
            raise ValueError()
        if DIALOG_KEY.match(text):
            lines.extend(dialogue(text,depth+1)["falas"])
        else:
            lines.append({"texto":text,"expressao":next((item[k] for k in CODES if k in item),None)})
    return {"falas":lines}


def visible(data,provider):
    if provider=="gemini":
        if data.get("promptFeedback",{}).get("blockReason"):
            raise ValueError()
        candidate=data["candidates"][0]
        if candidate.get("finishReason") not in (None,"STOP","MAX_TOKENS") or any(
                r.get("blocked") for r in candidate.get("safetyRatings",[])):
            raise ValueError()
        parts=candidate["content"]["parts"]
    else:
        choice=data["choices"][0]
        if choice.get("finish_reason") not in (None,"stop","length") or choice["message"].get("refusal"):
            raise ValueError()
        parts=choice["message"]["content"]
        if isinstance(parts,str):
            return parts.strip()
    return "".join(p["text"] for p in parts if not p.get("thought") and
                   p.get("type","text") in ("text","output_text") and isinstance(p.get("text"),str)).strip()


def display_answer(raw):
    try:
        return decode({"choices":[{"message":{"content":raw}}]},"legacy")["texto"]
    except (ValueError,TypeError,LookupError,RecursionError):
        return ""


def error_kind(exc):
    code=exc.code
    kind={400:"request",401:"auth",403:"auth",402:"quota",404:"endpoint",429:"quota"}.get(
        code,"service" if code>=500 else "provedor")
    try:
        if code in (400,403,404):
            reason=exc.read(8192).lower()
            if any(x in reason for x in (b"api_key_invalid",b"api key not valid",b"invalid_api_key")):
                return "auth"
            if b"model" in reason and code!=403:
                return "endpoint"
    except OSError:
        pass
    finally:
        exc.close()
    return kind


def decode(data, provider):
    raw=visible(data,provider)
    result = dialogue(raw)
    if not isinstance(result, (list, dict)):
        raise ValueError()
    items = result if isinstance(result, list) else result.get("falas", [result])
    if not isinstance(items, list):
        raise ValueError()
    lines, codes = [], []
    remaining = 4096
    for item in items:
        if isinstance(item, str):
            item = {"texto": item}
        if not isinstance(item, dict) or not isinstance(item.get("texto"), str):
            raise ValueError()
        text = item["texto"].strip()
        text.encode("utf-8")
        code = item.get("expressao")
        for paragraph in text.splitlines():
            line = paragraph.strip()
            if not line or remaining <= 0:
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



PUBLIC = ("provider", "base_url", "model", "language", "max_tokens", "length")


def save(path, value):
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf8")
    temp.replace(path)


PREVIOUS_MODELS = {"groq":"llama-3.3-70b-versatile", "openrouter":"openai/gpt-4o-mini"}


def model_error(cfg):
    if cfg["provider"] == "openrouter" and cfg.get("paid_choice"):
        return ""
    if cfg["model"] == PREVIOUS_MODELS.get(cfg["provider"]):
        return "legacy_" + cfg["provider"]
    return ""


def mobile_revision(root, cfg, offline):
    # Track consecutive launches, so A -> B -> A never revives stale options.
    path = root / "selection.json"
    fingerprint = hashlib.sha256(json.dumps(
        [offline, identity(cfg), cfg["model"], cfg["length"]]).encode()).hexdigest()
    try:
        previous = json.loads(path.read_text(encoding="utf8"))
    except (ValueError, FileNotFoundError):
        previous = None
    # An automatic default upgrade is not a new choice in the app.
    if cfg.get("paid_choice"):
        fingerprint = hashlib.sha256((fingerprint + ".paid").encode()).hexdigest()
    accepted = {fingerprint}
    if (cfg.get("implicit_model") and cfg["provider"] in PREVIOUS_MODELS
            and isinstance(previous, dict) and "defaults_v2" not in previous):
        accepted.add(hashlib.sha256(json.dumps(
            [offline, identity(cfg), PREVIOUS_MODELS[cfg["provider"]], cfg["length"]]).encode()).hexdigest())
    if (isinstance(previous, dict) and isinstance(previous.get("selection"), str)
            and previous["selection"] in accepted
            and re.fullmatch("[a-f0-9]{32}", str(previous.get("revision", "")))):
        cfg["revision"] = previous["revision"]
        if previous["selection"] == fingerprint and previous.get("defaults_v2"):
            return
    save(path, {"selection": fingerprint, "revision": cfg["revision"], "defaults_v2": True})


def missing_key(cfg):
    return cfg["cloud"] and cfg["base_url"] == DEFAULTS[cfg["provider"]][0] and not cfg.get("key")


def probe(cfg):
    issue = model_error(cfg)
    if issue:
        return tr("err_" + issue)
    if missing_key(cfg):
        return tr("err_chave_ausente")
    try:
        budget = 512 if cfg["provider"] == "groq" and cfg["model"] == "openai/gpt-oss-120b" else 128
        req = provider_request(dict(cfg, max_tokens=budget), [{"role":"user","content":"Reply OK."}], testing=True)
        response = fetch(req, min(cfg["timeout"], 15))
        if visible(response,cfg["provider"]).strip(' "\n.').lower()=="ok":
            return tr("testOK")
    except HTTPError as exc:
        code = exc.code
        kind=error_kind(exc)
        return tr("err_" + kind) + " (" + str(code) + ")"
    except (URLError, OSError) as exc:
        return tr("err_timeout" if isinstance(getattr(exc, "reason", exc), TimeoutError) else "err_offline")
    except Exception:
        pass
    return tr("err_invalid")


def checked_probe(http, cfg):
    if http.demo:
        return tr("testDemo")
    if not http.slot.acquire(False):
        return tr("err_ocupado")
    try:
        if not missing_key(cfg) and not model_error(cfg):
            try:
                usage(http,True,cfg)
            except ProviderError:
                return club.t(club.LIMIT)
        return probe(cfg)
    finally:
        http.slot.release()


def effective(base, options):
    if not options:
        return base
    if not isinstance(options, dict):
        raise Invalid()
    if options.get("revision") != base["revision"]:
        return base
    options = dict(options)
    options.setdefault("length", base["length"])
    paid = options.pop("paid_choice", False) is True
    if set(options) != set(PUBLIC) | {"revision"}:
        raise Invalid()
    cfg = configure(dict(options, paid_choice=paid, timeout=base["timeout"], port=base["port"]))
    cfg["revision"] = base["revision"]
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
            if line and line.casefold() not in {x.casefold() for x in notes}:
                notes.append(line)
    return {"resumo": "\n".join(notes[-10:]), "historico": turns[-10:]}


REPO = 'Luuminakamura/ddlciamonika'


def check_update(mobile, language):
    import re
    api = 'https://api.github.com/repos/' + REPO + '/releases/latest'
    with build_opener(ProxyHandler({})).open(api, timeout=6) as response:
        release = json.loads(response.read(524288))
    tag = release['tag_name']
    if not re.fullmatch(r'v\d+\.\d+\.\d+(?:\.\d+)?', tag):
        raise Invalid()
    version = tuple(map(int, tag[1:].split('.')))
    version = version + (0,) * (4-len(version))
    current = (0, 3, 3, 0)
    prefix = 'ConversaLivre-' + ('Android-' if mobile else 'ES-' if language == 'es' else 'PT-BR-' if language == 'pt-BR' else '')
    suffix = r'(?:-beta(\d+))?-release\.apk' if mobile else r'\.zip'
    candidates = []
    for asset in release['assets']:
        name = asset['name']
        match = re.fullmatch(re.escape(prefix + tag) + suffix, name)
        if match:
            beta = int(match.group(1) or 999999) if mobile else 0
            if version + (beta,) > current + (999999 if mobile else 0,):
                candidates.append((beta, name))
    if not candidates:
        if version > current:
            raise Invalid()
        return ''
    return 'https://github.com/%s/releases/download/%s/%s' % (REPO, tag, max(candidates)[1])


FILE_LIMIT = 4*1024*1024
TEXT_LIMIT = 12*1024
IMAGE_TYPES = {".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".webp":"image/webp"}


class DocumentError(Invalid):
    pass


def docx_text(raw):
    import io, zipfile
    from xml.etree import ElementTree
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        require(len(archive.infolist())<=1024)
        part=archive.getinfo("word/document.xml")
        require(part.file_size<=2*1024*1024)
        xml=archive.read(part).decode("utf-8-sig")
        require("<!" not in xml and "\x00" not in xml)
    root=ElementTree.fromstring(xml)
    ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    require(root.tag==ns+"document")
    return "\n".join("".join(t.text or "" for t in p.iter(ns+"t")) for p in root.iter(ns+"p"))


def pdf_text(raw):
    import io, logging, warnings
    from pypdf import PdfReader
    from pypdf._configuration import apply_configuration
    logger=logging.getLogger("pypdf")
    logger.propagate=False
    logger.addHandler(logging.NullHandler()) if not logger.handlers else None
    require(raw.startswith(b"%PDF-"))
    with warnings.catch_warnings(), apply_configuration(zlib_maximum_output_length=8388608,
            maximum_declared_stream_length=8388608, array_based_stream_maximum_output_length=8388608):
        warnings.simplefilter("ignore")
        reader=PdfReader(io.BytesIO(raw))
        require(not reader.is_encrypted)
        if len(reader.pages)>30:
            raise DocumentError("fileLarge")
        pages=[]
        for page in reader.pages:
            pages.append(page.extract_text() or "")
            if sum(map(len,pages))>TEXT_LIMIT:
                raise DocumentError("fileLarge")
        text="\n".join(pages)
        if not text.strip():
            raise DocumentError("emptyPDF")
        return text


def validate_document(name, raw):
    import base64
    if not isinstance(name,str) or name.lower().endswith('.before-import.json') or Path(name).name.lower() in (
            'config.json','reserve.json','cl_pair.txt','conversalivre-backup.json','memory.json','memory-demo.json','demo.json','selection.json'):
        raise Invalid()
    ext=Path(name).suffix.lower()
    if len(raw)>FILE_LIMIT:
        raise DocumentError("fileLarge")
    try:
        if ext in IMAGE_TYPES:
            mime=IMAGE_TYPES[ext]
            require(len(raw)>20 and ((mime=="image/png" and raw.startswith(b"\x89PNG\r\n\x1a\n"))
                    or (mime=="image/jpeg" and raw.startswith(b"\xff\xd8\xff"))
                    or (mime=="image/webp" and raw.startswith(b"RIFF") and raw[8:12]==b"WEBP")))
            return {"mime":mime,"data":base64.b64encode(raw).decode("ascii")}
        if ext==".pdf":
            text=pdf_text(raw)
        elif ext==".docx":
            text=docx_text(raw)
        else:
            require(ext in (".txt",".md",".csv",".json"))
            if len(raw)>TEXT_LIMIT:
                raise DocumentError("fileLarge")
            text=raw.decode("utf-8-sig")
        text=text.strip()
        if len(text.encode())>TEXT_LIMIT:
            raise DocumentError("fileLarge")
        require(text and not re.search(r'[\x00-\x08\x0b-\x1f]|\b(?:AIza|sk-|gsk_|xai-|Bearer )\S{10,}',text.replace('\r',''),re.I))
        return text
    except Invalid:
        raise
    except Exception:
        raise Invalid() from None


def install_document(server,content):
    import uuid,time
    token=uuid.uuid4().hex
    server.attachment=(token,content,time.monotonic()+1800)
    def expire():
        current=server.attachment
        if current and current[0]==token:
            server.attachment=None
    if getattr(server,"expiry",None):
        server.expiry.cancel()
    server.expiry=threading.Timer(1800,expire)
    server.expiry.daemon=True
    server.expiry.start()


def stage(server,name,raw):
    install_document(server,validate_document(name,raw))


def text_only(cfg):
    model=cfg["model"].lower().split("/")[-1]
    return model.startswith(("gpt-oss-","llama-3.3-70b","llama3.2:","llama3.1","gpt-3.5","deepseek-r1","o1-mini")) or model in ("llama3.2","gpt-4","gpt-4-turbo-preview")


def pc_attach():
    import sys,base64,io,http.client,tkinter as tk
    from tkinter import filedialog,messagebox,ttk,scrolledtext
    select("es" if "es" in sys.argv else "pt-BR" if "pt-BR" in sys.argv else "en")
    window=tk.Tk()
    window.withdraw()
    name=filedialog.askopenfilename(parent=window,filetypes=[(tr("fileBtn"),"*.txt *.md *.csv *.json *.pdf *.docx *.png *.jpg *.jpeg *.webp")])
    if not name:
        window.destroy()
        return
    try:
        with open(name,"rb") as f:
            raw=f.read(FILE_LIMIT+1)
        content=validate_document(Path(name).name,raw)
        window.title(tr("fileBtn"))
        ttk.Label(window,text=tr("preview"),wraplength=540).pack(padx=18,pady=12)
        if isinstance(content,dict):
            from PIL import Image
            with Image.open(io.BytesIO(raw),formats=["PNG","JPEG","WEBP"]) as image:
                if image.width*image.height>16000000:
                    raise DocumentError("fileLarge")
                image.thumbnail((550,340))
                stream=io.BytesIO()
                image.convert("RGB").save(stream,"PNG")
                picture=tk.PhotoImage(data=base64.b64encode(stream.getvalue()).decode())
                ttk.Label(window,image=picture).pack()
        else:
            view=scrolledtext.ScrolledText(window,width=65,height=18,wrap="word")
            view.insert("1.0",content)
            view.configure(state="disabled")
            view.pack(padx=14)
    except Exception as exc:
        messagebox.showerror(tr("fileBtn"),tr(exc.args[0] if isinstance(exc,DocumentError) else "fileBad"),parent=window)
        window.destroy()
        return
    def confirm():
        try:
            cfg=desktop_config(ROOT/"config.json")
            data=json.dumps(dict(acao="stage",name=Path(name).name,encoded=base64.b64encode(raw).decode()))
            conn=http.client.HTTPConnection("127.0.0.1",cfg["port"],timeout=25)
            try:
                conn.request("POST","/chat",data,{"Content-Type":"application/json","X-CL-File":"1"})
                require(conn.getresponse().status==200)
            finally:
                conn.close()
            messagebox.showinfo(tr("fileBtn"),tr("staged"),parent=window)
            window.destroy()
        except Exception:
            messagebox.showerror(tr("fileBtn"),tr("offline"),parent=window)
    ttk.Button(window,text=tr("fileBtn"),command=confirm).pack(pady=12)
    window.deiconify()
    window.mainloop()


BACKUP_LIMIT = 32 * 1024 * 1024
BOOK_ACTIONS = ("club","extras","profile","occasion","guardar","album","history","remove","export","inspect","restore","retryInfo","undoInfo","undo","exportInfo")


def require(ok):
    if not ok:
        raise Invalid()


def unique_fields(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def validate_records(records):
    def text(t, limit):
        require(isinstance(t, str) and len(t) <= limit and "\0" not in t)
        t.encode("utf8")
    def date(t):
        text(t, 10)
        require(datetime.date.fromisoformat(t).isoformat() == t)
    def count(n):
        require(type(n) is int and 0 <= n <= 2**53)
    require(isinstance(records, dict))
    for name, rec in records.items():
        require(re.fullmatch('[0-9a-f]{64}', name) and isinstance(rec, dict))
        require(set(rec) <= {"resumo","historico","atos","ultima","turnos","journal","album","imported","profile","celebrated","activity","games","reserve","club"})
        club.validate(rec.get("club",{}))
        validate_extras(rec)
        check_profile(rec.get("profile",{}))
        if "celebrated" in rec: date(rec["celebrated"])
        text(rec.get("resumo",""), 1500)
        count(rec.get("turnos",0))
        count(rec.get("imported",0))
        require(rec.get("imported",0)<=10)
        if "ultima" in rec:
            date(rec["ultima"])
        for key in ("historico","atos","journal","album"):
            require(isinstance(rec.get(key,[]), list))
        require(len(rec.get("historico",[])) <= 10 and len(rec.get("atos",[])) <= 24)
        for msg in rec.get("historico",[]):
            require(isinstance(msg,dict) and set(msg)=={"role","content"} and msg["role"] in ("user","assistant"))
            text(msg["content"], 1000 if msg["role"]=="user" else 4096)
        for act in rec.get("atos",[]):
            require(isinstance(act,dict) and set(act)-{"uso"}=={"tipo","peso","texto","data"})
            require(any(act["tipo"]==k and act["peso"]==w for k,w,_ in rel.ACTS))
            count(act["peso"])
            count(act.get("uso",0))
            text(act["texto"],160)
            date(act["data"])
        for entry in rec.get("journal",[]) + rec.get("album",[]):
            require(isinstance(entry,dict) and set(entry)=={"date","answer","question"})
            if entry["date"] != "":
                date(entry["date"])
            text(entry["answer"],4096)
            text(entry["question"],1000)
    return records


def load_records(path):
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else {}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def safe_copy(records, http, cfg):
    # Never serialize settings. Redact credentials accidentally pasted into dialogue.
    keys = {x.get("key") for x in (cfg, http.cfg)}
    if getattr(http,"config_path",None): keys.update(reserve_keys(http.config_path).values())
    keys.update(os.getenv(k) for k in ("GROQ_API_KEY","OPENROUTER_API_KEY","GEMINI_API_KEY","XAI_API_KEY","OPENAI_API_KEY","AIONLABS_API_KEY"))
    # A label ("chave:", "Bearer", etc.) is not evidence of a credential.
    pattern = re.compile(
        r"\b(?:sk-or-v1-[A-Za-z0-9_-]{32,}|sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}"
        r"|gsk_[A-Za-z0-9_-]{32,}|xai-[A-Za-z0-9_-]{32,}|AIza[A-Za-z0-9_-]{35,})(?!\w)")
    secrets = sorted((k for k in keys if k), key=len, reverse=True)
    def clean(value):
        if isinstance(value,dict):
            return {k:(v if k in ("date","data","role","tipo") else clean(v)) for k,v in value.items()}
        if isinstance(value,list):
            return [clean(v) for v in value]
        if isinstance(value,str):
            for secret in secrets:
                value = value.replace(secret,"*")
            return pattern.sub("*", value)
        return value
    return validate_records(clean(validate_records(records)))


def recovery_path(path):
    return path.with_name(path.stem + ".before-import.json")


def atomic_text(path, content):
    temp = path.with_name(path.name+"."+os.urandom(8).hex()+".tmp")
    try:
        with temp.open("x", encoding="utf8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def file_state(path):
    if not path.exists():
        return None
    require(path.is_file() and not path.is_symlink())
    sha = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            sha.update(chunk)
    return sha.hexdigest()


def desktop_export(http,cfg,body):
    file = http.memory.with_name("ConversaLivre-backup.json")
    state = file_state(file)
    if body["acao"]=="exportInfo":
        token = os.urandom(16).hex()
        http.pending_export = (token,state)
        return {"ok":True,"exists":state is not None,"token":token}
    require(body.get("confirm") is True)
    token = body.get("token")
    if state is not None or token:
        require(token and http.pending_export == (token,state))
    http.pending_export = None
    encoded = backup(http,cfg,"export")
    if state is None:
        with file.open("x",encoding="utf8") as stream:
            stream.write(encoded)
    else:
        require(file_state(file)==state)
        atomic_text(file,encoded)
    return {"ok":True}


def backup(http, cfg, action, raw="", token=""):
    path = http.memory
    current = load_records(path)
    previous_usage=usage(http)
    if action=="export":
        data = {"format":"ConversaLivre","version":1,"records":safe_copy(current,http,cfg),"usage":previous_usage}
        encoded = json.dumps(data,ensure_ascii=False)
        require(len(encoded.encode())<=BACKUP_LIMIT)
        return encoded
    require(isinstance(raw,str) and len(raw.encode())<=BACKUP_LIMIT)
    doc = json.loads(raw,object_pairs_hook=unique_fields)
    require(isinstance(doc,dict) and set(doc)-{"usage"}=={"format","version","records"})
    require(doc["format"]=="ConversaLivre" and type(doc["version"]) is int and doc["version"]==1)
    records = safe_copy(doc["records"],http,cfg)
    new_usage=valid_usage(doc.get("usage",previous_usage))
    if new_usage["day"]!=previous_usage["day"] or new_usage["count"]<previous_usage["count"]:
        new_usage=previous_usage
    stamp = digest([doc,current,previous_usage,http.demo,action in ("undoInfo","undo")])
    if action in ("inspect","undoInfo"):
        http.pending_import = (os.urandom(16).hex(),stamp)
        return http.pending_import[0]
    require(action in ("restore","undo") and token and http.pending_import==(token,stamp))
    http.pending_import = None
    http.writing_draft=http.pending_writing=http.pending_correction=None
    for rec in records.values():
        # A backup cannot grant consent or resume an activity on its own.
        if action=="restore" and "club" in rec:
            prefs=rec["club"]
            for key in ("share","follow","followAI","contextual","journalOn","surprise"):
                if key in prefs:
                    prefs[key]=False
            prefs["event"]=""
        rec["imported"] = len(rec.get("historico",[]))
    # Import and undo both preserve the state they replace. Fail closed on I/O errors.
    previous = backup(http,cfg,"export")
    atomic_text(recovery_path(path),previous)
    save(usage_file(path),new_usage)
    try:
        save(path,records)
    except Exception:
        save(usage_file(path),previous_usage)
        raise
    http.pending_reserve=None
    http.last_reply = False
    http.attachment = None
    return "OK"


def journal(rec):
    if "journal" not in rec:
        rows = []
        question = ""
        for msg in rec.get("historico", []):
            if msg["role"]=="user":
                question = msg["content"]
            else:
                rows.append(dict(date="",question=question,answer=msg["content"]))
                question = ""
        rec["journal"] = rows
    return rec["journal"]


STYLES = ("pDefault", "pFun", "pCalm", "pPoem")
PROFILE_FIELDS = {"nickname":40, "likes":160, "birthday":5, "since":10, "style":12}


def check_profile(profile):
    require(isinstance(profile,dict) and set(profile)<=set(PROFILE_FIELDS))
    for name,value in profile.items():
        require(isinstance(value,str) and len(value)<=PROFILE_FIELDS[name] and value.isprintable())
        if name=="style":
            require(value in STYLES)
        if value and name=="birthday":
            require(re.fullmatch(r"[0-9]{2}-[0-9]{2}",value))
            datetime.date.fromisoformat("2000-"+value)
        if value and name=="since":
            require(datetime.date.fromisoformat(value).isoformat()==value)


def profile_view(rec):
    result = {"style":"pDefault","nickname":"","likes":"","birthday":"","since":""}
    for kind,name in (("apelido","nickname"),("gosto","likes")):
        result[name] = "; ".join(a["texto"] for a in rec.get("atos",[]) if a["tipo"]==kind)[:PROFILE_FIELDS[name]]
    result.update(rec.get("profile",{}))
    return result


def greeting(profile,today):
    md=today.isoformat()[5:]
    lines=[]
    if profile.get("birthday")==md:
        lines.append(tr("pBirth"))
    if md=="12-25":
        lines.append(tr("pXmas"))
    if profile.get("since"):
        start=datetime.date.fromisoformat(profile["since"])
        days=(today-start).days
        if days>0 and (start.isoformat()[5:]==md or days in (30,100,180,500,1000)):
            lines.append(tr("pSince") % days)
    return lines


def profile_action(cfg,body,records,path):
    key=identity(cfg)
    rec=records.setdefault(key,{})
    if body["acao"]=="occasion":
        today=datetime.date.today()
        values=body.get("values",{})
        check_profile(values)
        values.update(rec.get("profile",{}))
        lines=greeting(values,today)
        if not lines or any(r.get("celebrated")==today.isoformat() for r in records.values()):
            return {"ok":True,"lines":[]}
        rec["celebrated"]=today.isoformat()
        save(path,records)
        return {"ok":True,"lines":lines}
    if "values" in body:
        edits=body["values"]
        check_profile(edits)
        if edits.get("since"):
            require(datetime.date.fromisoformat(edits["since"])<=datetime.date.today())
        rec.setdefault("profile",{}).update(edits)
        for name,kind in (("nickname","apelido"),("likes","gosto")):
            if name in edits:
                rec["atos"]=[a for a in rec.get("atos",[]) if a["tipo"]!=kind]
        save(path,records)
    return {"ok":True,"values":profile_view(rec)}


MODES=("freeChat","studyMode","quizMode","storyMode")
RESERVES=("off","ollama","openrouter","groq","gemini","openai-compat","grok","aionlabs")


def validate_extras(rec):
    require(rec.get("activity","freeChat") in MODES)
    require(rec.get("reserve","off") in RESERVES)
    game=rec.get("games",{})
    require(isinstance(game,dict) and set(game)<={"number","attempts","pairs","wins","a","b"})
    for key,n in game.items():
        require(type(n) is int and 0<=n<10**10)
        if key=="number":
            require(1<=n<=100)


def usage_file(path):
    return path.with_name(path.stem+".usage.json")


def valid_usage(data):
    require(isinstance(data,dict) and set(data)=={"day","count"})
    require(isinstance(data["day"],str) and datetime.date.fromisoformat(data["day"]).isoformat()==data["day"])
    require(type(data["count"]) is int and 0<=data["count"]<10**10)
    return data


def usage(http,add=False,cfg=None):
    day=datetime.date.today().isoformat()
    target=usage_file(http.memory) if http.memory else None
    value=valid_usage(load_records(target)) if target and target.exists() else {"day":day,"count":0}
    if value["day"]!=day:
        value={"day":day,"count":0}
    if add and not http.demo:
        records=load_records(http.memory) if http.memory else {}
        limit=records.get(identity(cfg or http.cfg),{}).get("club",{}).get("limit",0)
        if limit and value["count"]>=limit:
            raise ProviderError("limit","LOCAL")
        value["count"]+=1
        if target:
            save(target,value)
    return value


def compose(http,cfg,rec,state,task,facts):
    # One isolated, budgeted call. No history, attachments, or alternate provider.
    if http.demo or missing_key(cfg) or model_error(cfg) or state not in rel.STATES[3:]:
        return
    style=rec.get("profile",{}).get("style","pDefault")
    rules=rel.instruction(state,"",{},"")[0]+" "+tr("dataRule")
    if style!="pDefault":
        rules+=" "+tr(style+"Rule")
    rules+=" "+task+" "+club.t("Use só os dados fornecidos. Não invente fatos, resultados ou datas.|Use only supplied data. Invent no facts, outcomes or dates.|Usa solo los datos. No inventes hechos, resultados ni fechas.")
    try:
        request=provider_request(cfg,[dict(role="user",content=json.dumps(facts,ensure_ascii=False))],rules)
        usage(http,True,cfg)
        http.estimate=(len(request.data)+3)//4
        text=decode(fetch(request,cfg["timeout"]),cfg["provider"])["texto"].strip()
        if text and not (rel.unsafe(text) or rel.wrong_language(text,club.LANG.get()) or sensitive_output(cfg,text)):
            return text
    except (ProviderError,ValueError,LookupError,TypeError,AttributeError,OSError,HTTPException):
        return


def sensitive_output(cfg,text):
    return (cfg.get("key") and cfg["key"] in text) or club.sensitive(text)


def purge(http,records,term,literal=False):
    http.last_reply=False
    http.writing_draft=http.pending_writing=http.pending_correction=None
    http.pending_import=http.pending_reserve=None
    rel.forget(records,term,literal)
    recovery=recovery_path(http.memory)
    if recovery.exists():
        saved=json.loads(recovery.read_text(encoding="utf8"))
        rel.forget(validate_records(saved["records"]),term,literal)
        atomic_text(recovery,json.dumps(saved,ensure_ascii=False))


def extras(http,cfg,body,records):
    rec=records.setdefault(identity(cfg),{})
    edits=body.get("values",{})
    require(isinstance(edits,dict) and set(edits)<={"activity","reserve","play","value"})
    result={"ok":True}
    if "activity" in edits and club.unsaved(rec.get("club",{})):
        return {"draft":True}
    for field in ("activity","reserve"):
        if field in edits:
            rec[field]=edits[field]
    if "activity" in edits and rec.get("club",{}).get("event"):
        rec["club"].update(event="",subject="",draft="",trail="")
    validate_extras(rec)
    if "play" in edits:
        game=rec.setdefault("games",{})
        command=edits["play"]
        value=edits.get("value","")
        if command=="guess":
            if "number" not in game:
                from random import SystemRandom
                game.update(number=SystemRandom().randint(1,100),attempts=0)
            if not value:
                result["reply"]=tr("guessAsk")
            else:
                require(isinstance(value,str) and value.isdigit() and 1<=int(value)<=100)
                game["attempts"]+=1
                if int(value)==game["number"]:
                    game.pop("number")
                    game["wins"]=game.get("wins",0)+1
                    result.update(done=True,reply=tr("guessWin")%(game["attempts"],game["wins"]))
                else:
                    result["reply"]=tr("guessMore" if int(value)<game["number"] else "guessLess")
        elif command=="either":
            require(value in ("","a","b"))
            if value:
                game[value]=game.get(value,0)+1
                game["pairs"]=game.get("pairs",0)+1
            index=game.get("pairs",0)%8
            result.update(question=tr("pair%d"%index),choice="a" if index in (0,3,5,6) else "b")
        else:
            raise Invalid()
    if edits:
        validate_extras(rec)
        save(http.memory,records)
    result.update(activity=rec.get("activity","freeChat"),reserve=rec.get("reserve","off"),count=usage(http)["count"])
    return result


def reserve_keys(path):
    try:
        data = json.loads(path.with_name("reserve.json").read_text("utf8"))
    except FileNotFoundError:
        return {}
    require(isinstance(data,dict))
    for name,key in data.items():
        require(name in DEFAULTS and name != "ollama")
        field(key,4096)
    return data


def store_reserve(path,data):
    name=data["provider"]
    require(name in DEFAULTS and name!="ollama")
    keys=reserve_keys(path)
    keys[name]=field(data["api_key"],4096)
    save(path.with_name("reserve.json"),keys)


def secondary(http,base,cfg,record,source):
    name=record.get("reserve","off")
    if name=="off" or name==cfg["provider"] or http.demo:
        return None
    alt=configure(dict(provider=name,language=cfg["language"],length=cfg["length"],
                       max_tokens=cfg["max_tokens"],timeout=cfg["timeout"]))
    if identity(alt)==identity(base) and base.get("key"):
        alt["key"]=base["key"]
    if getattr(http,"config_path",None):
        saved=reserve_keys(http.config_path).get(name)
        if saved:
            alt["key"]=saved
    if source and missing_key(alt) and getattr(http,"lookup_key",None):
        credential=http.lookup_key(name)
        if credential:
            alt["key"]=field(credential,4096)
    return alt


def consent_stamp(cfg,alt,record,body):
    return digest([identity(cfg),cfg["revision"],cfg["model"],identity(alt),alt["model"],record,body])


def library(http,cfg,body):
    action = body["acao"]
    path = http.memory
    require(path is not None)
    if action=="club":
        return club.panel(sys.modules[__name__],http,cfg,body.get("values",{}))
    if action in ("exportInfo","export"):
        require(not hasattr(http,"pin"))
        return desktop_export(http,cfg,body)
    if action in ("inspect","restore","undoInfo","undo"):
        if action in ("undoInfo","undo"):
            file = recovery_path(path)
            if not file.exists():
                return {"ok":False}
        else:
            require(not hasattr(http,"pin"))
            file = path.with_name("ConversaLivre-backup.json")
        with file.open("rb") as stream:
            raw = stream.read(BACKUP_LIMIT+1).decode("utf8")
        require(action not in ("restore","undo") or body.get("confirm") is True)
        return {"ok":True,"token":backup(http,cfg,action,raw,body.get("token"))}
    key = identity(cfg)
    records = load_records(path)
    if action=="extras":
        return extras(http,cfg,body,records)
    if action in ("profile","occasion"):
        return profile_action(cfg,body,records,path)
    rec = records.get(key,{})
    rows = journal(rec)
    album = rec.setdefault("album",[])
    if action in ("guardar","retryInfo"):
        if not rows or (http.last_reply is not None and http.last_reply != (key,digest(rows[-1]))):
            return {"ok":False,"empty":True}
        last = rows[-1]
        if action=="retryInfo":
            if rec.get("imported",0) >= len(rec.get("historico",[])):
                return {"ok":False}
            http.last_reply = (key,digest(last))
            return {"ok":bool(last["question"]),"token":digest(last)}
        item = dict(date=datetime.date.today().isoformat(),answer=last["answer"],question="")
        if item not in album:
            album.append(item)
            save(path,records)
        return {"ok":True}
    index = body.get("index",0)
    require(type(index) is int and index>=0)
    entries = rows if action=="history" else album
    if index>=len(entries):
        return {"ok":False,"empty":True}
    entry = entries[-index-1]
    if action=="remove":
        require(body.get("confirm") is True and body.get("token")==digest(entry))
        album.pop(-index-1)
        save(path,records)
        return {"ok":True}
    return {"ok":True,"entry":dict(entry,answer=display_answer(entry["answer"])),"token":digest(entry),"more":index+1<len(entries),"total":len(entries)}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Não registrar mensagens, URLs ou credenciais.

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def reply(self, status, data):
        if "erro" in data:
            data["mensagem"] = tr("err_" + data["erro"])
            if "codigo" in data:
                data["mensagem"] += " (" + data["codigo"] + ")"
        raw = json.dumps(data,ensure_ascii=False).encode()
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
            upload=self.headers.get("X-CL-File")=="1" and not hasattr(self.server,"pin")
            if not 0 < size <= (6*1024*1024 if upload else MAX_BODY):
                return self.reply(413, {"erro": "tamanho"})
            body = json.loads(self.rfile.read(size).decode("utf-8"))
            if not isinstance(body, dict):
                raise Invalid()
            if upload and body.get("acao")!="stage":
                raise Invalid()
            base = desktop_config(self.server.config_path) if self.server.config_path else self.server.cfg
            options = body.get("opcoes")
            cfg = effective(base, options)
            if body.get("acao") == "config" and body.get("editar") and cfg is base:
                raise Invalid()
            language = body.get("idioma", cfg["language"])
            if language not in ("en","pt-BR","es","auto"):
                raise Invalid()
            target = select(language, str(body.get("mensagem", "")))
            cfg = dict(cfg, language=language)
            action = body.get('acao')
            if action == "probe":
                if (body.get("consentimento") is not True or body.get("destino") != identity(cfg)
                        or body.get("revision") != cfg["revision"] or body.get("model") != cfg["model"]):
                    return self.reply(403, {"erro":"consentimento"})
                return self.reply(200, {"result":checked_probe(self.server, cfg)})
            if action in BOOK_ACTIONS:
                if not self.server.slot.acquire(timeout=0.1):
                    return self.reply(429,{"erro":"ocupado"})
                try:
                    return self.reply(200,library(self.server,cfg,body))
                except (OSError,ValueError,TypeError,KeyError,RecursionError,OverflowError):
                    return self.reply(400,{"erro":"arquivo"})
                finally:
                    self.server.slot.release()
            if action == 'update':
                try:
                    url = check_update(self.server.server_port == 18766, target)
                    return self.reply(200, {'ok':True, 'url':url})
                except Exception:
                    return self.reply(200, {'ok':False})
            if action == "stage" and not hasattr(self.server,"pin"):
                import base64
                try:
                    raw=base64.b64decode(body["encoded"],validate=True) if upload else field(body.get("text"),TEXT_LIMIT).encode()
                    stage(self.server,body.get("name"),raw)
                except (KeyError,TypeError,ValueError):
                    return self.reply(400,{"erro":"anexo"})
                return self.reply(200,{"ok":True})
            import time
            doc = self.server.attachment
            if doc and time.monotonic() >= doc[2]:
                doc = None
            if doc and isinstance(doc[1],dict) and text_only(cfg):
                if action=="anexo":
                    return self.reply(200,{"ok":False,"vision":False})
                if body.get("anexo"):
                    return self.reply(400,{"erro":"vision"})
            if action == 'anexo':
                return self.reply(200, {'ok':bool(doc and not self.server.demo), 'id':doc[0] if doc else ''})
            if action in ('descartar', 'apagar'):
                self.server.attachment = None
                if action == 'descartar':
                    return self.reply(200, {'ok':True})
            attached = body.get('anexo')
            invite = body.get('convite') is True
            if attached and (invite or not doc or attached != doc[0] or body.get('destino') != identity(cfg)):
                return self.reply(400, {'erro':'anexo'})
            if body.get("acao") == "config":
                info = {k: cfg[k] for k in PUBLIC}
                info["model_issue"] = model_error(cfg)
                info.update(version=VERSION,paid_choice=cfg["paid_choice"], revision=cfg["revision"], cloud=cfg["cloud"], destino=identity(cfg), demo=self.server.demo)
                return self.reply(200, info)
            if body.get("acao") == "apagar":
                if not self.server.slot.acquire(timeout=0.1):
                    return self.reply(429, {"erro": "ocupado"})
                try:
                    self.server.last_reply = False
                    self.server.pending_import=self.server.pending_reserve=None
                    self.server.writing_draft=self.server.pending_writing=self.server.pending_correction=None
                    limits={k:{"club":{"limit":r["club"]["limit"]}}
                            for k,r in load_records(self.server.memory).items()
                            if r.get("club",{}).get("limit")}
                    recovery_path(self.server.memory).unlink(missing_ok=True)
                    if limits:
                        save(self.server.memory,limits)
                    else:
                        self.server.memory.unlink(missing_ok=True)
                    return self.reply(200, {"ok": True})
                except OSError:
                    return self.reply(500, {"erro": "arquivo"})
                finally:
                    self.server.slot.release()
            if body.get("acao") in ("memoria", "esquecer"):
                if not self.server.slot.acquire(timeout=0.1):
                    return self.reply(429, {"erro": "ocupado"})
                try:
                    path = self.server.memory
                    records = json.loads(path.read_text(encoding="utf8")) if path and path.exists() else {}
                    if body["acao"] == "esquecer":
                        self.server.last_reply = False
                        term = field(body.get("termo"), 500)
                        purge(self.server,records,term)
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
            retry = action=="retry"
            if retry:
                require(not attached and not invite and body.get("confirm") is True and body.get("destino")==identity(cfg))
                require(self.server.memory and self.server.memory.exists())
                rows = journal(load_records(self.server.memory).get(identity(cfg),{}))
                require(rows and rows[-1]["question"] and body.get("token")==digest(rows[-1]))
                body = dict(body,mensagem=rows[-1]["question"],historico=[])
                target = select(language,body["mensagem"])
            turns = messages(body)
            mode, fallback = rel.policy(state, turns[-1]["content"])
            if mode == "recusa":
                # A fixed-size counter per language and boundary. No player text retained.
                with self.server.refusal_lock:
                    count = self.server.refusals.get((target, fallback), 0)
                    self.server.refusals[target, fallback] = (count + 1) % 4
                fallback = rel.variant(fallback, count)
            if mode in ("cuidado", "limite"):
                self.server.last_reply = False
                return self.reply(200, {"texto":fallback, "expressao":"1ekc"})
        except (ValueError, RecursionError, OSError):
            return self.reply(400, {"erro": "entrada"})
        if not self.server.demo and model_error(cfg):
            return self.reply(400, {"erro":model_error(cfg)})
        if cfg["cloud"] and (body.get("consentimento") is not True or
                             body.get("destino", identity(cfg)) != identity(cfg)):
            return self.reply(403, {"erro": "consentimento"})
        if not self.server.demo and missing_key(cfg):
            return self.reply(503, {"erro": "chave_ausente"})
        if not self.server.slot.acquire(timeout=0.1):
            return self.reply(429, {"erro": "ocupado"})
        try:
            path = self.server.memory
            records = {}
            key = identity(cfg)
            if path and path.exists():
                records = json.loads(path.read_text(encoding="utf8"))
            record = records.get(key, {})
            use_reserve=body.pop("reserveConsent",None)
            chosen=cfg
            alt=secondary(self.server,base,cfg,record,False)
            stamp=consent_stamp(cfg,alt,record,body) if alt else None
            if use_reserve is not None:
                pending=self.server.pending_reserve
                self.server.pending_reserve=None
                if (not alt or not pending or not isinstance(use_reserve,dict)
                        or use_reserve.get("allow") is not True or use_reserve.get("token")!=pending[0]
                        or use_reserve.get("dest")!=identity(alt) or time.monotonic()>pending[1]
                        or pending[2]!=stamp):
                    return self.reply(403,{"erro":"consentimento"})
                chosen=secondary(self.server,base,cfg,record,True)
                if missing_key(chosen):
                    return self.reply(503,{"erro":"reserveKey"})
                if attached and isinstance(doc[1],dict) and text_only(chosen):
                    return self.reply(400,{"erro":"vision"})
            prefs=record.get("club",{})
            club.validate(prefs)
            if invite and not mode and state not in rel.STATES[:3]:
                question=club.followup(prefs,datetime.date.today().isoformat())
                if question:
                    if prefs.get("followAI") and not prefs.get("economy"):
                        generated=compose(self.server,cfg,record,state,club.t("Faça uma pergunta aberta, sem presumir resultados.|Ask one open question without presuming outcomes.|Haz una pregunta abierta sin suponer resultados."),{"topic":question})
                        if generated and generated.endswith("?"):
                            question=generated
                    save(path,records)
                    return self.reply(200,{"texto":question,"expressao":"1eua","local":True})
            if not (state in rel.STATES[:3] or retry or attached or invite or mode or prefs.get("event") or record.get("activity","freeChat")!="freeChat"):
                greeting=club.local_reply(prefs,turns[-1]["content"])
                if greeting:
                    self.server.last_reply=False
                    return self.reply(200,{"texto":greeting,"expressao":"1eua","local":True})
            summary = record.get("resumo", "")
            rows = journal(record)
            history = record.get("historico", [])
            if retry:
                if (not rows or digest(rows[-1])!=body["token"] or self.server.last_reply!=(key,body["token"])
                        or len(history)<2 or history[-2]["role"]!="user" or history[-1]["role"]!="assistant"
                        or history[-2]["content"]!=body["mensagem"] or history[-1]["content"]!=rows[-1]["answer"]):
                    return self.reply(400,{"erro":"entrada"})
                history_before_retry=history[-1]["content"]
                history = history[:-2]
            turns = (history + turns)[-11:]
            context = [dict(t, content=(display_answer(t["content"]) if t["role"]=="assistant" else t["content"])[:1000]) for t in turns]
            msg = turns[-1]["content"]
            # No free-form memory fields are interpolated into the system prompt.
            data = {}
            if prefs.get("economy") and summary:
                data["summary"]="\n".join(summary.splitlines()[-4:])[:560]
            if prefs.get("share") and not mode and chosen is cfg:
                data["notes"]=[n["text"] for n in sorted(club.active(prefs,datetime.date.today().isoformat()),key=lambda n:(not n["star"],not n["pin"]))
                               if n["cat"] in (3,4,5) and not club.sensitive(n["text"])][:5]
            if summary and "summary" not in data:
                data["summary"] = summary[:1500]
            imported = min(record.get("imported",0),len(history))
            if imported:
                require(len(history)+1==len(turns))
                data["previous_messages"] = context[:imported]
                context = context[imported:]
            context=[turn for turn in context if turn["content"].strip()]
            visible_acts=[a for a in record.get("atos",[]) if {"gosto":4,"promessa":8}.get(a["tipo"]) not in prefs.get("disabled",[])]
            hints = [dict(act,texto="memory_%d" % n) for n,act in enumerate(visible_acts)]
            extra, mode, _ = rel.instruction(state, body.get("contexto",""), dict(record,atos=hints), msg)
            if not mode and club.context(record):
                data["time"]=club.context(record)
                for source,field_name in (("mas_visit","days_since_visit"),("mas_games","recent_games")):
                    if type(body.get(source)) is int and 0<=body[source]<=100000:
                        data["time"][field_name]=body[source]
                extra+=" "+club.t("Não cobre ausências nem suponha motivos.|Never blame absences or assume reasons.|No reproches ausencias ni supongas motivos.")
            for act,hint in zip(visible_acts,hints):
                if '"' + hint["texto"] + '"' in extra:
                    data[hint["texto"]] = act["texto"]
                if "uso" in hint and not retry:
                    act["uso"] = hint["uso"]
            profile=record.get("profile",{})
            if not mode:
                style=profile.get("style","pDefault")
                if style!="pDefault":
                    extra+=" "+tr(style+"Rule")
                for name in ("likes","nickname"):
                    if profile.get(name) and (name!="nickname" or state not in rel.STATES[:3]):
                        data[name]=profile[name]
            extra += " " + tr("dataRule")
            activity=record.get("activity","freeChat")
            if not mode and not invite and activity!="freeChat":
                extra+=" "+tr(activity+"Rule")
            event=prefs.get("event") if not (mode or invite or attached or state in rel.STATES[:3]) else None
            if event:
                extra+=" "+club.t(club.ACTIVITIES[event][2])
                data["topic"]=prefs["subject"]
                data["choices"]=club.itinerary(prefs)
            if data:
                context[-1] = dict(context[-1],content=json.dumps({"memory_data":data},ensure_ascii=False)
                                   + "\n" + tr("message") + msg)
            image=doc[1] if attached and isinstance(doc[1],dict) else None
            if attached:
                extra += ' ' + tr('docRule')
                if not image:
                    context[-1] = dict(context[-1], content=context[-1]['content'] + '\n' + json.dumps({'document':doc[1]},ensure_ascii=False))
            if invite:
                extra += ' ' + tr('inviteRule')
            if prefs.get("economy"):
                context=context[-prefs.get("context",6):]
            req = provider_request(chosen, context, extra, image=image)
            counter=usage(self.server,True,cfg)
            self.server.estimate=(len(req.data)+3)//4
            try:
                output = decode(fetch(req, chosen["timeout"]), "ollama" if self.server.demo else chosen["provider"])
                if any(c.get("key") and c["key"] in output["texto"] for c in (cfg,chosen)):
                    raise ValueError()
            except HTTPError as exc:
                code = exc.code
                kind=error_kind(exc)
                if kind=="quota" and alt and use_reserve is None and not invite and not mode:
                    token=os.urandom(16).hex()
                    self.server.pending_reserve=(token,time.monotonic()+120,stamp)
                    return self.reply(200,{"offer":{"token":token,"dest":identity(alt),
                         "provider":alt["provider"],"model":alt["model"],"url":alt["base_url"]}})
                if image and (kind=="request" or code in (415,422)):
                    kind="vision"
                raise ProviderError(kind, str(code)) from None
            except (URLError, OSError) as exc:
                if isinstance(getattr(exc, "reason", exc), (socket.timeout, TimeoutError)):
                    raise ProviderError("timeout", "TIMEOUT") from None
                raise ProviderError("offline", "NETWORK") from None
            except (ValueError, LookupError, TypeError, AttributeError, RecursionError, HTTPException):
                raise ProviderError("invalid", "INVALID") from None
            if retry and mode and not rel.refusal_ok(output["texto"],target):
                raise ProviderError("invalid","INVALID")
            if retry and (rel.wrong_language(output["texto"],target) or rel.unsafe(output["texto"])):
                raise ProviderError("invalid","INVALID")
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
            limit=prefs.get("limit",0)
            if limit and not self.server.demo and counter["count"]>=limit*.8:
                output["notice"]=club.t("Contador local|Local counter|Contador local")+" %d / %d"%(counter["count"],limit)
            club.enhance(output,prefs,state,msg)
            if attached:
                self.server.last_reply = False
            if club.sensitive(msg) or club.sensitive(output["texto"]):
                self.server.last_reply=False
            elif path and not attached:
                item = dict(date=datetime.date.today().isoformat(),question="" if invite else msg,answer=output["texto"])
                if retry:
                    rows[-1] = item
                else:
                    rows.append(item)
                if not (invite or retry or mode):
                    if event=="poem":
                        prefs["draft"]=(prefs.get("draft","")+"\n"+msg+"\n"+output["texto"]).strip()[:10000]
                    club.write_day(record,item["date"],state)
                if invite:
                    turns = turns[:-1]
                if imported:
                    record["imported"] = max(0,imported-max(0,len(turns)+1-10))
                if event=="poem" and retry and prefs.get("draft"):
                    previous=history_before_retry
                    if prefs["draft"].endswith(previous):
                        prefs["draft"]=(prefs["draft"][:-len(previous)]+output["texto"])[:10000]
                record.update(remember(summary, turns + [{"role": "assistant", "content": output["texto"]}]))
                if not mode and not invite and not retry:
                    if not club.sensitive(msg):
                        rel.annotate(record, msg)
                record["ultima"] = datetime.date.today().isoformat()
                if not retry:
                    record["turnos"] = record.get("turnos", 0) + 1
                records[key] = record
                save(path, records)
                self.server.last_reply = (key,digest(item))
            status = 200
        except ProviderError as exc:
            kind, code = exc.args
            status = 504 if kind == "timeout" else 502
            output = {"erro": kind, "codigo": code}
        except Exception:
            status, output = 502, {"erro": "provedor"}
        finally:
            self.server.slot.release()
        if mode and status != 200 and not retry:
            return self.reply(200, {"texto":fallback, "expressao":"1ekc", "recusa":True})
        self.reply(status, output)


def make_server(cfg, port=None, memory=None, demo=False):
    server = ThreadingHTTPServer(("127.0.0.1", cfg["port"] if port is None else port), Handler)
    server.pending_reserve=None
    server.pending_export = None
    server.pending_import = None
    server.last_reply = None
    server.config_path = None
    server.attachment = None
    server.cfg = cfg
    server.memory = memory
    server.demo = demo
    server.refusal_lock = threading.Lock()
    server.refusals = {}
    server.slot = threading.Lock()
    return server


def desktop_config(path):
    # The configurator atomically replaces config.json. Read metadata and
    # content from the same file, without exposing any key-derived data.
    try:
        with path.open(encoding="utf-8-sig") as stream:
            stamp = os.fstat(stream.fileno()).st_mtime_ns
            cfg = configure(json.load(stream))
    except FileNotFoundError:
        stamp, cfg = 0, configure({})
    cfg["revision"] = identity(cfg) + "-" + str(stamp)
    return cfg


def main():
    import sys
    select("es" if "es" in sys.argv else "pt-BR" if "pt-BR" in sys.argv else "en")
    path = ROOT / "config.json"
    try:
        cfg = desktop_config(path)
        with make_server(cfg, memory=ROOT / "memory.json") as server:
            server.config_path = path
            print(tr("listening") % (cfg["port"], cfg["provider"]), flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError, RecursionError):
        raise SystemExit(tr("startup"))


if __name__ == "__main__":
    main()
