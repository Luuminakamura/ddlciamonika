import getpass
import hmac
import json
import os
from pathlib import Path
import secrets
import sys
import time
import server
import demo

HOME = Path.home() / '.conversa-livre'
PORT = 18766


class MobileHandler(server.Handler):
    def allowed(self):
        if not super().allowed():
            return False
        code = self.headers.get('X-CL-Code', '').encode('utf8')
        with self.server.guard:
            now = time.monotonic()
            if now < self.server.blocked:
                return False
            if hmac.compare_digest(code, self.server.pin):
                self.server.failures = 0
                return True
            self.server.failures += 1
            if self.server.failures >= 5:
                self.server.failures = 0
                self.server.blocked = now + 15
            return False


def start(cfg, offline, port=PORT):
    path = HOME / ('demo.json' if offline else 'memory.json')
    server.mobile_revision(HOME, cfg, offline)
    http = server.make_server(cfg, port, path, offline)
    http.RequestHandlerClass = MobileHandler
    http.pin = ('%08d' % secrets.randbelow(100000000)).encode('ascii')
    http.guard = server.threading.Lock()
    http.failures = http.blocked = 0
    if offline:
        server.fetch = demo.simulate
    return http


def choose():
    path = HOME / 'config.json'
    print('0 Demo offline | 1 Gemini | 2 OpenAI | 3 Grok | 4 AionLabs | 5 Local | 6 Groq | 7 OpenRouter')
    if path.exists():
        print('Enter = usar configuração salva / use saved settings')
    choice = input('> ').strip()
    if choice == '0':
        return server.configure({'quick': True}), True
    if not choice and path.exists():
        return server.configure(json.loads(path.read_text('utf8'))), False
    provider = {'1':'gemini','2':'openai-compat','3':'grok','4':'aionlabs','5':'ollama','6':'groq','7':'openrouter'}.get(choice)
    if not provider:
        raise ValueError()
    url, model = server.DEFAULTS[provider]
    data = dict(provider=provider, quick=True, language='pt-BR')
    if provider == 'ollama':
        data['base_url'] = input('URL local [' + url + '] ').strip() or url
    else:
        if not sys.stdin.isatty():
            raise ValueError()
        key = getpass.getpass('API key (oculta / hidden) > ').strip()
        if not key or not key.isascii() or not key.isprintable() or ' ' in key or '://' in key:
            raise ValueError()
        data['api_key'] = key
    data['model'] = input('Modelo / model [' + model + '] ').strip() or model
    cfg = server.configure(data)
    if input('Salvar em texto simples no Termux? / Save as plain text? [s/y/N] ').lower() in ('s','y'):
        server.save(path, data)
    return cfg, False


def main():
    os.umask(0o077)
    HOME.mkdir(mode=0o700, exist_ok=True)
    cfg, offline = choose()
    with start(cfg, offline) as http:
        print('Conversa Livre 0.3.3 •', 'DEMO' if offline else cfg['provider'])
        print('Código / Pairing code:', http.pin.decode(), flush=True)
        print('Ctrl+C = parar / stop')
        http.serve_forever()


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (OSError, ValueError):
        sys.exit('Confira a configuração e a porta 18766 / Check settings and port 18766.')
