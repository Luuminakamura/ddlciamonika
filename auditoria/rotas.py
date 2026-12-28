"""Executar com Python 3.12, na raiz da 0.3.3, somente sobre o checkout confiável."""

from pathlib import Path
import sys, textwrap, os, json, http.client, threading, types, re, ast
from types import SimpleNamespace as Obj

sys.path[:0] = [str(Path.cwd()), str(Path.cwd() / "tests")]
from test_flows import Flow
from bridge import server as s

sys.modules["server"] = s
sys.path[:0] = [str(Path.cwd() / "android"), str(Path.cwd() / "bridge")]
import mobile


def run(base, lang):
    f = Flow()
    f.setUp()
    try:
        path = Path(base) / "ConversaLivre"
        src = (path / "conversa_livre.rpy").read_text()
        store = Obj(
            persistent=Obj(_ddlcia_options=None),
            mas_curr_affection=4,
            renpy=Obj(
                loadable=lambda k: (
                    path / Path(k).relative_to("Submods/ConversaLivre")
                ).exists()
            ),
        )
        env = dict(
            os=os,
            lang=lambda: lang,
            ui_lang=lambda: lang,
            httplib=http.client,
            json=json,
            store=store,
            folder=str(path),
            PORT=f.http.server_port,
            pairing="00000000",
        )
        if base == "android":
            f.http.RequestHandlerClass = mobile.MobileHandler
            f.http.guard = threading.Lock()
            f.http.failures = f.http.blocked = 0
            f.http.pin = env["pairing"].encode()
        for a, b in [
            ("    def request(", "    session_start ="),
            ("    commands =", "    def dates("),
        ]:
            i = src.index(a)
            exec(textwrap.dedent(src[i : src.index(b, i)]), env)
        counts = [0, 0]

        def go(op, value=""):
            data = env["club_call"](op, value)
            assert data and isinstance(data["buttons"], list) and data["body"], (
                op,
                data,
            )
            counts[0] += 1
            return data

        def click(page, op, value=""):
            actions = [
                row
                for row in page["buttons"]
                if row[1] == op or (op.endswith(":") and row[1].startswith(op))
            ]
            assert len(actions) == 1, (op, page)
            label, action, prompt = actions[0]
            assert bool(prompt) == bool(value) and label, (label, prompt)
            counts[1] += 1
            return go(action, value)

        for cmd, op in env["commands"].items():
            go(op)
        home = go("home")
        for label, action, prompt in home["buttons"]:
            click(home, action)
        click(go("diag"), "report")
        assert f.file.with_name("ConversaLivre-diagnostic.json").exists()
        for key in ["economy", "limit", "context"]:
            click(
                go("save"),
                {"economy": "toggle:economy"}.get(key, key),
                {"limit": "99", "context": "5"}.get(key, ""),
            )
        for key in ["faces", "pauses", "contextual"]:
            click(go("immersion"), "toggle:" + key)
        for key in ["follow", "share"]:
            click(go("mem"), "toggle:" + key)
        for i in range(12):
            page = click(go("mem"), "cat:" + str(i))
            page = click(page, "block:" + str(i))
            assert not any(x[1].startswith("add:") for x in page["buttons"])
            page = click(page, "block:" + str(i))
            page = click(page, "add:" + str(i), "Teste " + str(i))
            page = click(page, "note:")
            for k in ["star:", "pin:", "temp:", "edit:", "drop:"]:
                page = click(page, k, "Edit " + str(i) if k == "edit:" else "")
        click(go("notes"), "toggle:surprise")
        click(go("notes"), "freq")
        click(go("diary"), "toggle:journalOn")
        assert f.fetch.call_count == 0
        assert (
            env["request"]("POST", "/chat", dict(mensagem="sample"))["texto"] == "Hello"
        )
        click(go("letters"), "compose:letters")
        for x in ("letters", "diary"):
            page = click(go(x), "read:" + x + ":0")
            if x == "letters":
                page = click(page, "fav:" + x + ":0")
            click(page, "erase:" + x + ":0")
        for event in ("coffee", "stars", "film", "trip", "poem"):
            page = click(go("dates"), "begin:" + event, "topic")
            assert any(row[1] == "close" for row in page["buttons"])
            if event == "poem":
                assert (
                    env["request"]("POST", "/chat", dict(mensagem="verso"))["texto"]
                    == "Hello"
                )
                click(go("dates"), "keep")
                click(click(go("poems"), "read:poems:0"), "erase:poems:0")
            click(go("dates"), "finish")
        store.mas_curr_affection = 1
        assert not any(b[1].startswith("begin:") for b in go("dates")["buttons"])
        assert f.fetch.call_count == 2
        missing = []
        for row in go("help")["body"].splitlines():
            if row.startswith("/") and '"' + row.split()[0] + '"' not in src:
                missing.append(row.split()[0])
        print(
            base,
            lang,
            "aliases",
            len(env["commands"]),
            "páginas",
            counts[0],
            "ações",
            counts[1],
            "itens da ajuda sem literal",
            missing,
        )
    finally:
        f.doCleanups()


for base in ("submod", "android"):
    for lang in ("pt-BR", "en", "es"):
        run(base, lang)
