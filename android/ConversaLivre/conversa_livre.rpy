# -*- coding: utf-8 -*-
init -991 python in ddlcia:
    import store
    import json
    import os
    _catalog = store.renpy.file("Submods/ConversaLivre/texts.json")
    try:
        texts = json.loads(_catalog.read().decode("utf-8"))

    finally:
        _catalog.close()
    del _catalog

    DEFAULT_LANG = "pt-BR"

    def lang():
        return getattr(store.persistent, "_ddlcia_language", None) or DEFAULT_LANG

    def ui_lang():
        code = lang()
        return code if code in ("en", "pt-BR", "es") else DEFAULT_LANG

    def tr(key):
        return texts[key][ui_lang()]

    def refresh():
        for key in texts:
            globals()["txt_" + key] = tr(key)

    def choose(code):
        store.persistent._ddlcia_language = code
        refresh()
        registered = store.mas_submod_utils.submod_map.get("Conversa Livre")
        if registered is not None:
            registered.description = tr("desc")
        event = store.mas_getEV("ddlcia_conversa_livre")
        if event is not None:
            event.prompt = tr("talk")
        store.renpy.save_persistent()
        store.renpy.restart_interaction()

    pairing = ""
    try:
        _link = store.renpy.file("Submods/ConversaLivre/cl_pair.txt")
        try:
            _pin = _link.read(9).decode("ascii")
            if len(_pin) == 8 and _pin.isdigit():
                pairing = _pin
        finally:
            _link.close()
    except Exception:
        pass

    def submit_mobile():
        widget = store.renpy.get_widget("ddlcia_input", "input")
        if widget is not None and widget.content.strip():
            return widget.content

    refresh()

init -990 python:
    store.mas_submod_utils.Submod(
        author="Luuminakamura",
        name="Conversa Livre",
        version="0.2.6",
        description=ddlcia.tr("desc"),
        settings_pane="ddlcia_panel"
    )

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="ddlcia_conversa_livre",
        category=["monika"],
        prompt=ddlcia.tr("talk"),
        aff_range=(mas_aff.BROKEN, None),
        pool=True,
        unlocked=True
    ))

