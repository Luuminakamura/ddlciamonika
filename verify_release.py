"""Run against trusted locally built candidates ONLY. This executes their Python."""

import hashlib
import io
import json
import marshal
from pathlib import Path
import re
import struct
import sys
import tempfile
import textwrap
import types
import unittest
import zipfile
import zlib
from http.client import HTTPConnection
from build_release import PREFIX, COMMON, source


def check_client(z, lang):
    rpy = z.read(PREFIX + "conversa_livre.rpy").decode()
    assert 'version="0.3.3"' in rpy and 'DEFAULT_LANG = "' + lang + '"' in rpy
    assert "ddlcia_interrupt" in rpy and "K_F8" in rpy
    catalog = json.loads(z.read(PREFIX + "texts.json"))
    for key in re.findall(r"ddlcia\.txt_(\w+)", rpy):
        assert set(catalog[key]) == {"pt-BR", "en", "es"}, key
    assert z.testzip() is None
    if sys.version_info[:2] == (3, 11):
        from typed_ast import ast27

        for section in re.split(r"^init .*python(?: in ddlcia)?:\n", rpy, flags=re.M)[
            1:
        ]:
            ast27.parse(textwrap.dedent(re.split(r"^\S", section, 1, flags=re.M)[0]))
        for expr in re.findall(r"^\s*\$ (.+)$", rpy, re.M):
            if not expr.endswith((",", "(", "\\")):
                ast27.parse(expr)


def client(port, pin=None):
    def call(payload, expected=200, paired=True):
        headers = {"Content-Type": "application/json"}
        if pin and paired:
            headers["X-CL-Code"] = pin
        conn = HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            conn.request("POST", "/chat", json.dumps(payload), headers)
            response = conn.getresponse()
            assert response.status == expected, (payload["acao"], response.status)
            return json.loads(response.read())
        finally:
            conn.close()

    if pin:
        call(dict(acao="config"), 404, False)
    assert call(dict(acao="config"))["version"] == "0.3.3"
    for language in ["pt-BR", "en", "es"]:
        for op in [
            "diag",
            "save",
            "mem",
            "letters",
            "diary",
            "notes",
            "immersion",
            "dates",
            "help",
        ]:
            page = call(
                dict(
                    acao="club",
                    idioma=language,
                    values=dict(
                        op=op, version="0.3.3", assets=True, affection="NORMAL"
                    ),
                )
            )
            assert page["body"], op
    call(dict(acao="club", values=dict(op="toggle:journalOn")))
    result = call(dict(acao="chat", mensagem="Olá", idioma="pt-BR"))
    assert len(result["expressoes"]) == 3, result
    assert call(dict(acao="history"))["entry"]["answer"] == result["texto"]
    assert call(dict(acao="club", values=dict(op="diary")))["buttons"][1]
    print("HTTP OK", flush=True)


def desktop(z, folder, lang):
    assert sys.version_info[:2] == (3, 14)
    binary = z.read(PREFIX + "bridge/ConversaLivre.exe")
    assert binary[:2] == b"MZ"
    size, index, length, v = struct.unpack_from("!4I", binary, len(binary) - 80)
    assert v == 314
    pos = len(binary) - size + index
    while pos < len(binary) - 88:
        step, start, total, _, _, kind = struct.unpack_from("!4IBc", binary, pos)
        if kind == b"z":
            pyz = binary[len(binary) - size + start :][:total]
            break
        pos += step
    modules = dict(marshal.loads(pyz[int.from_bytes(pyz[8:12], "big") :]))
    (folder / "texts.json").write_bytes(z.read(PREFIX + "texts.json"))
    import bridge

    for name in ["i18n", "relationship", "club", "server", "setup_api"]:
        _, start, length = modules[name]
        code = marshal.loads(zlib.decompress(pyz[start : start + length]))
        assert code == compile(source(name, lang), name + ".py", "exec")
        module = types.ModuleType("bridge." + name)
        module.__file__ = str(folder / (name + ".py"))
        module.__package__ = "bridge"
        sys.modules[module.__name__] = module
        setattr(bridge, name, module)
        exec(code, module.__dict__)
    assert bridge.i18n.PACKAGE == lang
    suite = unittest.defaultTestLoader.discover("tests")
    result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def android(z, folder):
    assert sys.version_info[:2] == (3, 11)
    assert z.testzip() is None
    dex = z.read("classes.dex")
    assert dex[12:32] == hashlib.sha1(dex[32:]).digest()
    assert int.from_bytes(dex[8:12], "little") == zlib.adler32(dex[12:])
    raw = z.read("assets/chaquopy/app.imy")
    assert (
        hashlib.sha1(raw).hexdigest()
        == json.loads(z.read("assets/chaquopy/build.json"))["assets"]["app.imy"]
    )
    with zipfile.ZipFile(io.BytesIO(z.read("assets/Submod.zip"))) as sub:
        check_client(sub, "pt-BR")
    with zipfile.ZipFile(io.BytesIO(raw)) as py:
        for name in COMMON:
            assert py.read(name + ".py") == source(name, "pt-BR")
        py.extractall(folder)
    sys.path.insert(0, str(folder))
    import session, server

    for i in range(2):
        pin = session.launch(str(folder), "demo", "", "")
        try:
            if not i:
                client(session.http.server_port, pin)
            else:
                assert server.load_records(session.http.memory)
        finally:
            session.stop()
    import bridge

    server.fetch = session.original
    for name in ["i18n", "relationship", "club", "server"]:
        module = sys.modules[name]
        sys.modules["bridge." + name] = module
        setattr(bridge, name, module)
    suite = unittest.TestSuite()
    for filename in (
        "test_dialogue.py",
        "test_flows.py",
        "test_round2.py",
        "test_club.py",
        "test_pages.py",
    ):
        suite.addTests(unittest.TestLoader().discover("tests", pattern=filename))
    result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    for pc in Path("dist").glob("*.zip"):
        with zipfile.ZipFile(pc) as archive:
            check_client(archive, language(pc))
    print("Pairing, restart, assets, Python 2 grammar OK")


def language(path):
    return "es" if "-ES-" in path.name else "pt-BR" if "-PT-BR-" in path.name else "en"


if __name__ == "__main__":
    if sys.argv[1] == "wine":
        client(8765)
    else:
        path = Path(sys.argv[1])
        with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as folder:
            if path.suffix == ".apk":
                android(z, Path(folder))
            else:
                check_client(z, language(path))
                desktop(z, Path(folder), language(path))
