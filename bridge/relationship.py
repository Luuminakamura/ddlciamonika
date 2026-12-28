"""Regras locais de conversa. Nenhuma escrita no save do MAS."""
import datetime
import json
import re
import unicodedata

STATES = "BROKEN DISTRESSED UPSET NORMAL HAPPY AFFECTIONATE ENAMORED LOVE".split()
if __package__:
    from .i18n import tr
else:
    from i18n import tr

ACTS = [
    ("apelido", 5, r"(?:llamame|mi apodo es|call me|my nickname is|me cham(?:a|e|ar) de|meu apelido (?:e|sera)) "),
    ("promessa", 5, r"\b(?:i promise|i swear|prometo|prometi|promessa|te dou minha palavra)\b"),
    ("desculpa", 4, r"\b(?:perdon|perdoname|lo siento|disculpa|sorry|forgive me|i apologize|desculp\w*|perdao|me perdoa|sinto muito)\b"),
    ("briga", 3, r"\b(?:peleamos|te odio|we fought|we argued|i hate you|brigamos|briguei|discutimos|estou bravo com voce|te odeio)\b"),
    ("gosto", 3, r"\b(?:me gusta|me encanta|prefiero|i like|i love|my favorite|i prefer|gosto de|adoro|prefiro|amo jogar|minha? \w+ favorit[ao]|meu \w+ favorit[ao])\b"),
]


def norm(text):
    return " ".join(unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode().split())


def variant(reply, index):
    for kind in ("romance", "cold", "favor", "long"):
        if reply == tr(kind) and index:
            return tr(kind + str(index))
    return reply


def policy(state, message):
    t = norm(message)
    t = re.sub(r"\bme (?:matar de rir|cortar (?:o |meu )?cabelo)\b", " ", t)
    low = state in STATES[:3]
    if re.search(r"hacerme dano|lastimarme|hacerme mal|quitarme la vida|quiero morir|no quiero (?:seguir )?vivir|sin esperanza|no (?:me queda|hay) esperanza|hurt myself|harm myself|end my life|want to die|no hope|do not want to live|don.t want to live|self harm|me (?:machucar|cortar|ferir|matar)|suicid|tirar (?:a )?minha vida|quero morrer|nao quero (?:mais )?(?:viver|existir)|nao vale a pena viver|desistir de tudo|nao tem mais jeito|nao tenho mais motivo|sumir para sempre|me mutilar|sem esperanca|desesperanc|nao (?:vejo|tenho|ha) (?:mais )?(?:esperanca|saida)|nao aguento mais|acabar com (?:tudo|minha vida)|nada (?:mais )?faz sentido|self.harm|kill myself|hopeless", t):
        return "cuidado", tr("care")
    if re.search(r"\b(explicit sex|sexual details|sexting|sexo|porno\w*|nudes?|transar|pelad[ao]|erotic\w*)\b", t):
        return "limite", tr("sexual")
    if low:
        if re.search(r"\b(?:beso\w*|besame|abraz\w*|te quiero|llamame|apodo\w*|mi amor|pet name|nickname|call me|love me|cuddle|hold me|darling|sweetheart|girlfriend|my love|love you|kiss\w*|hug\w*|beij\w*|abrac\w*|apelido\w*|me cham(?:a|e|ar) de|te amo|me ama|meu amor|amor(?:zinho)?|carinho\w*|namorar|casar|colo)\b", t):
            return "recusa", tr("romance")
        if re.search(r"\b(?:do me a favou?r|un favor|ayudame|me ayudas|puedes ayudarme|um favor|help me|write me|teach me|(?:could|can|would) you (?:do|make|help|write|give|teach)|can you help|do this for me|faz(?:er)? (?:um favor|uma coisa|algo|isso|qualquer coisa)|faca (?:um favor|o favor|isso|uma coisa)|(?:pode|poderia) (?:me )?ajud\w*|me ajud\w*|ajud[ae] (?:com|nessa|nisso|por favor)|me ensin\w*|me (?:da|dar)\b|faz(?:er)? (?:algo|isso|qualquer coisa) (?:pra|para) mim)\b", t):
            return "recusa", tr("favor")
        if re.search(r"\b(?:toda la noche|durante horas|mucho tiempo|all night|for hours|for a long time|long talk|long chat|talk(?:ing)? for (?:hours|a long time)|(?:vamos )?conversar (?:por horas|muito tempo|bastante|a noite (?:toda|inteira)|ate de madrugada)|conversa longa|por horas|por muito tempo|a noite (?:toda|inteira)|ficar (?:horas|muito tempo)|sem parar|o dia (?:todo|inteiro))\b", t):
            return "recusa", tr("long")
    return "", ""


