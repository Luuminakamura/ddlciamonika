"""Local tools and explicitly authorized writing."""

import datetime as dt
import json
import os
import re
import sys

if __package__:
    from .i18n import LANG, CATALOG
else:
    from i18n import LANG, CATALOG


def t(options):
    return options.split("|")[{"pt-BR": 0, "en": 1, "es": 2}[LANG.get()]]


HOME = "Conversa Livre"
DIAG = "Diagnóstico|Diagnostics|Diagnóstico"
SAVE = "Economia|API savings|Ahorro"
LIMIT = "Limite diário atingido. Ajuste em /economia.|Daily limit reached. Change it in /economy.|Límite diario alcanzado. Ajusta en /ahorro."
YES = "Sim|Yes|Sí"
NO = "Não|No|No"
BACK = "Voltar|Back|Volver"
DELETE = "Excluir|Delete|Eliminar"
OPTIONS = {"economy": False, "limit": 0, "context": 6}


def validate(state):
    if not isinstance(state, dict):
        raise ValueError()
    for k, v in state.items():
        if k not in OPTIONS or type(v) != type(OPTIONS[k]):
            raise ValueError()
        if type(v) == int and not 0 <= v <= 1000000:
            raise ValueError()
    if not re.fullmatch("[01]{0,3}", state.get("trail", "")):
        raise ValueError()
    if state.get("event") and state["event"] not in ACTIVITIES:
        raise ValueError()
    if len(state.get("draft", "")) > 10000 or len(state.get("subject", "")) > 500:
        raise ValueError()
    validate_notes(state)
    validate_books(state)
    if state.get("frequency", 1) not in (1, 3, 7):
        raise ValueError()
    if not 1 <= state.get("context", 6) <= 11:
        raise ValueError()


def menu(text):
    return {"body": text, "buttons": []}


def button(page, label, action, prompt=""):
    page["buttons"].append([label, action, prompt])


def toggle(page, state, key, title):
    button(
        page,
        t(title) + " · " + t(YES if state.get(key, OPTIONS[key]) else NO),
        "toggle:" + key,
    )


def diagnostic(s, http, cfg, values):
    health = {}
    health["bridge"] = s.VERSION
    health["client"] = values.get("version") == s.VERSION
    health["assets"] = values.get("assets") is True and CATALOG.is_file()
    health["loopback"] = True
    health["provider"] = cfg["provider"] if cfg["provider"] in s.DEFAULTS else "?"
    health["model"] = not bool(s.model_error(cfg))
    health["configured"] = http.demo or not s.missing_key(cfg)
    health["mobile"] = hasattr(http, "pin")
    health["paired"] = bool(getattr(http, "pin", None)) if health["mobile"] else "-"
    health["python"] = sys.version.split()[0]
    health["images"] = not s.text_only(cfg)
    try:
        import pypdf  # noqa: F401 - verify import including dependencies

        health["PDF"] = True
    except (ImportError, OSError):
        health["PDF"] = False
    try:
        s.validate_records(s.load_records(http.memory))
        health["memory"] = True
    except (ValueError, OSError, TypeError, KeyError, RecursionError):
        health["memory"] = False
    health["write"] = os.access(http.memory.parent, os.W_OK)
    if values.get("op") == "report":
        s.atomic_text(
            http.memory.with_name("ConversaLivre-diagnostic.json"), json.dumps(health)
        )
    labels = t(
        "Ponte,Versões compatíveis,Arquivos,Conexão local,Provedor,Modelo válido,Configuração,Android,Pareamento,Python,Imagens possíveis,PDF,Memória,Gravação|Bridge,Versions match,Files,Local connection,Provider,Valid model,Configuration,Android,Pairing,Python,Possible vision,PDF,Memory,Write access|Puente,Versiones compatibles,Archivos,Conexión local,Proveedor,Modelo válido,Configuración,Android,Vinculación,Python,Imágenes posibles,PDF,Memoria,Escritura"
    ).split(",")
    page = menu(
        "\n".join(
            k + ": " + (t(YES if v else NO) if type(v) == bool else str(v))
            for k, v in zip(labels, health.values())
        )
        + "\n"
        + cfg["model"]
    )
    button(
        page,
        t("Salvar relatório local|Save local report|Guardar informe local"),
        "report",
    )
    if values.get("op") == "report":
        page["body"] += "\nConversaLivre-diagnostic.json"
    return page