init 10 python in ddlcia:
    import store
    try:
        import httplib
    except ImportError:
        import http.client as httplib
    try:
        string_types = (basestring,)
        text_type = unicode
    except NameError:
        string_types = (str, bytes)
        text_type = str
    import json
    import time

    EVENT = "ddlcia_conversa_livre"
    PORT = 18766
    CODES = ('1eua', '1hua', '1eka', '1hksdlb', '1wud', '1ekc', '1hub', '1eub', '1ekbsa', '1rksdla', '1tuu', '1esc', '1euc', '1dkc')

    # O MAS monta as opções de Talk imediatamente antes de display_menu.
    def wrap_menu(original):
        def display(items, *args, **kwargs):
            if kwargs.get("screen") != "talk_choice":
                return original(items, *args, **kwargs)
            options = list(items)
            for index, item in enumerate(options):
                if item[1] == "prompt":
                    options.insert(index + 1, (tr("talk"), EVENT))
                    break
            for index, item in enumerate(options):
                if item[1] == "goodbye":
                    options.insert(index, (tr("bye"), "ddlcia_bye"))
                    break
            selected = original(options, *args, **kwargs)
            if selected == "ddlcia_bye":
                store.mas_setEventPause(None)
                store.MASEventList.push("bye_goodbye", skipeval=True)
                return "nevermind"
            if selected == EVENT:
                store.mas_setEventPause(None)
                store.MASEventList.push(EVENT, skipeval=True)
                return "nevermind"
            return selected
        display.ddlcia_installed = True
        return display

    if not getattr(store.renpy.display_menu, "ddlcia_installed", False):
        store.renpy.display_menu = wrap_menu(store.renpy.display_menu)

    def request(method, route, payload=None):
        if payload is not None:
            payload.setdefault("idioma", lang())
        conn = httplib.HTTPConnection("127.0.0.1", PORT, timeout=3 if method == "GET" else 65)
        try:
            body = json.dumps(payload, ensure_ascii=True) if payload is not None else None
            conn.request(method, route, body, {"Content-Type": "application/json", "X-CL-Code": pairing})
            response = conn.getresponse()
            raw = response.read(65537)
            if len(raw) > 65536:
                return None
            data = json.loads(raw.decode("utf-8"))
            if response.status != 200:
                if payload and "mensagem" in payload and data.get("mensagem"):
                    return {"texto": data["mensagem"], "expressao": "1ekc", "erro": True}
                return None
            return data
        finally:
            conn.close()

    STATES = ("BROKEN", "DISTRESSED", "UPSET", "NORMAL", "HAPPY", "AFFECTIONATE", "ENAMORED", "LOVE")

    def snapshot():
        p = store.persistent
        events = sum(1 for ev in store.evhand.event_database.values() if getattr(ev, "shown_count", 0))
        facts = [
            tr("ctxPlayer") % player_name(),
            tr("visits") % store.mas_getTotalSessions(),
            tr("mins") % (store.mas_getTotalPlaytime().total_seconds() / 60),
            tr("seen") % events,
            tr("sorry") % sum((p._mas_apology_reason_use_db or {}).values())
        ]
        if p._date_last_given_roses:
            facts.append(tr("roses") % p._date_last_given_roses)
        if p._mas_acs_enable_promisering:
            facts.append(tr("ring"))
        if p.monika_reload:
            facts.append(tr("reloads") % p.monika_reload)
        return {"estado": STATES[store.mas_curr_affection - 1],
                "afeto": float(store._mas_getAffection()), "contexto": "; ".join(facts)[:400]}

    def plain(text):
        import unicodedata
        if not isinstance(text, string_types):
            return u""
        if isinstance(text, bytes):
            text = text.decode("utf-8", "ignore")
        return u" ".join(unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode("ascii").split())

    def player_name():
        name = getattr(store, "player", None) or getattr(store.persistent, "playername", None)
        if isinstance(name, bytes):
            name = name.decode("utf-8", "ignore")
        if not isinstance(name, string_types) or not name.strip():
            name = tr("playerDefault")
        return safe(u" ".join(name.split()))[:24] or safe(tr("playerDefault"))

    def adjust(message, demo, refused=False):
        import datetime
        import re
        p = store.persistent
        if demo or refused or not p._ddlcia_changes:
            return
        today = datetime.date.today().isoformat()
        day, count = p._ddlcia_budget
        if day and today < day:
            return
        if today != day:
            count = 0
        if count >= 6:
            return
        text = plain(message)
        if not text:
            return
        before = float(store._mas_getAffection())
        if re.search(r"\b(?:i hate you|you are useless|voce e inutil|voce e um lixo|te odeio|eu te odeio)\b", text):
            p._ddlcia_budget = (today, count + 1)
            store.mas_loseAffection(amount=0.1)
            if float(store._mas_getAffection()) < before - 0.001:
                store.renpy.notify(tr("affDown"))
            return
        cared = re.search(
            r"\b(?:obrigad[oa]|thanks?|thank you|agradec\w*|desculp\w*|perdao|me perdoa|sinto muito|sorry|"
            r"gosto (?:muito )?de voce|gosto de conversar|adoro (?:voce|conversar)|amo (?:voce|conversar)|"
            r"te amo|i love (?:you|talking)|love you|you matter|voce (?:e|importa)|voce e (?:especial|importante|incrivel|fofa?|querida?)|"
            r"me importo com voce|cuido de voce|voce faz (?:bem|falta)|you(?:'re| are) (?:special|important|sweet|amazing)|"
            r"i care about you|i like (?:you|talking)|aprecio voce|admiro voce)\b", text)
        if cared:
            amount = 0.8
        elif len(text) >= 12 or len(text.split()) >= 3:
            amount = 0.3
        else:
            return
        p._ddlcia_budget = (today, count + 1)
        store.mas_gainAffection(amount=amount)
        if float(store._mas_getAffection()) > before + 0.001:
            store.renpy.notify(tr("affUp"))

    def goodbye(text):
        import re
        return bool(re.match(u"^(?:adeus|goodbye|adi[oó]s)(?:[ ,!….-]+(?:monika|mônica|monica))?[ .!…]*$", text.strip().lower()))

    def safe(text):
        return text.replace("{", "(").replace("}", ")").replace("[", "(").replace("]", ")")

    def fill_name(text):
        import re
        return re.sub(
            r"(?i)[\(\[\{<]\s*(?:player(?:'s)?\s*(?:name)?|play|playername|jogador(?:a)?|nome\s+do\s+jogador|your\s+name|name)\s*[\)\]\}>]",
            lambda match: player_name(), text)

    def memory(action, term, page):
        try:
            return request("POST", "/chat", {"acao": action, "termo": term, "pagina": page,
                "opcoes": store.persistent._ddlcia_options})
        except Exception:
            return None

    interrupted = False

    def interrupt():
        global interrupted
        interrupted = True
        return True

    def pages(text, codes, default):
        import textwrap
        result = []
        if not isinstance(codes, list):
            codes = []
        for index, paragraph in enumerate(text[:4096].splitlines()):
            code = codes[index] if index < len(codes) else default
            if code not in CODES:
                code = "1eua"
            clean = fill_name(safe(u" ".join(paragraph.split())))
            for part in textwrap.wrap(clean, width=165, break_on_hyphens=False):
                face = code
                if result and result[-1][1] == code:
                    face = {'1hua':'1eub','1eub':'1hua','1hub':'1hua','1ekc':'1dkc',
                            '1dkc':'1ekc','1esc':'1ekc','1ekbsa':'1rksdla','1tuu':'1hua',
                            '1hksdlb':'1rksdla','1rksdla':'1eka','1eka':'1eua',
                            '1wud':'1euc','1euc':'1eua'}.get(code,'1euc' if part.endswith('?') else '1eka')
                result.append((part, face))
        return result

    def send(message, consent, destination=None, game=None):
        try:
            data = request("POST", "/chat", dict(game or {}, **{
                "anexo": attachment, "convite": inviting, "mensagem": message, "historico": [], "consentimento": consent, "destino": destination,
                "opcoes": store.persistent._ddlcia_options
            }))
            text = data["texto"]
            if not isinstance(text, string_types) or not text.strip():
                return None
            # Nunca interpretar marcação ou interpolação vinda do modelo.
            boxes = pages(text, data.get("expressoes"), data.get("expressao"))
            if boxes:
                return (boxes, not data.get("erro"), not data.get("recusa"))
        except Exception:
            return None

    attachment = ""
    inviting = False

    def schedule_invite():
        p = store.persistent
        if (p._ddlcia_invites and p._ddlcia_intro and not p.event_list and
                store.mas_isMoniNormal(higher=True) and not store.mas_globals.in_idle_mode and
                time.time() >= p._ddlcia_next_invite):
            p._ddlcia_next_invite = time.time() + 2700
            store.MASEventList.push("ddlcia_invite", skipeval=True)

    store.mas_submod_utils.registerFunction("pick_random_topic", schedule_invite)

    def control(action, options):
        try:
            data = request("POST", "/chat", {"acao": action, "opcoes": options, "idioma": ui_lang()})
            if data and (data.get("ok") or "destino" in data):
                return data
        except Exception:
            pass
        return None

    def edit(info):
        values = {"language": lang()}
        for key, title, limit in (
            ("provider", tr("provider"), 32),
            ("base_url", tr("base_url"), 250),
            ("model", tr("model"), 120),
            ("max_tokens", tr("max_tokens"), 4),

        ):
            value = store.mas_input(title, default=text_type(info[key]), length=limit,
                screen_kwargs={"use_return_button": True}).strip()
            if not value or value.lower() in ("/exit", "/sair"):
                return None
            if key == "max_tokens":
                if not value.isdigit():
                    return None
                value = int(value)
            values[key] = value
        return values

    def run(function, args, seconds):
        try:
            job = store.mas_threading.MASAsyncWrapper(function, async_args=args)
            deadline = time.time() + seconds
            job.start()
            while not job.done():
                if (function is send and interrupted) or time.time() >= deadline:
                    return None
                store.renpy.pause(0.12, hard=True)
            return job.get()
        except (RuntimeError, IOError):
            return None

