"""Build only named sources and fresh PyInstaller output."""
import hashlib
from pathlib import Path
import re
import sys
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "submod/ConversaLivre"
DIST = ROOT / "dist"
DEST = DIST / "ConversaLivre-v0.2.6.zip"
SECRET = re.compile(rb"xai-[\w-]{16,}|AIza[\w-]{16,}|(?<![A-Za-z])sk-[a-zA-Z0-9_-]{16,}|(?i:\bBearer[ \t]+[a-zA-Z0-9_./+-]{10,})")


def check(name, data):
    if any(SECRET.search(b) for b in (data, data.replace(b"\x00", b""))):
        raise ValueError("Possible secret in " + name)
    if re.search(r"(?i)(^|/)(tests?|__pycache__|config\.json|memory[^/]*\.json|[^/]*\.log|[^/]*\.rpyc|ddlc\.exe|renpy)(/|$)", name):
        raise ValueError("Forbidden file " + name)


def build():
    DIST.mkdir(exist_ok=True)
    for src in ("launcher","demo","i18n","server","setup_api","relationship"):
        check(src,(ROOT/"bridge"/(src+".py")).read_bytes())
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        work = Path(tmp)
        out = work / "out"
        subprocess.run([sys.executable,"-m","PyInstaller","--noconfirm","--clean","--noupx",
                        "--log-level","WARN","--name","ConversaLivre","--onedir",
                        "--workpath",str(work/"build"),"--distpath",str(out),
                        "--specpath",str(work),str(ROOT/"bridge/launcher.py")],check=True,cwd=work)
        base = "game/Submods/ConversaLivre/"
        files = {name:SOURCE/name for name in ("conversa_livre.rpy","texts.json")}
        for name in ("LICENSE","README.md","README.pt-BR.md","README.es.md","CHANGELOG.md","CHANGELOG.pt-BR.md"):
            files[name] = ROOT/name
        for f in sorted((SOURCE/"ui").glob("*.png")):
            files["ui/"+f.name] = f
        files["bridge/PYTHON-LICENSE.txt"] = Path(sys.base_prefix)/"LICENSE.txt"
        files["Testar-Conversa.bat"] = SOURCE/"Testar-Conversa.bat"
        files["bridge/config.example.json"] = ROOT/"bridge/config.example.json"
        for f in (out/"ConversaLivre").rglob("*"):
            if f.is_file():
                files["bridge/"+f.relative_to(out/"ConversaLivre").as_posix()] = f
        for lang in ("en", "pt-BR", "es"):
            dest = DEST if lang == "en" else DIST / DEST.name.replace("Livre-v", "Livre-" + lang.upper() + "-v")
            package(work, base, files, lang, dest)


def package(work, base, files, lang, dest):
    temp = work/"release.zip"
    with zipfile.ZipFile(temp,"w",zipfile.ZIP_DEFLATED) as z:
        for name,f in files.items():
            data = f.read_bytes()
            if lang != "en" and name == "conversa_livre.rpy":
                for key in (b'DEFAULT_LANG', b'default persistent._ddlcia_language'):
                    data = data.replace(key + b' = "en"', key + b' = "' + lang.encode() + b'"')
            check(name,data)
            z.writestr(base+name,data)
    with zipfile.ZipFile(temp) as z:
        assert not z.testzip()
        assert set(z.namelist()) == {base+n for n in files}
    temp.replace(dest)
    print(dest, len(files), hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    build()
