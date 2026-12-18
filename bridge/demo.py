"""Ponte de demonstração sem rede externa, chaves ou configuração privada."""
import time
import json
from i18n import tr


import server


def simulate(request, timeout):
    time.sleep(3)
    return {"choices":[{"message":{"content":json.dumps({"falas":[{"texto":tr(k),"expressao":c} for k,c in [("demoReply","1hua"), ("demoNext","1tuu"), ("demoLast","1euc")]]})}}]}


def main():
    server.fetch = simulate
    with server.make_server(server.configure({}), memory=server.ROOT / "memory-demo.json", demo=True) as http:
        print(tr("demoStart"), flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
