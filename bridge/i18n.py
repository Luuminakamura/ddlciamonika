"""Shared UTF-8 catalog. Language is scoped to each request."""
import json
import re
import sys
from contextvars import ContextVar
from pathlib import Path

ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
CATALOG = ROOT.parent / "texts.json" if getattr(sys, "frozen", False) else ROOT.parent / "submod/ConversaLivre/texts.json"
TEXTS = json.loads(CATALOG.read_text(encoding="utf8"))
LANG = ContextVar("language", default="en")


def detect(message):
    words = re.findall(r"[^\W\d_]+", message.casefold())
    pt = "oi ola olá bom dia boa noite como está voce você meu minha eu me um uma não nao quero estou triste sem esperança me dá beijo abraço por favor obrigado obrigada te amo lembra gosto de machucar morrer vida desculpa pode ajuda que qual tudo bem saudade sou para sim muito horas vamos conversar sobre apelido amor".split()
    en = "hi hello good how are you my i me give hug kiss please can could feel hopeless myself want love like what name do for hours talk help remember call sorry am is the a we to".split()
    score = sum((w in pt) - (w in en) for w in words)
    return "pt-BR" if score > 0 or (score == 0 and re.search("[áãâéêíóõôúç]", message.lower())) else "en"


def select(language, message=""):
    lang = detect(message) if language == "auto" else language
    LANG.set("pt-BR" if lang == "pt-BR" else "en")
    return LANG.get()


def tr(key):
    return TEXTS[key][LANG.get()]