default persistent._ddlcia_language = "pt-BR"
default persistent._ddlcia_invites = False
default persistent._ddlcia_next_invite = 0
default persistent._ddlcia_intro = False
default persistent._ddlcia_notice = False
default persistent._ddlcia_changes = False
default persistent._ddlcia_points_ready = False
default persistent._ddlcia_budget = ("", 0)
default persistent._ddlcia_options = None
default persistent._ddlcia_consent = None

label ddlcia_invite:
    if not persistent._ddlcia_invites or not mas_isMoniNormal(higher=True):
        return
    $ ddlcia_info = ddlcia.run(ddlcia.control, ("config", persistent._ddlcia_options), 4)
    if not ddlcia_info or ddlcia_info["demo"]:
        return
    $ ddlcia_cloud = ddlcia_info["cloud"]
    $ ddlcia_dest = ddlcia_info["destino"]
    if ddlcia_cloud and persistent._ddlcia_consent != "mas1:" + ddlcia_dest:
        return
    $ ddlcia.inviting = True
    $ ddlcia.attachment = ""
    $ ddlcia_input = ddlcia.tr("invitePrompt") + player[:50]
    jump ddlcia_reply

label ddlcia_conversa_livre:
    $ ddlcia.attachment = ""
    $ ddlcia.inviting = False
    $ ddlcia.refresh()
    if not persistent._ddlcia_points_ready:
        $ persistent._ddlcia_changes = False
        $ persistent._ddlcia_points_ready = True
    if not persistent._ddlcia_notice:
        "[ddlcia.txt_fanNotice]"
        $ persistent._ddlcia_notice = True
    if not persistent._ddlcia_intro:
        m 1eua "[ddlcia.txt_first]"
        m 1eka "[ddlcia.txt_first2]"
        $ persistent._ddlcia_intro = True
    if not ddlcia.pairing:
        $ ddlcia.pairing = mas_input(ddlcia.tr("pair"), length=8).strip()
        if len(ddlcia.pairing) != 8 or not ddlcia.pairing.isdigit():
            $ ddlcia.pairing = ""
            return
    $ ddlcia_info = ddlcia.run(ddlcia.control, ("config", persistent._ddlcia_options), 4)
    if not ddlcia_info:
        $ ddlcia.pairing = ""
        m 1eka "[ddlcia.txt_offline]"
        return
    $ ddlcia_cloud = ddlcia_info["cloud"]
    $ ddlcia_dest = ddlcia_info["destino"]