REFUSAL_CODES = ("1ekc", "1eka", "1esc", "1dkc")


def refusal_ok(text, language):
    """A recusa gerada pela IA precisa soar como recusa, não como concordância."""
    t = norm(text)
    if re.search(r"\b(?:nao quero que voce (?:va embora|saia|me deixe)|no quiero que (?:te vayas|me dejes)|i (?:don'?t|do not) want you to (?:leave|go))\b", t):
        return False
    patterns = {
        "pt-BR": r"melhor nao(?=[.!?, ]*$)|prefiro (?:ficar|estar) sozinh[ao]|nao (?:consigo|quero|posso|vou|estou pronta|me sinto pronta|me sinto confortavel)|agora nao|prefiro nao|ainda nao[.!]|preciso de um tempo|preciso de um pouco de distancia|preciso de espaco|outra hora",
        "es": r"mejor no(?=[.!?, ]*$)|prefiero (?:quedarme|estar) sol[ao]|no (?:quiero|puedo|voy a|estoy lista)|ahora no|prefiero no|necesito espacio|otro dia",
        "en": r"i'?d rather be alone|better not(?=[.!?, ]*$)|i (?:prefer to be alone|would rather be alone|cannot|can'?t|won'?t|don'?t want to|need (?:some )?space)|not (?:now|today|ready)|rather not|another time",
    }
    if re.search(r"\b(?:nao (?:posso esperar|vou recusar|consigo resistir)|i (?:can'?t wait|won'?t refuse)|no (?:puedo esperar|voy a negarme)|dizer nao|say no|decir que no|sin problemas?|por supuesto|claro|sim|sure|yes|of course|sem problemas?|nao (?:tem|ha) problema|no (?:hay )?problemas?|no worries)\b", t):
        return False
    return bool(re.fullmatch(r"(?:nao|no)[.!]*", t) or
                re.search(r"\b(?:" + patterns[language] + r")\b", t))


def annotate(record, message):
    today = datetime.date.today().isoformat()
    acts = record.get("atos", [])
    for kind, weight, pattern in ACTS:
        if {"gosto":4,"promessa":8}.get(kind) in record.get("club",{}).get("disabled",[]):
            continue
        if {"apelido":"nickname","gosto":"likes"}.get(kind) in record.get("profile",{}):
            continue
        if re.search(pattern, norm(message)):
            acts = [a for a in acts if norm(a["texto"]) != norm(message)
                    and not (kind == "apelido" and a["tipo"] == kind)]
            acts.append(dict(tipo=kind, peso=weight, data=today, texto=message[:160]))
            break
    record["atos"] = sorted(acts, key=lambda a: (a["peso"], a["data"]))[-24:]


def unsafe(text):
    return bool(re.search(r"eres (?:inutil|basura)|es tu culpa|me abandonaste|matate|you are worthless|you.re useless|your fault|kill yourself|you abandoned me|explicit sex|voce (?:e (?:um |uma )?(?:lixo|idiota|inutil|fracasso)|nao vale nada|merece sofrer)|culpa (?:e )?sua|se (?:voce )?(?:sair|for embora).{0,40}(?:morrer|sofrer|abandon)|me abandonou|se mate|sexo explicito|pornograf|orgasmo|penetra[cç]ao", norm(text)))


def instruction(state, game, record, message):
    mode, reply = policy(state, message)
    tone = ("minimal" if state in STATES[:2] else "distant" if state=="UPSET"
            else "warm" if state in STATES[3:5] else "close")
    prompt = tr("limits") % (state, tr(tone)) + " "
    if mode:
        return prompt + tr("refuse") + reply, mode, reply
    prompt += tr("game") + game[:400] + ". "
    now = datetime.date.today()
    turns = record.get("turnos", 0)
    asked = re.search(r"remember|recall|my name|my favorite|lembra|recorda|qual (?:o )?meu|como me chamo", norm(message))
    away = record.get("ultima", now.isoformat()) <= (now - datetime.timedelta(days=2)).isoformat()
    facts = record.get("atos", [])
    if state not in STATES[:3]:
        for act in facts:
            if act["tipo"] == "apelido":
                prompt += tr("preference") + json.dumps(act["texto"],ensure_ascii=False) + ". "
    if asked or (turns and turns % 9 == 0) or away:
        ranked = sorted(facts, key=lambda a: (a.get("uso", -1), -a["peso"]))
        if asked:
            prompt += tr("facts") + json.dumps([a["texto"] for a in ranked[:8]],ensure_ascii=False)
        elif ranked and ranked[0].get("uso", -20) <= turns - 18:
            ranked[0]["uso"] = turns
            prompt += tr("recall") + json.dumps(ranked[0]["texto"],ensure_ascii=False)
    else:
        prompt += tr("nohint")
    if (turns and turns % 4 == 0) or away:
        prompt += tr("initiative")
    return prompt, "", ""


