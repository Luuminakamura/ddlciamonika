"""Assemble the 0.3.3 candidates using authenticated 0.2.11 input hashes."""

import hashlib
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "submod/ConversaLivre"
DIST = ROOT / "dist"
SECRET = re.compile(
    rb"xai-[\w-]{16,}|AIza[\w-]{16,}|(?<![A-Za-z])sk-[a-zA-Z0-9_-]{16,}|(?i:\bBearer[ \t]+[a-zA-Z0-9_./+-]{10,})"
)


def check(name, data):
    if any(SECRET.search(b) for b in (data, data.replace(b"\x00", b""))):
        raise ValueError("Possible secret in " + name)
    if re.search(
        r"(?i)(^|/)(tests?|__pycache__|config\.json|memory[^/]*\.json|[^/]*\.log|[^/]*\.rpyc|ddlc\.exe|renpy)(/|$)",
        name,
    ):
        raise ValueError("Forbidden file " + name)


import io
import json
import marshal
import struct
import zlib

BASE = (
    Path(sys.argv[1])
    if __name__ == "__main__" and len(sys.argv) > 1
    else ROOT.parent / "bases"
)
PREFIX = "game/Submods/ConversaLivre/"
COMMON = ("server", "relationship", "i18n", "demo", "club")


def verified(name, digest):
    data = (BASE / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return zipfile.ZipFile(io.BytesIO(data))


def source(module, language):
    code = (ROOT / "bridge" / (module + ".py")).read_text("utf8")
    if module == "i18n":
        code = code.replace('PACKAGE = "en"', 'PACKAGE = "' + language + '"')
    check(module + ".py", code.encode())
    return code.encode()


def windows_exe(binary, lang):
    """Keep the trusted bootloader, runtime hooks and library modules."""
    if sys.version_info[:2] != (3, 14):
        raise RuntimeError("CPython 3.14 required")
    cookie = len(binary) - 88
    size, toc, length, ver = struct.unpack_from("!4I", binary, cookie + 8)
    if ver != 314 or binary[cookie : cookie + 8] != b"MEI\014\013\012\013\016":
        raise ValueError("Unexpected PyInstaller format")
    start = len(binary) - size
    table = bytearray(binary[start + toc : cookie])
    pos = 0
    while pos < length:
        step, offset, count, _, _, kind = struct.unpack_from("!4IBc", table, pos)
        if kind == b"z":
            break
        pos += step
    if pos + step != length or offset + count != toc:
        raise ValueError("Expected final PYZ")
    pyz = binary[start + offset : start + toc]
    index = int.from_bytes(pyz[8:12], "big")
    modules = dict(marshal.loads(pyz[index:]))
    out = bytearray(pyz[:index])
    for name in COMMON + ("setup_api",):
        code = compile(source(name, lang), name + ".py", "exec", dont_inherit=True)
        blob = zlib.compress(marshal.dumps(code), 9)
        modules[name] = (0, len(out), len(blob))
        out.extend(blob)
    struct.pack_into("!I", out, 8, len(out))
    out.extend(marshal.dumps(list(modules.items())))
    struct.pack_into("!II", table, pos + 8, len(out), len(out))
    end = bytearray(binary[cookie:])
    struct.pack_into("!II", end, 8, offset + len(out) + length + 88, offset + len(out))
    return binary[: start + offset] + out + table + end


def pc():
    with verified(
        "ConversaLivre-v0.2.11.zip",
        "38df9a97b7a531c9e781fafdd325c90a499a2b3d01340894ba9709883558ff21",
    ) as old:
        for lang, prefix in [("en", ""), ("pt-BR", "PT-BR-"), ("es", "ES-")]:
            dest = DIST / ("ConversaLivre-" + prefix + "v0.3.3.zip")
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as output:
                for path in old.namelist():
                    key = path.removeprefix(PREFIX)
                    data = old.read(path)
                    if key == "bridge/ConversaLivre.exe":
                        data = windows_exe(data, lang)
                    elif key in ("texts.json", "conversa_livre.rpy"):
                        data = (SOURCE / key).read_bytes()
                        if key.endswith(".rpy"):
                            for field in (
                                "DEFAULT_LANG",
                                "default persistent._ddlcia_language",
                            ):
                                data = data.replace(
                                    (field + ' = "en"').encode(),
                                    (field + ' = "' + lang + '"').encode(),
                                )
                    elif key.endswith(".md"):
                        data = (ROOT / key).read_bytes()
                    output.writestr(path, data)
                output.write(ROOT / "CHANGELOG.es.md", PREFIX + "CHANGELOG.es.md")
            print(dest)


def nested(data, updates):
    result = io.BytesIO()
    with (
        zipfile.ZipFile(io.BytesIO(data)) as old,
        zipfile.ZipFile(result, "w", zipfile.ZIP_DEFLATED) as new,
    ):
        for name in old.namelist():
            if name not in updates:
                new.writestr(name, old.read(name))
        for name, blob in updates.items():
            new.writestr(name, blob)
    return result.getvalue()


def once(data, old, new):
    if len(old) != len(new) or data.count(old) != 1:
        raise ValueError("Unexpected base version")
    return data.replace(old, new)


def mobile():
    android = ROOT / "android"
    folder = android / "ConversaLivre"
    old = verified(
        "ConversaLivre-Android-v0.2.11-release.apk",
        "bb027c30545b00f19e037206fd1ea2c0290320110393c0c759ee71c00513c093",
    )
    updates = {m + ".py": source(m, "pt-BR") for m in COMMON}
    updates.update(
        {
            "mobile.py": (android / "mobile.py").read_bytes(),
            "session.py": (android / "apk/session.py").read_bytes(),
            "texts.json": (folder / "texts.json").read_bytes(),
        }
    )
    app = "assets/chaquopy/app.imy"
    meta = "assets/chaquopy/build.json"
    client = "assets/Submod.zip"
    changes = {
        app: nested(old.read(app), updates),
        client: nested(
            old.read(client),
            {
                PREFIX + n: (folder / n).read_bytes()
                for n in ("conversa_livre.rpy", "texts.json")
            },
        ),
    }
    build = json.loads(old.read(meta))
    build["assets"]["app.imy"] = hashlib.sha1(changes[app]).hexdigest()
    changes[meta] = json.dumps(build).encode()
    # Fixed-size fields keep all offsets into the binary string pools stable.
    manifest = once(
        old.read("AndroidManifest.xml"),
        struct.pack("<I", 21100),
        struct.pack("<I", 30300),
    )
    changes["AndroidManifest.xml"] = once(
        manifest, "\x060.2.11\0".encode("utf-16le"), "\x050.3.3\0\0".encode("utf-16le")
    )
    dex = once(
        old.read("classes.dex"), b"ANDROID   /   0.2.11", b"ANDROID   /    0.3.3"
    )
    dex = dex[:12] + hashlib.sha1(dex[32:]).digest() + dex[32:]
    changes["classes.dex"] = (
        dex[:8] + struct.pack("<I", zlib.adler32(dex[12:])) + dex[12:]
    )
    if "--rebuild-dex" in sys.argv:
        from android.rebuild_dex import assemble
        changes.update(assemble(old))
    dest = DIST / "ConversaLivre-Android-v0.3.3-release.apk"
    with old, zipfile.ZipFile(dest, "w") as new:
        for item in old.infolist():
            name = item.filename
            if re.match(r"META-INF/[^/]+\.(RSA|DSA|EC|SF|MF)$", name, re.I):
                continue
            data = changes[name] if name in changes else old.read(item)
            info = zipfile.ZipInfo(name, item.date_time)
            info.compress_type = item.compress_type
            if not info.compress_type:
                alignment = 16384 if name.endswith(".so") else 4
                offset = new.fp.tell() + 30 + len(name.encode())
                padding = (-(offset + 6)) % alignment
                info.extra = struct.pack(
                    "<HHH", 0xD935, padding + 2, alignment
                ) + bytes(padding)
            new.writestr(info, data)
    print(dest, "UNSIGNED")


if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    pc()
    mobile()