label ddlcia_write:
    $ ddlcia_input = mas_input(ddlcia.tr("input"), length=500, screen="ddlcia_input").strip()
    $ ddlcia_cmd = ddlcia_input.lower().split(None, 1)
    if ddlcia_cmd and ddlcia_cmd[0] in ("/salir", "/olvidar", "/borrar", "/ajustes", "/archivo", "/leer", "/quitar"):
        $ ddlcia_input = {"/salir":"/sair", "/olvidar":"/esquecer", "/borrar":"/apagar", "/ajustes":"/config", "/archivo":"/arquivo", "/leer":"/ler", "/quitar":"/remover"}[ddlcia_cmd[0]] + ddlcia_input[len(ddlcia_cmd[0]):]
    if ddlcia_cmd and ddlcia_cmd[0] in ("/memory", "/exit", "/reset", "/forget"):
        $ ddlcia_input = {"/memory":"/memoria", "/exit":"/sair", "/reset":"/apagar", "/forget":"/esquecer"}[ddlcia_cmd[0]] + ddlcia_input[len(ddlcia_cmd[0]):]
    $ ddlcia_cmd = None
    if not ddlcia_input or ddlcia_input.lower() == "/sair":
        if ddlcia.attachment:
            $ ddlcia.attachment = ""
            $ ddlcia.run(ddlcia.control, ("descartar", persistent._ddlcia_options), 4)
        return
    if ddlcia.goodbye(ddlcia_input):
        $ ddlcia_input = ""
        $ mas_setEventPause(None)
        jump bye_goodbye
    if ddlcia_input.lower() in ("/arquivo", "/file"):
        $ ddlcia.attachment = ""
        m 1eua "[ddlcia.txt_fileMobile]"
        jump ddlcia_write
    if ddlcia_input.lower() in ("/ler", "/read"):
        $ ddlcia_doc = ddlcia.run(ddlcia.control, ("anexo", persistent._ddlcia_options), 4)
        $ ddlcia.attachment = ddlcia_doc["id"] if ddlcia_doc else ""
        if ddlcia.attachment:
            m 1eua "[ddlcia.txt_activeDoc]"
        else:
            m 1eka "[ddlcia.txt_err_anexo]"
        jump ddlcia_write
    if ddlcia_input.lower() in ("/remover", "/detach"):
        $ ddlcia.attachment = ""
        $ ddlcia.run(ddlcia.control, ("descartar", persistent._ddlcia_options), 4)
        m 1eua "[ddlcia.txt_detached]"
        jump ddlcia_write
    if ddlcia_input.lower() == "/config":
        jump ddlcia_settings

    if ddlcia_input.lower() == "/apagar":
        $ ddlcia.attachment = ""
        jump ddlcia_clear
    if ddlcia_input.lower() == "/memoria":
        $ ddlcia_page = 0
        jump ddlcia_recall
    if ddlcia_input.lower() == "/esquecer":
        m 1eka "[ddlcia.txt_noTerm]"
        jump ddlcia_write
    if ddlcia_input.lower().startswith("/esquecer "):
        $ ddlcia_term = ddlcia_input.split(None, 1)[1]
        if ddlcia.run(ddlcia.memory, ("esquecer", ddlcia_term, 0), 4):
            m 1eka "[ddlcia.txt_forgot]"
        else:
            m 1ekc "[ddlcia.txt_memfail]"
        $ ddlcia_term = ddlcia_input = ""
        jump ddlcia_write

    if ddlcia_cloud and persistent._ddlcia_consent != "mas1:" + ddlcia_dest:
        $ ddlcia_url = ddlcia_info["base_url"].replace("{", "(").replace("}", ")")
        $ ddlcia_privacy = ddlcia.tr("privacy") % ddlcia_url
        m 1eka "[ddlcia_privacy]"
        menu:
            "[ddlcia.txt_allow]":
                $ persistent._ddlcia_consent = "mas1:" + ddlcia_dest
            "[ddlcia.txt_cancel]":
                $ ddlcia_input = ""
                jump ddlcia_write

