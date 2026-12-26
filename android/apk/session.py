import threading
import mobile, server

original = server.fetch
http = None

def launch(directory, provider, key, model, pin=None):
    global http
    stop()
    mobile.HOME = mobile.Path(directory)
    offline = provider == 'demo'
    data = dict(quick=True, language='pt-BR')
    if not offline:
        data.update(provider=provider, api_key=key)
        if model:
            data['model'] = model
    server.fetch = original
    http = mobile.start(server.configure(data), offline)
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
