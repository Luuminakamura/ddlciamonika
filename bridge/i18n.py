"""Shared UTF-8 catalog. Language is scoped to each request."""
import json
import re
import sys
from contextvars import ContextVar
from pathlib import Path

ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
CATALOG = (ROOT.parent if getattr(sys, "frozen", False) else ROOT) / "texts.json"
if not CATALOG.exists(): CATALOG = ROOT.parent / "submod/ConversaLivre/texts.json"
TEXTS = json.loads(CATALOG.read_text(encoding="utf8"))
PACKAGE = "en"
LANG = ContextVar("language", default="en")


def detect(message):
    words = re.findall(r"[^\W\d_]+", message.casefold())
    pt = "ajude ajudar aprender estudar explica ensina ensine conta chama chame ajudar oi ola olá bom dia boa noite como está voce você meu minha eu me um uma não nao quero estou triste sem esperança me dá beijo abraço por favor obrigado obrigada te amo lembra gosto de machucar morrer vida desculpa pode ajuda que qual tudo bem saudade sou para sim muito horas vamos conversar sobre apelido amor".split()
    en = "hi hello good how are you my i me give hug kiss please can could feel hopeless myself want love like what name do for hours talk help remember call sorry am is the we to".split()
    es = set("hola cómo estas estás buenos buenas días noches gracias quiero quieres hablar puedes podrías beso abrazo besame bésame abrazame abrázame llámame llamame soy estoy hoy gusta mucho también muy bien qué cuál quién dónde cuéntame tengo perdón perdóname daño lastimarme morir vivir ayuda ayúdame leer archivo adiós español charla hablemos apodo perdona prefiero quisiera dame dime cuentame perdon explicame explícame tienes hacer gustaría gustaria necesito siento puedes".split())
    if re.search('[¿¡ñ]', message.lower()) or (set(words) & es - set(pt) - set(en) - {"estas", "días", "prefiero"}) or re.search(r"\b(?:un favor|mi nombre|me siento|sin esperanza|te quiero|me puedes|me ayudas|me llamo|un abrazo)\b",message.casefold()):
        return "es"
    score = sum((w in pt) - (w in en) for w in words)
    return "pt-BR" if score > 0 else "en" if score < 0 else PACKAGE


def select(language, message=""):
    lang = detect(message) if language == "auto" else language
    LANG.set(lang if lang in ("pt-BR", "es") else "en")
    return LANG.get()


def tr(key):
    return TEXTS[key][LANG.get()]