label ddlcia_reply:
    $ ddlcia.interrupted = False
    show screen ddlcia_interrupt
    $ ddlcia_result = None
    if not ddlcia.interrupted:
        $ ddlcia_result = ddlcia.run(ddlcia.send, (ddlcia_input, ddlcia_cloud, ddlcia_dest, ddlcia.snapshot()), 67)
    if not ddlcia.inviting and ddlcia_result and ddlcia_result[1] and not ddlcia.interrupted:
        $ ddlcia.adjust(ddlcia_input, ddlcia_info["demo"], not ddlcia_result[2])
    $ ddlcia_input = ""
    if ddlcia.inviting and (not ddlcia_result or not ddlcia_result[1]):
        hide screen ddlcia_interrupt
        $ ddlcia.inviting = False
        return
    if ddlcia_result is None and not ddlcia.interrupted:
        m 1eka "[ddlcia.txt_fail]"
    $ ddlcia_index = 0
    while ddlcia_result and not ddlcia.interrupted and ddlcia_index < len(ddlcia_result[0]):
        $ ddlcia_line, ddlcia_code = ddlcia_result[0][ddlcia_index]
        if ddlcia_code == "1eua":
            m 1eua "[ddlcia_line]"
        elif ddlcia_code == "1hua":
            m 1hua "[ddlcia_line]"
        elif ddlcia_code == "1eka":
            m 1eka "[ddlcia_line]"
        elif ddlcia_code == "1hksdlb":
            m 1hksdlb "[ddlcia_line]"
        elif ddlcia_code == "1wud":
            m 1wud "[ddlcia_line]"
        elif ddlcia_code == "1ekc":
            m 1ekc "[ddlcia_line]"
        elif ddlcia_code == "1hub":
            m 1hub "[ddlcia_line]"
        elif ddlcia_code == "1eub":
            m 1eub "[ddlcia_line]"
        elif ddlcia_code == "1ekbsa":
            m 1ekbsa "[ddlcia_line]"
        elif ddlcia_code == "1rksdla":
            m 1rksdla "[ddlcia_line]"
        elif ddlcia_code == "1tuu":
            m 1tuu "[ddlcia_line]"
        elif ddlcia_code == "1esc":
            m 1esc "[ddlcia_line]"
        elif ddlcia_code == "1euc":
            m 1euc "[ddlcia_line]"
        elif ddlcia_code == "1dkc":
            m 1dkc "[ddlcia_line]"
        $ ddlcia_index += 1
    hide screen ddlcia_interrupt
    $ ddlcia_result = ddlcia_line = None
    if ddlcia.inviting:
        $ ddlcia.inviting = False
        if ddlcia.interrupted:
            return
        menu:
            "[ddlcia.txt_nowChat]":
                jump ddlcia_write
            "[ddlcia.txt_laterChat]":
                return
    $ ddlcia.interrupted = False
    jump ddlcia_write