def panel(s, http, cfg, values):
    op = values.get("op", "home")
    offset = 0
    if op.startswith("page:"):
        _, index, op = op.split(":", 2)
        if op not in BOOKS and not re.fullmatch("cat:[0-9]+", op):
            raise ValueError()
        offset = max(0, int(index))
    if op in ("diag", "report"):
        return diagnostic(s, http, cfg, values)
    records = s.load_records(http.memory)
    rec = records.setdefault(s.identity(cfg), {})
    state = rec.setdefault("club", {})
    value = values.get("input", "")
    if not isinstance(value, str) or len(value) > 500 or "\0" in value:
        raise ValueError()
    value = value.strip()
    validate(state)
    before = json.dumps(state)
    if op.startswith("manual:"):
        import time

        proposal = getattr(http, "pending_correction", None)
        http.pending_correction = None
        if (
            not proposal
            or proposal[:3] != (op, s.identity(cfg), s.digest(state))
            or time.monotonic() > proposal[3]
        ):
            return menu(t("Confirme novamente.|Confirm again.|Confirma de nuevo."))
        op, value = proposal[4:]
    if op == "add:4":
        prior = correction(state.get("notes", []), (4, value))
        if prior and prior["text"].casefold() != value.casefold():
            import time

            action = "manual:" + os.urandom(16).hex()
            http.pending_correction = (
                action,
                s.identity(cfg),
                s.digest(state),
                time.monotonic() + 120,
                "edit:" + prior["id"],
                value,
            )
            page = menu(prior["text"] + " → " + value)
            button(
                page, t("Substituir registro|Replace entry|Sustituir registro"), action
            )
            button(page, t(BACK), "cat:4")
            return page
    if op.startswith("replace:"):
        result = suggestion(rec, state)
        prior = correction(state.get("notes", []), result)
        if not prior or s.digest([prior, result]) != op.split(":")[1]:
            raise ValueError()
        op, value = "edit:" + prior["id"], result[1]
    if op.startswith(("drop:", "edit:")):
        note = next(
            (n for n in state.get("notes", []) if n["id"] == op.partition(":")[2]), None
        )
        if not note:
            return menu(
                t("Registro indisponível.|Entry unavailable.|Registro no disponible.")
            )
        if op.startswith("edit:") and value and value != note["text"]:
            note["text"] = value
            if (
                sum(n["text"].casefold() == value.casefold() for n in state["notes"])
                > 1
            ):
                raise ValueError()
            old = next(n for n in json.loads(before)["notes"] if n["id"] == note["id"])
            state["notes"].remove(note)
            s.purge(http, records, old["text"], True)
            state["notes"].append(note)
        elif op.startswith("drop:"):
            s.purge(http, records, note["text"], True)
            op = "mem"
    if "notes" in state:
        state["notes"] = [
            n
            for n in state["notes"]
            if not n["until"] or n["until"] > dt.date.today().isoformat()
        ]
    if op.startswith("toggle:"):
        key = op.split(":")[1]
        if type(OPTIONS[key]) != bool:
            raise ValueError()
        state[key] = not state.get(key, OPTIONS[key])
        op = (
            "immersion"
            if key in ("faces", "pauses", "contextual")
            else {
                "journalOn": "diary",
                "surprise": "notes",
                "follow": "mem",
                "followAI": "mem",
                "share": "mem",
            }.get(key, "save")
        )
    if op in ("limit", "context"):
        state[op] = int(value)
        op = "save"
    if op.startswith("approve:"):
        result = suggestion(rec, state)
        if not result or s.digest(result) != op.partition(":")[2]:
            raise ValueError()
        op, value = "add:" + str(result[0]), result[1]
    if op.startswith(("preview:", "generate:", "accept:")):
        page = writing(s, http, cfg, rec, state, op, values.get("affection"))
    elif op == "help":
        page = help_page()
    elif op in ("dates", "keep", "finish", "discard") or op.startswith(
        ("begin:", "step:")
    ):
        page = dates(rec, state, op, value, values.get("affection"))
    elif op == "immersion" or op.split(":")[-1] in ("pauses", "faces", "contextual"):
        page = menu(t(IMMERSION))
        for key, label in [
            ("faces", "Expressões extras|Extra expressions|Expresiones adicionales"),
            ("pauses", "Pausas|Pauses|Pausas"),
            (
                "contextual",
                "Horários, datas, ausência e jogos recentes|Time, dates, absence and recent games|Hora, fechas, ausencia y juegos recientes",
            ),
        ]:
            toggle(page, state, key, label)
    elif op.split(":")[0] in BOOKS + (
        "compose",
        "fav",
        "read",
        "erase",
        "visit",
        "notes",
        "freq",
    ):
        page = reading(rec, state, op, value, values.get("affection"))
    elif op.split(":")[0] in (
        "mem",
        "cat",
        "block",
        "add",
        "note",
        "edit",
        "pin",
        "star",
        "temp",
        "drop",
    ):
        page = memories(state, op, value)
        if op == "mem":
            result = suggestion(rec, state)
            prior = correction(state["notes"], result)
            if prior:
                page["body"] += "\n" + prior["text"] + " → " + result[1]
                button(
                    page,
                    t("Confirmar correção|Confirm correction|Confirmar corrección"),
                    "replace:" + s.digest([prior, result]),
                )
            elif result:
                page["body"] += "\n" + t(CATEGORIES[result[0]]) + ": " + result[1]
                page["buttons"].insert(
                    0,
                    [
                        t(
                            "Autorizar e registrar sugestão|Approve and save suggestion|Autorizar y guardar sugerencia"
                        ),
                        "approve:" + s.digest(result),
                        "",
                    ],
                )
    elif op == "save":
        count = s.usage(http)["count"]
        limit = state.get("limit", 0)
        page = menu(
            t(
                "Pedidos locais hoje (não é saldo)|Local requests today (not credit)|Peticiones locales hoy (no es saldo)"
            )
            + ": %d / %s" % (count, limit or "∞")
        )
        if limit and count >= limit * 0.8:
            page["body"] += "\n" + t(
                LIMIT
                if count >= limit
                else "Perto do limite|Near limit|Cerca del límite"
            )
        toggle(page, state, "economy", SAVE)
        for key, label in [
            (
                "limit",
                "Limite diário (0 = ∞)|Daily limit (0 = ∞)|Límite diario (0 = ∞)",
            ),
            (
                "context",
                "Mensagens no contexto (1–11)|Context messages (1–11)|Mensajes de contexto (1–11)",
            ),
        ]:
            button(
                page,
                t(label) + " · " + str(state.get(key, OPTIONS[key])),
                key,
                t(label),
            )
        page["body"] += (
            "\n"
            + t(
                "Tokens estimados no último envio|Estimated tokens in last request|Tokens estimados del último envío"
            )
            + ": "
            + str(getattr(http, "estimate", "—"))
        )
    else:
        page = menu(HOME)
        button(page, t(HELP), "help")
        button(page, t(DATES), "dates")
        button(page, t(IMMERSION), "immersion")
        button(page, t(DIAG), "diag")
        button(page, t(SAVE), "save")
        button(page, t(MEM), "mem")
        for label, action in [(LETTERS, "letters"), (DIARY, "diary"), (NOTES, "notes")]:
            button(page, t(label), action)
    if op in BOOKS or op.startswith(("cat:", "add:", "block:", "compose:", "erase:")):
        dest = (
            "cat:" + op.split(":")[1]
            if op.startswith(("cat:", "add:", "block:"))
            else op.split(":")[1]
            if ":" in op
            else op
        )
        entries = [b for b in page["buttons"] if b[1].startswith(("note:", "read:"))]
        if len(entries) > 12:
            offset = min(offset, (len(entries) - 1) // 12)
            page["buttons"] = [
                b for b in page["buttons"] if not b[1].startswith(("note:", "read:"))
            ]
            page["buttons"].extend(entries[offset * 12 : offset * 12 + 12])
            page["body"] += " · %d/%d" % (offset + 1, (len(entries) + 11) // 12)
            for pos, label in ((offset - 1, "‹"), (offset + 1, "›")):
                if 0 <= pos * 12 < len(entries):
                    button(page, label + " " + str(pos + 1), "page:%d:%s" % (pos, dest))
    if before != json.dumps(state):
        s.save(http.memory, s.validate_records(records))
    return page


def local_reply(state, msg):
    if state.get("economy") and msg.strip(" !.").casefold() in {
        "oi",
        "olá",
        "hola",
        "hi",
        "hello",
    }:
        return t("Oi! Como vai?|Hi! How are you?|¡Hola! ¿Cómo estás?")


MEM = "Lembranças|Memories|Recuerdos"
CATEGORIES = (
    "Família|Family|Familia",
    "Amigos|Friends|Amigos",
    "Sonhos|Dreams|Sueños",
    "Objetivos|Goals|Objetivos",
    "Gostos|Likes|Gustos",
    "Interesses|Interests|Intereses",
    "Datas|Dates|Fechas",
    "Medos|Fears|Miedos",
    "Promessas|Promises|Promesas",
    "Momentos|Moments|Momentos",
    "Compromissos|Plans|Compromisos",
    "Pendências|Pending|Pendientes",
)
OPTIONS.update(
    notes=[],
    disabled=[],
    follow=False,
    asked="",
    importantDay="",
    share=False,
    followAI=False,
)
KEYS = {"id", "text", "cat", "pin", "star", "until", "due", "done"}


def date_ok(value):
    return isinstance(value, str) and (
        not value or dt.date.fromisoformat(value).isoformat() == value
    )


def deadline(text, today):
    exact = re.search(r"\b\d{4}-\d{2}-\d{2}\b", text)
    if exact:
        try:
            return dt.date.fromisoformat(exact.group()).isoformat()
        except ValueError:
            return ""
    relative = re.search(
        r"\b(?:em|en|in) (\d{1,3}) (?:dias?|días?|days?)\b", text, re.I
    )
    if relative:
        return (today + dt.timedelta(days=int(relative.group(1)))).isoformat()
    for n, pattern in [
        (2, "depois de amanhã|day after tomorrow|pasado mañana"),
        (1, "amanhã|tomorrow|mañana"),
        (7, "próxima semana|next week|semana que vem|semana próxima"),
    ]:
        if re.search(r"\b(?:" + pattern + r")\b", text, re.I):
            return (today + dt.timedelta(days=n)).isoformat()
    return ""


def validate_notes(state):
    if (
        not all(date_ok(state.get(k, "")) for k in ("skipDay", "importantDay"))
        or not date_ok(state.get("asked", ""))
        or any(type(i) != int or i not in range(12) for i in state.get("disabled", []))
    ):
        raise ValueError()
    seen = set()
    for note in state.get("notes", []):
        if not (
            isinstance(note, dict)
            and set(note) == KEYS
            and isinstance(note["text"], str)
            and 0 < len(note["text"]) <= 500
            and type(note["cat"]) == int
            and 0 <= note["cat"] < 12
            and isinstance(note["id"], str)
            and re.fullmatch("[0-9a-f]{16}", note["id"])
            and note["id"] not in seen
            and date_ok(note["until"])
            and date_ok(note["due"])
            and all(type(note[k]) == bool for k in ("pin", "star", "done"))
        ):
            raise ValueError()
        seen.add(note["id"])


def active(state, today):
    return [
        n
        for n in state.get("notes", [])
        if n["cat"] not in state.get("disabled", [])
        and (not n["until"] or n["until"] > today)
    ]


def sensitive(msg):
    return bool(
        re.search(
            r"\d{5}|@|https?:|senha|password|contraseña|medic|médic|doença|câncer|cancer|hospital|terapia|therapy|medo|fear|miedo|trauma|diagnos|diagnós|segredo|secret|suic|chave|token|api.key|endereço|address|dirección|depress|abus|banco|bank|saúde|health|salud|religio|sexual|dinheiro|money|dinero|luto|morte|death|muerte",
            msg,
            re.I,
        )
    )


def correction(notes, result):
    if not result or result[0] != 4:
        return

    def subject(msg):
        return re.sub(
            r"^(?:(?:eu )?(?:não )?gosto (?:mais )?de |i (?:no longer |don't )?like |(?:ya no |no )?me gusta )",
            "",
            msg.casefold(),
        ).strip(". !")

    for n in notes:
        if n["cat"] == 4 and subject(n["text"]) == subject(result[1]):
            return n


def followup(state, today):
    if not state.get("follow") or state.get("asked") == today:
        return
    options = {
        10: "Como foi aquele compromisso?|How did that plan go?|¿Cómo te fue con ese plan?",
        3: "Como anda seu projeto ou objetivo?|How is your goal coming along?|¿Cómo va tu objetivo?",
        5: "Ainda tem explorado esse interesse?|Still exploring this interest?|¿Sigues explorando ese interés?",
        9: "Quer me contar mais sobre esse momento?|Would you like to tell me more about this moment?|¿Quieres contarme más sobre ese momento?",
        11: "Conseguiu retomar este assunto?|Have you had time to revisit this?|¿Has podido retomarlo?",
    }
    for n in sorted(
        active(state, today), key=lambda n: (n["cat"] != 10, not n["star"], n["due"])
    ):
        if (
            n["cat"] in options
            and n["due"]
            and n["due"] <= today
            and not n["done"]
            and not sensitive(n["text"])
        ):
            n["done"] = True
            state["asked"] = today
            topic = re.sub(
                r"\b(?:depois de amanhã|day after tomorrow|pasado mañana|amanhã|tomorrow|mañana|next week|próxima semana|semana que vem)\b",
                "",
                n["text"],
                flags=re.I,
            ).strip(" .,")
            return t(options[n["cat"]]) + " — “" + topic + "”"


def schedule(cat, value, today):
    if cat in (3, 5, 9, 10, 11):
        return deadline(value, today) or (
            (today + dt.timedelta(days=2)).isoformat() if cat != 10 else ""
        )
    return ""


def memories(state, op, value):
    today = dt.date.today()
    notes = state.setdefault("notes", [])
    disabled = state.setdefault("disabled", [])
    action, _, ref = op.partition(":")
    if action in ("cat", "block", "add"):
        i = int(ref)
        if not 0 <= i < len(CATEGORIES):
            raise ValueError()
        if action == "block":
            disabled.remove(i) if i in disabled else disabled.append(i)
        if action == "add" and i not in disabled and value:
            existing = next(
                (n for n in notes if n["text"].casefold() == value.casefold()), None
            )
            if not existing:
                notes.append(
                    dict(
                        id=os.urandom(8).hex(),
                        text=value,
                        cat=i,
                        star=False,
                        pin=False,
                        until="",
                        due=schedule(i, value, today),
                        done=False,
                    )
                )
        page = menu(t(CATEGORIES[i]))
        if action == "add" and i not in disabled and value and existing:
            page["body"] += "\n" + t("Já existe.|Already saved.|Ya existe.")
        button(
            page,
            t(
                "Desativar|Disable|Desactivar"
                if i not in disabled
                else "Ativar|Enable|Activar"
            ),
            "block:" + ref,
        )
        if i not in disabled:
            button(
                page,
                t(
                    "Autorizar e guardar localmente|Allow and save locally|Autorizar y guardar localmente"
                ),
                "add:" + ref,
                t(CATEGORIES[i]),
            )
        for n in sorted(notes, key=lambda n: (n["pin"], n["star"]), reverse=True):
            if n["cat"] == i:
                button(
                    page,
                    ("★ " if n["star"] else "") + n["text"][:65],
                    "note:" + n["id"],
                )
        button(page, t(BACK), "mem")
        return page
    if action != "mem":
        n = next((n for n in notes if n["id"] == ref), None)
        if not n:
            raise ValueError()
        if action == "drop":
            notes.remove(n)
            return memories(state, "mem", "")
        if action == "edit" and value:
            if any(x != n and x["text"].casefold() == value.casefold() for x in notes):
                raise ValueError()
            n.update(
                text=value,
                due=schedule(n["cat"], value, today),
                done=False,
            )
        if action in ("pin", "star"):
            n[action] = not n[action]
            if action == "star":
                state["importantDay"] = (
                    today.isoformat() if n["star"] and not sensitive(n["text"]) else ""
                )
            if n["pin"]:
                n["until"] = ""
        if action == "temp":
            n.update(pin=False, until=(today + dt.timedelta(days=7)).isoformat())
        page = menu(n["text"] + "\n" + (n["until"] or n["due"]))
        for key, title in [
            ("pin", "Fixar|Pin|Fijar"),
            ("star", "Importante|Important|Importante"),
        ]:
            button(page, t(title) + " · " + t(YES if n[key] else NO), key + ":" + ref)
        button(
            page,
            t("Temporária (7 dias)|Temporary (7 days)|Temporal (7 días)"),
            "temp:" + ref,
        )
        button(page, t("Corrigir|Edit|Editar"), "edit:" + ref, t(MEM))
        button(page, t(DELETE), "drop:" + ref)
        button(page, t(BACK), "cat:" + str(n["cat"]))
        return page
    page = menu(
        t(MEM)
        + " · "
        + t(
            "Confirme sugestões para salvar. Evite dados sensíveis.|Approve suggestions to save. Avoid sensitive data.|Confirma sugerencias para guardar. Evita datos sensibles."
        )
    )
    toggle(
        page,
        state,
        "follow",
        "Retomar compromissos em convites|Follow up on plans in invitations|Retomar compromisos en invitaciones",
    )
    toggle(
        page,
        state,
        "share",
        "Enviar objetivos, gostos e interesses à IA|Send goals, likes and interests to AI|Enviar objetivos, gustos e intereses a la IA",
    )
    toggle(
        page,
        state,
        "followAI",
        "Autorizar IA nos convites (envia o assunto, pode consumir API)|Allow AI follow-ups (sends topic, may cost credit)|Permitir IA en invitaciones (envía tema, puede consumir API)",
    )
    for i, cat in enumerate(CATEGORIES):
        button(
            page,
            t(cat) + " · " + str(sum(n["cat"] == i for n in notes)),
            "cat:" + str(i),
        )
    return page


LETTERS = "Cartas|Letters|Cartas"
DIARY = "Diário|Diary|Diario"
NOTES = "Bilhetes|Notes|Notas"
OPTIONS.update(
    letters=[],
    diary=[],
    journalOn=False,
    surprise=False,
    frequency=1,
    lastNote="",
    lastLetter="",
    skipDay="",
)
BOOKS = ("letters", "diary")


def validate_books(state):
    if not date_ok(state.get("lastNote", "")) or not date_ok(
        state.get("lastLetter", "")
    ):
        raise ValueError()
    for key in BOOKS:
        for row in state.get(key, []):
            if not (
                isinstance(row, dict)
                and set(row) == {"title", "body", "date", "favorite"}
                and date_ok(row["date"])
                and type(row["favorite"]) == bool
                and all(
                    isinstance(row[k], str) and 0 < len(row[k]) <= 12000
                    for k in ("title", "body")
                )
            ):
                raise ValueError()


WRITING = {
    "letters": (
        LETTERS,
        "Escreva uma carta pessoal de agradecimento como Monika.|Write a personal thank-you letter as Monika.|Escribe una carta personal de agradecimiento como Monika.",
    ),
    "diary": (
        DIARY,
        "Reflita em primeira pessoa sobre a conversa de hoje.|Reflect in the first person on today's conversation.|Reflexiona en primera persona sobre la conversación de hoy.",
    ),
    "notes": (
        NOTES,
        "Escreva um bilhete de incentivo de duas frases.|Write a two-sentence encouraging note.|Escribe una nota de ánimo de dos frases.",
    ),
}
WARM = ("NORMAL", "HAPPY", "AFFECTIONATE", "ENAMORED", "LOVE")


def facts_for(rec, kind, day):
    state = rec.get("club", {})
    if kind == "diary":
        return [
            row["body"].split("\n✧\n")[0][:3500]
            for row in state.get("diary", [])
            if row["date"] == day
            and not sensitive(row["body"])
            and state.get("journalOn")
        ]
    if rec.get("imported"):
        return []
    facts = [
        n["text"]
        for n in sorted(active(state, day), key=lambda n: not n["star"])
        if n["cat"] in (2, 3, 4, 5, 9) and not sensitive(n["text"])
    ][:3]
    for row in reversed(rec.get("journal", [])[-5:]):
        text = row["question"].strip()
        if text and not sensitive(text) and text not in facts:
            facts.append(text[:300])
            if len(facts) >= 5:
                break
    return facts


def writing(s, http, cfg, rec, state, op, affection):
    action, kind, *tokens = op.split(":")
    today = dt.date.today().isoformat()
    facts = facts_for(rec, kind, today)
    title, task = WRITING[kind]
    page = menu(t(title))
    button(page, t(BACK), kind)
    if (
        affection not in WARM
        or not facts
        or http.demo
        or (kind == "letters" and state.get("lastLetter") == today)
    ):
        page["body"] += "\n" + t(
            "Indisponível. Verifique o histórico, permissões e limite de uma carta ao dia.|Unavailable. Check history, permissions and daily letter limit.|No disponible. Revisa historial, permisos y límite diario de cartas."
        )
        return page
    style = rec.get("profile", {}).get("style", "pDefault")
    source = dict(excerpts=facts, affection=affection, style=style)
    import time

    stamp = s.digest(
        [
            cfg["base_url"],
            cfg["provider"],
            cfg["model"],
            cfg["revision"],
            kind,
            source,
            today,
            LANG.get(),
        ]
    )
    if action == "accept":
        draft = getattr(http, "writing_draft", None)
        http.writing_draft = None
        if (
            not draft
            or tokens != [draft[0]]
            or draft[1] != stamp
            or time.monotonic() > draft[2]
        ):
            page["body"] += "\n" + t(
                "Prévia expirada.|Preview expired.|Vista previa caducada."
            )
            return page
        text = draft[3]
        if kind == "letters":
            state.setdefault(kind, []).append(
                dict(title=t(title), body=text, date=today, favorite=False)
            )
            state["lastLetter"] = today
        elif kind == "diary":
            row = next(r for r in state[kind] if r["date"] == today)
            row["body"] = row["body"].split("\n✧\n")[0] + "\n✧\n" + text
        page["body"] += "\n" + t("Salvo.|Saved.|Guardado.")
        return page
    if action == "preview":
        token = os.urandom(16).hex()
        http.pending_writing = (token, stamp, time.monotonic() + 120)
        page["body"] += (
            "\n"
            + t(
                "Uma chamada pode consumir crédito. Enviar estes dados?|One request may cost credit. Send these details?|Una solicitud puede consumir crédito. ¿Enviar estos datos?"
            )
            + "\n"
            + cfg["provider"]
            + " · "
            + cfg["model"]
            + " · "
            + cfg["base_url"]
            + "\n"
            + affection
            + " · "
            + style
            + "\n"
            + "\n".join(facts)
        )
        button(
            page,
            t("Autorizar uma vez|Allow once|Autorizar una vez"),
            "generate:" + kind + ":" + token,
        )
        return page
    pending = getattr(http, "pending_writing", None)
    http.pending_writing = None
    if (
        not pending
        or tokens != [pending[0]]
        or pending[1] != stamp
        or pending[2] < time.monotonic()
    ):
        page["body"] += "\n" + t(
            "Confirme novamente.|Please confirm again.|Confirma de nuevo."
        )
        return page
    text = s.compose(http, cfg, rec, affection, t(task), source)
    if not text or any(
        r.get("body") == text for r in state.get(kind, []) if isinstance(r, dict)
    ):
        page["body"] += "\n" + t(
            "Sem novo texto. Confira o limite ou use a opção local.|No new text. Check limit or use local writing.|Sin texto nuevo. Revisa el límite o usa la opción local."
        )
        return page
    if kind != "notes":
        token = os.urandom(16).hex()
        http.writing_draft = (token, stamp, time.monotonic() + 300, text)
        button(
            page,
            t(
                "Revisei os fatos. Salvar|Facts checked. Save|Revisé los hechos. Guardar"
            ),
            "accept:" + kind + ":" + token,
        )
    page["paper"] = True
    page["body"] += "\n\n" + text
    return page


def write_day(rec, day, state_name):
    state = rec.get("club", {})
    if (
        not state.get("journalOn")
        or state_name not in WARM
        or state.get("skipDay") == day
    ):
        return
    subject = rec["journal"][-1]["question"].strip()
    if not subject or sensitive(subject):
        return
    pages = state.setdefault("diary", [])
    page = next((r for r in pages if r["date"] == day), None)
    if not page:
        page = dict(
            title=t(DIARY),
            body=t(
                "Quero lembrar da nossa conversa de hoje.|I want to remember our conversation today.|Quiero recordar nuestra conversación de hoy."
            ),
            date=day,
            favorite=False,
        )
        pages.append(page)
    moment = (
        t(ACTIVITIES[state["event"]][0])
        if state.get("event")
        else t("Conversa|Conversation|Conversación")
    )
    label = t("Guardei estas palavras|I kept these words|Guardé estas palabras")
    if re.search("consegui|terminei|finished|graduated|logré|terminé", subject, re.I):
        label = t(
            "Uma conquista que me contaram|An achievement shared with me|Un logro que me contaron"
        )
    line = moment + " · " + label + " — “" + subject[:300] + "”"
    if line not in page["body"]:
        parts = page["body"].split("\n✧\n", 1)
        parts[0] = (parts[0] + "\n" + line)[-3500:]
        page["body"] = "\n✧\n".join(parts)


def reading(rec, state, op, value, affection):
    day = dt.date.today().isoformat()
    if op == "visit" and affection in ("BROKEN", "DISTRESSED", "UPSET"):
        return menu("")
    if op == "visit":
        last = state.get("lastNote")
        if (
            not state.get("surprise")
            or last
            and (dt.date.today() - dt.date.fromisoformat(last)).days
            < state.get("frequency", 1)
        ):
            return menu("")
        state["lastNote"] = day
        hour = dt.datetime.now().hour
        if rec.get("profile", {}).get("birthday") == day[5:]:
            return menu(t("Feliz aniversário!|Happy birthday!|¡Feliz cumpleaños!"))
        if day.endswith("-12-25"):
            return menu(t("Feliz Natal!|Merry Christmas!|¡Feliz Navidad!"))
        greetings = [
            "Bom dia! Uma página em branco nos espera.|Good morning! A blank page awaits.|¡Buenos días! Nos espera una página en blanco.",
            "Uma pausa para respirar?|Time for a breather?|¿Una pausa para respirar?",
            "Que sua noite seja tranquila.|Wishing you a peaceful night.|Que tengas una noche tranquila.",
        ]
        section = 0 if 5 <= hour < 12 else 1 if 12 <= hour < 18 else 2
        if dt.date.today().toordinal() % 2:
            greetings = [
                "Qual é seu plano para hoje?|What are your plans today?|¿Qué planes tienes hoy?",
                "Uma ideia pode virar um poema.|One idea can become a poem.|Una idea puede volverse poema.",
                "A lua desenha versos no céu.|The moon writes across the sky.|La luna escribe en el cielo.",
            ]
        recent = [
            n
            for n in active(state, day)
            if n["cat"] in (3, 9) and not sensitive(n["text"])
        ]
        if recent and state.get("follow"):
            return menu(
                t(
                    "Lembrei disso. Quer me contar mais?|I remembered this. Want to tell me more?|Recordé esto. ¿Quieres contarme más?"
                )
                + " “"
                + recent[-1]["text"]
                + "”"
            )
        return menu(t(greetings[section]))
    if op == "notes" or op == "freq":
        if op == "freq":
            state["frequency"] = {1: 3, 3: 7, 7: 1}[state.get("frequency", 1)]
        page = menu(t(NOTES))
        button(page, t("Bilhete com IA|AI note|Nota con IA"), "preview:notes")
        toggle(page, state, "surprise", NOTES)
        button(
            page,
            t("Intervalo em dias|Days between notes|Intervalo en días")
            + " · "
            + str(state.get("frequency", 1)),
            "freq",
        )
        return page
    action, _, args = op.partition(":")
    key = args.split(":")[0] if args else action
    if key not in BOOKS:
        raise ValueError()
    rows = state.setdefault(key, [])
    facts = facts_for(rec, "letters", day) if action == "compose" else []
    if (
        action == "compose"
        and state.get("lastLetter") != day
        and facts
        and (affection is None or affection in WARM)
    ):
        style = rec.get("profile", {}).get("style")
        opening = t("Uma pequena lembrança|A little keepsake|Un pequeño recuerdo")
        if affection in ("HAPPY", "AFFECTIONATE", "ENAMORED", "LOVE"):
            opening = t("Com carinho|With affection|Con cariño")
        line = t(
            {
                "pPoem": "Um instante entre as linhas.|A moment between the lines.|Un instante entre líneas.",
                "pCalm": "Vamos devagar.|Let's take it slowly.|Vamos despacio.",
                "pFun": "Encontrei um tesouro!|I found a treasure!|¡Encontré un tesoro!",
            }.get(
                style,
                "Quis guardar estas palavras.|I wanted to keep these words.|Quise guardar estas palabras.",
            )
        )
        if rec.get("profile", {}).get("birthday") == day[5:]:
            opening = t("Feliz aniversário|Happy birthday|Feliz cumpleaños")
        elif day.endswith("-12-25"):
            opening = t("Feliz Natal|Merry Christmas|Feliz Navidad")
        since = rec.get("profile", {}).get("since")
        if since:
            line += "\n" + t("Desde |Since |Desde ") + since
        thanks = t(
            "Obrigada por compartilhar isso comigo.|Thank you for sharing this with me.|Gracias por compartir esto conmigo."
        )
        if any(
            re.search("consegui|terminei|finished|graduated|logré|terminé", x, re.I)
            for x in facts
        ):
            thanks = t(
                "Obrigada por me contar sobre sua conquista.|Thank you for sharing your achievement.|Gracias por contarme tu logro."
            )
        text = (
            opening
            + "\n"
            + line
            + "\n\n"
            + "\n".join("“" + x + "”" for x in facts)
            + "\n"
            + thanks
            + "\n\n— Monika"
        )
        if not any(r["body"] == text for r in rows):
            rows.append(dict(title=opening, body=text, date=day, favorite=False))
            state["lastLetter"] = day
    if action in ("read", "fav", "erase"):
        i = int(args.split(":")[1])
        row = rows[i]
        if action == "erase":
            if key == "poems" and row["body"] == state.get("draft"):
                state["draft"] = ""
            if key == "diary" and row["date"] == day:
                state["skipDay"] = day
            rows.pop(i)
        else:
            if action == "fav":
                row["favorite"] = not row["favorite"]
            page = menu(row["date"] + " · " + row["title"] + "\n\n" + row["body"])
            page["paper"] = key == "letters"
            if key != "diary":
                button(page, "★" if row["favorite"] else "☆", "fav:" + args)
            button(page, t(DELETE), "erase:" + args)
            button(page, t(BACK), key)
            return page
    page = menu(
        t(
            LETTERS
            if key == "letters"
            else DIARY
            if key == "diary"
            else "Poemas|Poems|Poemas"
        )
    )
    if key in ("letters", "diary"):
        button(
            page,
            t("Prévia para IA|Preview for AI|Vista previa para IA"),
            "preview:" + key,
        )
    if key == "diary":
        toggle(
            page,
            state,
            "journalOn",
            "Registrar trechos das conversas do dia|Record daily chat excerpts|Guardar fragmentos de conversación del día",
        )
    elif key == "letters":
        button(
            page,
            t(
                "Carta local gratuita (1/dia)|Free local letter (1/day)|Carta local gratis (1/día)"
            ),
            "compose:letters",
        )
    if action == "compose" and not facts:
        page["body"] += "\n" + t(
            "Sem trechos disponíveis.|No available excerpts.|Sin fragmentos disponibles."
        )
    elif action == "compose":
        page["body"] += "\n" + t(
            "Sem conversa disponível.|No conversation available.|No hay conversación disponible."
            if not rec.get("journal")
            else "Confira a coleção. Limite de uma carta por dia.|Check the collection. One letter per day.|Revisa la colección. Una carta al día."
        )
    for i in reversed(range(len(rows))):
        row = rows[i]
        button(
            page,
            ("★ " if row["favorite"] else "") + row["date"] + " · " + row["title"][:90],
            "read:" + key + ":" + str(i),
        )
    return page


OPTIONS.update(faces=False, pauses=False, contextual=False)
IMMERSION = "Expressões e contexto|Expressions and context|Expresiones y contexto"


def enhance(output, state, affection, message=""):
    if output.get("recusa") or affection in ("BROKEN", "DISTRESSED", "UPSET"):
        return
    if state.get("pauses"):
        output["pause"] = True
    if not state.get("faces"):
        return
    lines = output["texto"].splitlines()
    codes = output.get("expressoes") or [output["expressao"]] * len(lines)
    rules = [
        ("preocup|worried|sorry|sinto muito|lo siento", "1ekc"),
        ("ha ha|haha|ahaha|jaja|hehe|hihi|rsrs|kkk|giggl|risos|jeje", "1hub"),
        ("incrível|amazing|increíble|fantástic|excited", "1sua"),
        ("really[?!]|sério[?!]|en serio[?!]", "1wua"),
        ("obrigad|thank|gracias", "1dka"),
        ("corad|blush|sonroj", "1ekbsa"),
        ("vergonha|embarrass|vergüenza", "1rksdla"),
        ("surpres|surpris|sorpres", "1wud"),
    ]
    changed = []
    for line, code in zip(lines, codes):
        if code == "1eua":
            code = next(
                (c for pattern, c in rules if re.search(pattern, line, re.I)), code
            )
        if (
            not changed
            and code in ("1eua", "1dka")
            and re.search(
                r"você é (?:linda|bonita)|you(?: are|'re) (?:beautiful|pretty)|eres (?:hermosa|bonita)",
                message,
                re.I,
            )
        ):
            code = "1ekbsa"
        if (
            changed
            and code == "1eua"
            and changed[-1] in ("1ekc", "1dkc", "1hub", "1sua", "1wud")
        ):
            code = "1eka" if changed[-1] in ("1ekc", "1dkc") else "1hua"
        changed.append(code)
    output["expressao"] = changed[0]
    if len(changed) > 1:
        output["expressoes"] = changed


def context(rec):
    returning = rec.get("ultima") and rec["ultima"] < dt.date.today().isoformat()
    if not rec.get("club", {}).get("contextual") or (
        not returning and rec.get("turnos", 0) % 6
    ):
        return {}
    now = dt.datetime.now()
    data = {"hour": now.hour, "month_day": now.strftime("%m-%d")}
    data["period"] = ("night", "morning", "afternoon", "evening")[now.hour // 6]
    if (
        rec.get("ultima")
        and rec["ultima"] < now.date().isoformat()
        and rec["ultima"] == rec["club"].get("importantDay")
    ):
        data["after_important_chat"] = True
    if rec.get("ultima"):
        data["days_since_chat"] = max(
            0, (now.date() - dt.date.fromisoformat(rec["ultima"])).days
        )
    for field in ("birthday", "since"):
        date = rec.get("profile", {}).get(field)
        if date and date[-5:] == data["month_day"]:
            data[field] = True
    return data


DATES = "Encontros|Dates|Encuentros"
HELP = "Ajuda|Help|Ayuda"
ACTIVITIES = {
    "coffee": (
        "Café|Coffee|Café",
        "Bebida e assunto|Drink and subject|Bebida y tema",
        "Converse com calma durante um café imaginário.|Chat over an imaginary coffee.|Charla durante un café imaginario.",
    ),
    "stars": (
        "Estrelas|Stars|Estrellas",
        "Sonho ou assunto|Dream or topic|Sueño o tema",
        "Imagine um céu noturno e converse sobre sonhos.|Imagine a night sky and talk about dreams.|Imagina el cielo nocturno y habla de sueños.",
    ),
    "poem": (
        "Poema|Poem|Poema",
        "Tema|Theme|Tema",
        "Escreva um verso por vez, alternando comigo.|Write one verse at a time, alternating with me.|Escribe un verso por turno, alternando conmigo.",
    ),
    "film": (
        "Filme|Movie|Película",
        "Título|Title|Título",
        "Comente só o relato do jogador. Sem spoilers sem permissão. Você não vê a tela.|Discuss only the player's account. No spoilers without permission. You cannot see the screen.|Comenta solo el relato del jugador. Sin spoilers sin permiso. No ves la pantalla.",
    ),
    "trip": (
        "Viagem imaginária|Imaginary trip|Viaje imaginario",
        "Destino|Destination|Destino",
        "Planeje uma viagem fictícia, comidas e passeios.|Plan a fictional trip, food and outings.|Planea un viaje ficticio, comidas y paseos.",
    ),
}
# Choices are stored as indices, so a language change also updates the itinerary.
STEPS = {
    "coffee": [
        (
            "O que vamos servir?|What shall we pour?|¿Qué servimos?",
            "Café com leite|Latte|Café con leche",
            "Chá de ervas|Herbal tea|Té de hierbas",
        ),
        (
            "Onde sentamos?|Where shall we sit?|¿Dónde nos sentamos?",
            "Perto da janela|At the window|En la ventana",
            "No jardim|In the garden|En el jardín",
        ),
        (
            "Sobre o que conversamos?|What shall we talk about?|¿De qué hablamos?",
            "Planos do dia|Plans for today|Planes del día",
            "Uma lembrança boa|A happy memory|Un recuerdo feliz",
        ),
    ],
    "stars": [
        (
            "Onde imaginamos o céu?|Where do we imagine the sky?|¿Desde dónde miramos el cielo?",
            "Na praia|At the beach|En la playa",
            "Na montanha|On a mountain|En la montaña",
        ),
        (
            "O que procuramos?|What are we looking for?|¿Qué buscamos?",
            "Constelações|Constellations|Constelaciones",
            "Estrelas cadentes|Shooting stars|Estrellas fugaces",
        ),
        (
            "Que ideia levamos?|What idea do we take away?|¿Qué idea nos llevamos?",
            "Um desejo|A wish|Un deseo",
            "Uma pergunta sobre o universo|A question about space|Una pregunta sobre el universo",
        ),
    ],
    "trip": [
        (
            "Como chegamos?|How do we travel?|¿Cómo viajamos?",
            "Trem|Train|Tren",
            "Barco|Boat|Barco",
        ),
        (
            "Primeira parada?|First stop?|¿Primera parada?",
            "Museu|Museum|Museo",
            "Parque|Park|Parque",
        ),
        (
            "Onde vamos comer?|Where shall we eat?|¿Dónde comemos?",
            "Mercado local|Local market|Mercado local",
            "Piquenique|Picnic|Pícnic",
        ),
    ],
    "film": [
        (
            "Como comentar seu relato?|How shall we discuss your account?|¿Cómo comentamos tu relato?",
            "Sem spoilers|No spoilers|Sin spoilers",
            "Só o trecho narrado|Only the scene described|Solo la escena narrada",
        ),
        (
            "Em que focamos?|What shall we focus on?|¿En qué nos fijamos?",
            "Personagens|Characters|Personajes",
            "Fotografia|Cinematography|Fotografía",
        ),
        (
            "Como terminamos?|How shall we wrap up?|¿Cómo terminamos?",
            "Dar uma nota|Give a rating|Puntuar",
            "Imaginar outro final|Imagine another ending|Imaginar otro final",
        ),
    ],
    "poem": [
        (
            "Qual forma?|Which form?|¿Qué forma?",
            "Verso livre|Free verse|Verso libre",
            "Rimas em pares|Rhyming couplets|Rimas en pares",
        ),
        (
            "Que imagem usamos?|Which image shall we use?|¿Qué imagen usamos?",
            "Chuva|Rain|Lluvia",
            "Aurora|Dawn|Amanecer",
        ),
        (
            "Qual tom para o final?|What mood for the ending?|¿Qué tono para el final?",
            "Esperança|Hope|Esperanza",
            "Saudade|Longing|Nostalgia",
        ),
    ],
}


def itinerary(state):
    return [
        t(STEPS[state["event"]][i][int(k) + 1])
        for i, k in enumerate(state.get("trail", ""))
    ]


OPTIONS.update(event="", subject="", draft="", poems=[], trail="")
BOOKS += ("poems",)


def unsaved(state):
    return bool(state.get("draft")) and not any(
        p["body"] == state["draft"] for p in state.get("poems", [])
    )


def dates(rec, state, op, value, affection):
    if (op == "finish" or op.startswith("begin:")) and unsaved(state):
        page = menu(
            t(
                "Descartar o poema não salvo?|Discard the unsaved poem?|¿Descartar el poema sin guardar?"
            )
        )
        button(page, t(BACK), "dates")
        button(page, t(DELETE), "discard")
        return page
    summary = ""
    if op.startswith("step:"):
        _, event, index, choice = op.split(":")
        trail = state.get("trail", "")
        if (
            event != state.get("event")
            or affection not in WARM
            or index != str(len(trail))
            or len(trail) >= 3
            or choice not in ("0", "1")
        ):
            return menu(
                t(
                    "Reabra o encontro.|Reopen the activity.|Vuelve a abrir la actividad."
                )
            )
        state["trail"] = trail + choice
    if op in ("finish", "discard"):
        if state.get("event"):
            summary = (
                t("Encerrado|Finished|Finalizado")
                + " · "
                + t(ACTIVITIES[state["event"]][0])
                + " · "
                + state["subject"]
                + "\n"
                + " → ".join(itinerary(state))
            )
        state.update(event="", subject="", draft="", trail="")
        rec["activity"] = "freeChat"
    if op.startswith("begin:"):
        name = op.split(":")[1]
        if (
            not value
            or name not in ACTIVITIES
            or affection not in ("NORMAL", "HAPPY", "AFFECTIONATE", "ENAMORED", "LOVE")
        ):
            raise ValueError()
        state.update(event=name, subject=value, draft="", trail="")
        rec["activity"] = "freeChat"
    if op == "keep" and state.get("draft"):
        poems = state.setdefault("poems", [])
        if not any(p["body"] == state["draft"] for p in poems):
            poems.append(
                dict(
                    title=state["subject"][:55],
                    body=state["draft"],
                    date=dt.date.today().isoformat(),
                    favorite=False,
                )
            )
    page = menu(
        t(DATES)
        + "\n"
        + t(
            "A conversa pode consumir API. Use /guardar para o álbum.|Chat may use API credit. Use /save for the album.|La charla puede usar la API. Usa /guardar para el álbum."
        )
    )
    if op == "keep":
        page["body"] += "\n" + t(
            "No álbum.|In the album.|En el álbum."
            if state.get("draft")
            else "Escreva um verso primeiro.|Write a verse first.|Escribe un verso primero."
        )
    if summary:
        page["body"] = summary + "\n" + page["body"]
    current = state.get("event")
    if current:
        choices = itinerary(state)
        progress = len(choices)
        page["activity"] = current
        page["body"] += "\n%d / 3 · " % progress + " → ".join(choices)
        if progress < 3 and affection in WARM:
            question, left, right = STEPS[current][progress]
            page["body"] += "\n" + t(question)
            for i, label in enumerate((left, right)):
                button(page, t(label), "step:%s:%d:%d" % (current, progress, i))
        elif progress == 3:
            page["body"] += "\n" + t(
                "Escolhas concluídas. Converse ou encerre.|Choices complete. Chat or finish.|Elecciones listas. Conversa o termina."
            )
        page["body"] += "\n" + t(ACTIVITIES[current][0]) + " · " + state["subject"]
        if current == "poem":
            page["body"] += "\n" + state.get("draft", "")
            button(page, t("Salvar poema|Save poem|Guardar poema"), "keep")
        button(page, t("Conversar|Chat|Charlar"), "close")
        button(
            page,
            t(
                "Encerrar (descarta rascunho)|End (discard draft)|Terminar (descartar borrador)"
            ),
            "finish",
        )
    elif affection in ("NORMAL", "HAPPY", "AFFECTIONATE", "ENAMORED", "LOVE"):
        for k, (title, prompt, rule) in ACTIVITIES.items():
            button(page, t(title), "begin:" + k, t(prompt))
    else:
        page["body"] += "\n" + t(
            "Prefiro deixar para outra hora.|I'd rather wait.|Prefiero dejarlo para otro momento."
        )
    button(page, t("Poemas|Poems|Poemas"), "poems")
    return page


def help_page():
    rows = [
        "Conversa|Chat|Charla",
        "/config · provedor|/config · provider|/ajustes · proveedor",
        "/perfil · preferências|/profile · preferences|/perfil · preferencias",
        "/diagnostico · verificar|/diagnostics · check|/diagnostico · verificar",
        "/economia · limites|/economy · limits|/ahorro · límites",
        "/regenerar · tentar novamente|/retry · try again|/regenerar · intentar otra vez",
        "/sair · encerrar|/exit · close|/salir · cerrar",
        "Memória|Memory|Memoria",
        "/memoria · consultar|/memory · review|/memoria · consultar",
        "/lembrancas · editar|/memories · edit|/recuerdos · editar",
        "/esquecer · remover termo|/forget · remove term|/olvidar · eliminar término",
        "/apagar · limpar tudo|/reset · erase all|/borrar · eliminar todo",
        "/guardar · salvar momento|/save · keep moment|/guardar · guardar momento",
        "/album · momentos|/album · moments|/album · momentos",
        "/historico · reler|/history · reread|/historial · releer",
        "/exportar · criar cópia|/export · backup|/exportar · crear copia",
        "/importar · restaurar|/import · restore|/importar · restaurar",
        "/desfazer · reverter importação|/undo · undo import|/deshacer · revertir importación",
        "Anexos|Attachments|Adjuntos",
        "/arquivo · anexar|/file · attach|/archivo · adjuntar",
        "/ler · consultar|/read · review|/leer · consultar",
        "/remover · soltar anexo|/detach · remove file|/quitar · retirar archivo",
        "Atividades|Activities|Actividades",
        "/estudo · estudar|/study · learn|/estudio · estudiar",
        "/quiz · perguntas|/quiz · questions|/quiz · preguntas",
        "/jogos · brincar|/games · play|/juegos · jugar",
        "/historia · escrever juntos|/story · write together|/historia · escribir juntos",
        "/normal · encerrar modo|/normal · exit mode|/normal · salir del modo",
        "/extras · opções|/extras · options|/extras · opciones",
        "/cartas · coleção|/letters · collection|/cartas · colección",
        "/diario · páginas|/diary · pages|/diario · páginas",
        "/encontros · planos|/dates · plans|/encuentros · planes",
        "/central · menu|/hub · menu|/centro · menú",
        "/ajuda · comandos|/help · commands|/ayuda · comandos",
    ]
    return menu("\n".join(t(row) for row in rows))


def suggestion(rec, state):
    """Classify only the latest local user turn. Never save without a click."""
    rows = rec.get("journal", [])
    day = dt.date.today()
    if not rows or rows[-1].get("date") != day.isoformat() or rec.get("imported"):
        return None
    msg = rows[-1]["question"].strip()
    if (
        not msg
        or len(msg) > 300
        or "?" in msg
        or any(n["text"].casefold() == msg.casefold() for n in state.get("notes", []))
    ):
        return None
    if sensitive(msg):
        return None
    kinds = [
        (
            10,
            r"prova|exam|examen|viagem|viaje|trip|entrevista|interview|reunião|reunión|meeting|class|aula|clase|estudar|study|estudiar|tenho|i have|tengo",
        ),
        (
            9,
            r"consegui|terminei|me formei|i finished|i graduated|i achieved|logré|terminé|me gradué",
        ),
        (8, r"prometo|i promise"),
        (
            3,
            r"meu projeto|my project|mi proyecto|meu objetivo|my goal|mi objetivo|quero aprender|quiero aprender|i want to learn",
        ),
        (2, r"meu sonho|my dream|mi sueño"),
        (
            4,
            r"gosto de|eu gosto|não gosto mais de|i like|i no longer like|i don't like|me gusta|prefiro|prefiero|i prefer",
        ),
        (5, r"estudo|estoy estudiando|i study|me interesso|interested in|me interesa"),
    ]
    for cat, pattern in kinds:
        if cat == 10 and not deadline(msg, day):
            continue
        if cat not in state.get("disabled", []) and re.search(
            r"\b(?:" + pattern + r")\b", msg, re.I
        ):
            return cat, msg
    return None
