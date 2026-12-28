"""Check usage against a local MAS v0.12.20 game source directory."""

from pathlib import Path
import re, sys
from bridge.server import EXPRESSIONS

root = Path(sys.argv[1])
hits = {}
for path in sorted(root.glob("*.rpy")):
    for index, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        match = re.match(r"\s*m (\w+) ", line)
        if match:
            hits.setdefault(match[1], (path.name, index))
for code in EXPRESSIONS:
    print(code, *hits[code])
    for client in ("android", "submod"):
        assert (
            "m " + code + ' "[ddlcia_line]"'
            in (Path(client) / "ConversaLivre/conversa_livre.rpy").read_text()
        )