screen ddlcia_interrupt():
    zorder 199
    textbutton ddlcia.tr("interrupt") action Function(ddlcia.interrupt) style "ddlcia_button" xalign 0.98 yalign 0.04
    key "K_F8" action Function(ddlcia.interrupt)

screen ddlcia_input(prompt):
    modal True
    zorder 150
    $ ddlcia_name = ddlcia.player_name()

    add Solid("#160a12d2")

    frame:
        style "ddlcia_panel"
        xalign 0.5
        yalign 0.06
        xsize 980
        ysize 332
        padding (38, 26)

        vbox:
            spacing 12
            xfill True
            yalign 0.5

            fixed:
                xfill True
                ysize 38
                text ddlcia.tr("freeChat") style "ddlcia_title" xalign 0.0 yalign 0.5
                text ddlcia.tr("hint") style "ddlcia_hint" xalign 1.0 yalign 0.5

            text prompt style "ddlcia_prompt"

            frame:
                style "ddlcia_field"
                xfill True
                ysize 86
                padding (24, 14)

                hbox:
                    spacing 10
                    xfill True
                    yalign 0.5
                    text (ddlcia_name + u":") style "ddlcia_name" yalign 0.5
                    input id "input" style "ddlcia_text" yalign 0.5

            null height 4

            hbox:
                spacing 14
                xalign 0.5
                textbutton ddlcia.tr("sendMobile") action Function(ddlcia.submit_mobile) style "ddlcia_button"
                textbutton ddlcia.tr("fileBtn") action Return("/arquivo") style "ddlcia_button"
                textbutton ddlcia.tr("btnMemory") action Return("/memoria") style "ddlcia_button"
                textbutton ddlcia.tr("btnConfig") action Return("/config") style "ddlcia_button"
                textbutton ddlcia.tr("btnExit") action Return("/sair") style "ddlcia_button"

    key "K_ESCAPE" action Return("/sair")

style ddlcia_panel is default:
    background Frame("Submods/ConversaLivre/ui/panel.png", 22, 22, tile=True)

style ddlcia_field is default:
    background Frame("Submods/ConversaLivre/ui/field.png", 22, 22)

style ddlcia_title is default:
    font gui.interface_font
    size 30
    color "#7d1b47"
    bold True

style ddlcia_hint is default:
    font gui.interface_font
    size 16
    color "#8a3f66"

style ddlcia_prompt is default:
    font gui.interface_font
    size 19
    color "#5c1b37"
    xmaximum 900

style ddlcia_name is default:
    font gui.default_font
    size 24
    color "#9c1d57"
    bold True

style ddlcia_text is default:
    font gui.default_font
    size 24
    color "#3a0f22"
    caret "input_caret"
    xmaximum 620
    yalign 0.5

style ddlcia_button is button:
    background Frame("Submods/ConversaLivre/ui/button.png", 22, 22)
    hover_background Frame("Submods/ConversaLivre/ui/button_hover.png", 22, 22)
    xsize 166
    ysize 50
    padding (12, 6)

style ddlcia_button_text is button_text:
    font gui.interface_font
    size 20
    color "#3d1c2d"
    hover_color "#7d1b47"
    xalign 0.5
    yalign 0.5
    outlines []

