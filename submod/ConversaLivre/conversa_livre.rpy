# -*- coding: utf-8 -*-
init -991 python in ddlcia:
    import store
    import json
    import os
    folder = os.path.join(store.config.gamedir, "Submods", "ConversaLivre")
    with open(os.path.join(folder, "texts.json"), "rb") as _catalog:
        texts = json.loads(_catalog.read().decode("utf-8"))

    del _catalog

    def lang():
        return getattr(store.persistent, "_ddlcia_language", None) or "en"

    def tr(key):
        return texts[key]["pt-BR" if lang() == "pt-BR" else "en"]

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

    def launch(setup):
        try:
            import subprocess
            exe = os.path.join(folder, "bridge", "ConversaLivre.exe")
            subprocess.Popen([exe, "--setup" if setup else "--run", lang()], cwd=folder)
        except Exception:
            store.renpy.notify(tr("launchError"))

    refresh()

init -990 python:
    store.mas_submod_utils.Submod(
        author="Luuminakamura",
        name="Conversa Livre",
        version="0.2.1",
        description=ddlcia.tr("desc"),
        settings_pane="ddlcia_panel"
    )

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="ddlcia_conversa_livre",
        category=["monika"],
        prompt=ddlcia.tr("talk"),
        aff_range=(mas_aff.UPSET, None),
        pool=True,
        unlocked=True
    ))

