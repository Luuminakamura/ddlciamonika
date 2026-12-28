import threading
import mobile, server

original = server.fetch
http = None

def launch(directory, provider, key, model, pin=None, length="medium", paid="no"):
    global http
    stop()
    mobile.HOME = mobile.Path(directory)
    offline = provider == 'demo'
    data = dict(quick=True, paid_choice=paid=="yes", length=length, language='pt-BR')
    if not offline:
        data.update(provider=provider, api_key=key)
        if model:
            data['model'] = model
    server.fetch = original
    http = mobile.start(server.configure(data), offline)
    http.lookup_key = lookup_key
    if pin and len(pin)==8 and pin.isdigit():
        http.pin = pin.encode("ascii")
    threading.Thread(target=http.serve_forever, daemon=True).start()
    return http.pin.decode()

def stop():
    global http
    if http:
        http.shutdown()
        http.server_close()
        http = None


def attach(name, text):
    if http is None:
        raise ValueError()
    server.stage(http, name, text.encode())

def connection(language, revision=""):
    server.select(language)
    active = http
    if active is None:
        return ""
    if not revision:
        return active.cfg["revision"] + "|" + ("demo" if active.demo else active.cfg["provider"])
    if active.cfg["revision"] != revision:
        return ""
    return server.checked_probe(active, active.cfg)

def transfer(action, raw="", token=""):
    active = http
    if active is None or not active.slot.acquire(False):
        return ""
    try:
        return server.backup(active,active.cfg,action,raw,token)
    except Exception:
        return ""
    finally:
        active.slot.release()


def asset(language,name,encoded,confirm):
    import base64,json
    server.select(language)
    active=http
    if not active or active.demo:
        return json.dumps({"error":server.tr("err_anexo")})
    try:
        value=server.validate_document(name,base64.b64decode(encoded,validate=True))
        if confirm=="yes":
            server.install_document(active,value)
            return json.dumps({"notice":server.tr("staged")})
        return json.dumps({"image":isinstance(value,dict),"text":value if isinstance(value,str) else "",
                           "warning":server.tr("preview"),"title":server.tr("fileBtn")})
    except server.DocumentError as exc:
        return json.dumps({"error":server.tr(exc.args[0])})
    except Exception:
        return json.dumps({"error":server.tr("fileBad")})

def lookup_key(provider):
    try:
        from java import jclass
        return str(jclass("br.clivre.mobile.Controls").reserveKey(provider) or "")
    except Exception:
        return ""