label ddlcia_settings:
    $ ddlcia_mode = ddlcia.tr("demo") if ddlcia_info["demo"] else ddlcia.tr("real")
    $ ddlcia_desc = ("%(provider)s | %(model)s | %(max_tokens)s tokens | %(language)s" % ddlcia_info).replace("{", "(").replace("}", ")")
    menu:
        "[ddlcia_mode] — [ddlcia_desc]"
        "[ddlcia.txt_invites]":
            $ persistent._ddlcia_invites = not persistent._ddlcia_invites
            if persistent._ddlcia_invites:
                m 1hua "[ddlcia.txt_inviteOn]"
            else:
                m 1eua "[ddlcia.txt_inviteOff]"
            jump ddlcia_settings
        "[ddlcia.txt_checkNew]":
            $ ddlcia_update = ddlcia.run(ddlcia.control, ("update", persistent._ddlcia_options), 9)
            if ddlcia_update and not ddlcia_update.get("url"):
                "[ddlcia.txt_currentBuild]"
            elif ddlcia_update and ddlcia_update["url"].startswith("https://github.com/Luuminakamura/ddlciamonika/releases/download/"):
                menu:
                    "[ddlcia.txt_downloadNew]":
                        $ renpy.run(OpenURL(ddlcia_update["url"]))
                    "[ddlcia.txt_laterChat]":
                        pass
            else:
                $ renpy.run(OpenURL("https://github.com/Luuminakamura/ddlciamonika/releases/latest"))
            jump ddlcia_settings
        "[ddlcia.txt_language]":
            menu:
                "[ddlcia.txt_en]":
                    $ ddlcia.choose("en")
                "[ddlcia.txt_pt]":
                    $ ddlcia.choose("pt-BR")
                "[ddlcia.txt_es]":
                    $ ddlcia.choose("es")
                "[ddlcia.txt_auto]":
                    $ ddlcia.choose("auto")
            jump ddlcia_conversa_livre
        "[ddlcia.txt_enable]" if not persistent._ddlcia_changes:
            $ persistent._ddlcia_changes = True
        "[ddlcia.txt_disable]" if persistent._ddlcia_changes:
            $ persistent._ddlcia_changes = False
        "[ddlcia.txt_edit]":
            $ ddlcia_new = ddlcia.edit(ddlcia_info)
            if ddlcia_new and ddlcia.run(ddlcia.control, ("config", ddlcia_new), 4):
                $ persistent._ddlcia_options = ddlcia_new
                m 1hua "[ddlcia.txt_saved]"
            else:
                m 1eka "[ddlcia.txt_unchanged]"
        "[ddlcia.txt_restore]":
            $ persistent._ddlcia_options = None
            $ persistent._ddlcia_consent = None
        "[ddlcia.txt_revoke]":
            $ persistent._ddlcia_consent = None
        "[ddlcia.txt_erase]":
            jump ddlcia_clear
        "[ddlcia.txt_back]":
            jump ddlcia_write
    jump ddlcia_conversa_livre

label ddlcia_clear:
    menu:
        "[ddlcia.txt_confirm]"
        "[ddlcia.txt_yes]":
            if ddlcia.run(ddlcia.control, ("apagar", None), 4):
                m 1eka "[ddlcia.txt_erased]"
            else:
                m 1eka "[ddlcia.txt_noerase]"
        "[ddlcia.txt_cancel]":
            pass
    jump ddlcia_write

label ddlcia_recall:
    $ ddlcia_records = ddlcia.run(ddlcia.memory, ("memoria", "", ddlcia_page), 4)
    if not ddlcia_records:
        m 1ekc "[ddlcia.txt_noread]"
        jump ddlcia_write
    python:
        for ddlcia_item in ddlcia_records["itens"]:
            renpy.say(None, ddlcia.safe(ddlcia_item))
        ddlcia_item = None
    if ddlcia_records["mais"]:
        menu:
            "[ddlcia.txt_more]":
                $ ddlcia_page += 4
                jump ddlcia_recall
            "[ddlcia.txt_back]":
                pass
    $ ddlcia_records = None
    jump ddlcia_write

screen ddlcia_panel():
    vbox:
        spacing 5
        textbutton ddlcia.tr("invites") action ToggleField(persistent, "_ddlcia_invites")
        textbutton ddlcia.tr("releasePage") action OpenURL("https://github.com/Luuminakamura/ddlciamonika/releases/latest")
        text ddlcia.tr("language")
        for code, key in (("en", "en"), ("pt-BR", "pt"), ("es", "es"), ("auto", "auto")):
            textbutton ddlcia.tr(key) action Function(ddlcia.choose, code) selected (ddlcia.lang() == code)
        text ddlcia.tr("mobileHelp")
        textbutton ddlcia.tr("unlink") action SetField(ddlcia, "pairing", "")