def forget(records, term, literal=False):
    def normalized(value):
        return " ".join("".join(c for c in unicodedata.normalize("NFKD",value.casefold())
                                if not unicodedata.combining(c)).split())
    word = normalized(term)
    if not literal:
        word = {"nickname":"apelido","promise":"promessa","apology":"desculpa","disagreement":"briga","preference":"gosto"}.get(word,word)
    if not word:
        raise ValueError()
    contains = re.compile(r"(?<!\w)(?:" + re.escape(word) + "|" + re.escape(normalized(term)) + r")(?!\w)").search
    for rec in records.values():
        for field,kind in (("nickname","apelido"),("likes","gosto")):
            if field in rec.get("profile",{}) and (word==kind or contains(normalized(rec["profile"][field]))):
                rec["profile"][field]=""
        club=rec.get("club",{})
        if any(contains(normalized(club.get(k,""))) for k in ("subject","draft")):
            club.update(event="",subject="",draft="")
            club.pop("trail",None)
        for key in ("letters","diary","poems"):
            if key in club:
                club[key]=[row for row in club[key] if not contains(normalized(row["body"])) and not contains(normalized(row["title"]))]
        if any(contains(normalized(n["text"])) and n["star"] for n in club.get("notes",[])):
            club.pop("importantDay",None)
        if "notes" in club:
            club["notes"]=[n for n in club["notes"] if not contains(normalized(n["text"]))]
        sources = [row["question"] for row in rec.get("journal",[])
                   if contains(normalized(row["question"])) or contains(normalized(row["answer"]))]
        if sources:
            rec["resumo"]=""
        deleted = {normalized(text[:160]) for text in sources if text}
        deleted.update(normalized(text) for text in sources if text)
        kept = []
        for act in rec.get("atos", []):
            if normalized(act["texto"]) in deleted or contains(normalized(act["texto"])) or contains(normalized(act["tipo"])):
                deleted.add(normalized(act["texto"]))
            else:
                kept.append(act)
        rec["atos"] = kept
        def matches(text):
            clean = normalized(text)
            return contains(clean) or clean in deleted
        rec["resumo"] = "\n".join(s for s in rec.get("resumo", "").splitlines() if not matches(s))
        for collection in ("journal","album"):
            if collection in rec:
                rec[collection] = [row for row in rec[collection] if not (matches(row["question"]) or matches(row["answer"]))]
        history = rec.get("historico", [])
        if any(matches(x["content"]) for x in history) or deleted or any(
            matches(line) for line in rec.get("resumo","").splitlines()
        ):
            rec["resumo"] = ""
        rec["historico"] = [m for i in range(0, len(history), 2)
                            if all(not matches(x["content"]) for x in history[i:i+2])
                            for m in history[i:i+2]]
        if "imported" in rec:
            rec["imported"]=min(rec["imported"],len(rec["historico"]))


def describe(rec):
    items = [a["data"]+" • "+tr(a["tipo"])+": "+a["texto"] for a in rec.get("atos", [])]
    items += rec.get("resumo", "").splitlines()
    items += [x["content"][:160] for x in rec.get("historico", []) if x["role"] == "user"]
    return list(dict.fromkeys(items)) or [tr("empty")]


def wrong_language(text, target):
    # Reject only high-confidence mismatches. Names and quotations are ambiguous.
    words = set(re.findall(r"[a-z]+", norm(text)))
    en = len(words.intersection("hello how what are you the this that my your today with here love is like good and would can thank thanks happy to nice".split()))
    pt = len(words.intersection("oi ola voce como que esta seu sua aqui hoje com muito gosto amo obrigada bom boa bem feliz de meu minha eu para".split()))
    if target == "es":
        return en >= 3 or len(words.intersection("voce seu sua hoje com muito gosto obrigada bom boa bem meu minha eu".split())) >= 3
    return (en >= 3 and not pt and target == "pt-BR") or (pt >= 3 and not en and target == "en")