init 10 python in ddlcia:
    import store
    import httplib
    import json
    import time

    EVENT = "ddlcia_conversa_livre"
    PORT = 8765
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
            payload["idioma"] = lang()
        conn = httplib.HTTPConnection("127.0.0.1", PORT, timeout=3 if method == "GET" else 65)
        try:
            body = json.dumps(payload, ensure_ascii=True) if payload is not None else None
            conn.request(method, route, body, {"Content-Type": "application/json"})
            response = conn.getresponse()
            raw = response.read(16385)
            if len(raw) > 16384:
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

    def adjust(message, demo):
        import datetime
        p = store.persistent
        if demo or not p._ddlcia_changes:
            return
        today = datetime.date.today().isoformat()
        day, count = p._ddlcia_budget
        if day and today < day:
            return
        if today != day:
            count = 0
        if count >= 2:
            return
        text = message.lower().strip(" .!")
        if text in ("thank you", "thanks", "sorry", "thank you for listening", "obrigado", "obrigada", "desculpa", "obrigado por me ouvir", "obrigada por me ouvir"):
            func = store.mas_gainAffection
        elif text in ("i hate you", "te odeio", "eu te odeio", "você é inútil"):
            func = store.mas_loseAffection
        else:
            return
        p._ddlcia_budget = (today, count + 1)
        func(amount=0.1)

    def goodbye(text):
        import re
        return bool(re.match(ur"^(?:adeus|goodbye)(?:[ ,!….-]+(?:monika|mônica|monica))?[ .!…]*$", text.strip().lower()))

    def safe(text):
        return text.replace("{", "(").replace("}", ")").replace("[", "(").replace("]", ")")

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
        for index, paragraph in enumerate(text[:600].splitlines()):
            code = codes[index] if index < len(codes) else default
            if code not in CODES:
                code = "1eua"
            clean = safe(u" ".join(paragraph.split()))
            for part in textwrap.wrap(clean, width=165, break_on_hyphens=False):
                result.append((part, code))
        return result

    def send(message, consent, destination=None, game=None):
        try:
            data = request("POST", "/chat", dict(game or {}, **{
                "mensagem": message, "historico": [], "consentimento": consent, "destino": destination,
                "opcoes": store.persistent._ddlcia_options
            }))
            text = data["texto"]
            if not isinstance(text, basestring) or not text.strip():
                return None
            # Nunca interpretar marcação ou interpolação vinda do modelo.
            boxes = pages(text, data.get("expressoes"), data.get("expressao"))
            if boxes:
                return (boxes, not data.get("erro"))
        except Exception:
            return None

    def control(action, options):
        try:
            data = request("POST", "/chat", {"acao": action, "opcoes": options})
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
            value = store.mas_input(title, default=unicode(info[key]), length=limit,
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

default persistent._ddlcia_language = "en"
default persistent._ddlcia_intro = False
default persistent._ddlcia_notice = False
default persistent._ddlcia_changes = False
default persistent._ddlcia_budget = ("", 0)
default persistent._ddlcia_options = None
default persistent._ddlcia_consent = None

label ddlcia_conversa_livre:
    $ ddlcia.refresh()
    if not persistent._ddlcia_notice:
        "[ddlcia.txt_fanNotice]"
        $ persistent._ddlcia_notice = True
    if not persistent._ddlcia_intro:
        m 1eua "[ddlcia.txt_first]"
        m 1eka "[ddlcia.txt_first2]"
        $ persistent._ddlcia_intro = True
    if mas_isMoniDis(lower=True):
        m 1ekc "[ddlcia.txt_quiet]"
        return
    $ ddlcia_info = ddlcia.run(ddlcia.control, ("config", persistent._ddlcia_options), 4)
    if not ddlcia_info:
        m 1eka "[ddlcia.txt_offline]"
        return
    $ ddlcia_cloud = ddlcia_info["cloud"]
    $ ddlcia_dest = ddlcia_info["destino"]

label ddlcia_write:
    $ ddlcia_input = mas_input(ddlcia.tr("input"), length=500, screen_kwargs={"use_return_button": True}).strip()
    $ ddlcia_cmd = ddlcia_input.lower().split(None, 1)
    if ddlcia_cmd and ddlcia_cmd[0] in ("/memory", "/exit", "/reset", "/forget"):
        $ ddlcia_input = {"/memory":"/memoria", "/exit":"/sair", "/reset":"/apagar", "/forget":"/esquecer"}[ddlcia_cmd[0]] + ddlcia_input[len(ddlcia_cmd[0]):]
    $ ddlcia_cmd = None
    if not ddlcia_input or ddlcia_input.lower() == "/sair":
        return
    if ddlcia.goodbye(ddlcia_input):
        $ ddlcia_input = ""
        $ mas_setEventPause(None)
        jump bye_goodbye
    if ddlcia_input.lower() == "/config":
        jump ddlcia_settings

    if ddlcia_input.lower() == "/apagar":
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
    if mas_isMoniDis(lower=True):
        m 1ekc "[ddlcia.txt_stop]"
        return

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

    $ ddlcia.interrupted = False
    show screen ddlcia_interrupt
    m 1eua "[ddlcia.txt_think]{nw}"
    $ ddlcia_result = None
    if not ddlcia.interrupted:
        $ ddlcia_result = ddlcia.run(ddlcia.send, (ddlcia_input, ddlcia_cloud, ddlcia_dest, ddlcia.snapshot()), 67)
    if ddlcia_result and ddlcia_result[1] and not ddlcia.interrupted:
        $ ddlcia.adjust(ddlcia_input, ddlcia_info["demo"])
    $ ddlcia_input = ""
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
    $ ddlcia.interrupted = False
    jump ddlcia_write

screen ddlcia_interrupt():
    zorder 199
    key "K_F8" action Function(ddlcia.interrupt)
    textbutton ddlcia.tr("interrupt"):
        xalign 0.98
        yalign 0.04
        padding (16, 9)
        background "#432b48ed"
        hover_background "#873f69"
        text_color "#ffffff"
        text_size 22
        action Function(ddlcia.interrupt)

label ddlcia_settings:
    $ ddlcia_mode = ddlcia.tr("demo") if ddlcia_info["demo"] else ddlcia.tr("real")
    $ ddlcia_desc = ("%(provider)s | %(model)s | %(max_tokens)s tokens | %(language)s" % ddlcia_info).replace("{", "(").replace("}", ")")
    menu:
        "[ddlcia_mode] — [ddlcia_desc]"
        "[ddlcia.txt_language]":
            menu:
                "[ddlcia.txt_en]":
                    $ ddlcia.choose("en")
                "[ddlcia.txt_pt]":
                    $ ddlcia.choose("pt-BR")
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
        text ddlcia.tr("language")
        for code, key in (("en", "en"), ("pt-BR", "pt"), ("auto", "auto")):
            textbutton ddlcia.tr(key) action Function(ddlcia.choose, code) selected (ddlcia.lang() == code)
        textbutton ddlcia.tr("setup") action Function(ddlcia.launch, True)
        textbutton ddlcia.tr("launch") action Function(ddlcia.launch, False)
