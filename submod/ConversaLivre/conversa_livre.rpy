# -*- coding: utf-8 -*-
init -991 python in ddlcia:
    import store
    import json
    import os
    folder = os.path.join(store.config.gamedir, "Submods", "ConversaLivre")
    with open(os.path.join(folder, "texts.json"), "rb") as _catalog:
        texts = json.loads(_catalog.read().decode("utf-8"))

    del _catalog

    DEFAULT_LANG = "en"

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

    def launch(setup):
        try:
            import subprocess
            exe = os.path.join(folder, "bridge", "ConversaLivre.exe")
            subprocess.Popen([exe, "--attach" if setup == "file" else "--setup" if setup else "--run", lang()], cwd=folder)
        except Exception:
            store.renpy.notify(tr("launchError"))

    refresh()

init -990 python:
    store.mas_submod_utils.Submod(
        author="Luuminakamura",
        name="Conversa Livre",
        version="0.3.3",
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
    import httplib
    import json
    import time

    EVENT = "ddlcia_conversa_livre"
    PORT = 8765
    CODES = ('1eua', '1hua', '1eka', '1hksdlb', '1wud', '1ekc', '1hub', '1eub', '1ekbsa', '1rksdla', '1tuu', '1esc', '1euc', '1dkc', '1dka', '1sua', '1wua')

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
            conn.request(method, route, body, {"Content-Type": "application/json"})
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

    session_start = time.time()

    def snapshot():
        p = store.persistent
        facts = [tr("ctxPlayer") % player_name(), tr("sessionMins") % int(max(0, time.time() - session_start) / 60)]
        for key, read in (
            ("visits", lambda: store.mas_getTotalSessions()),
            ("mins", lambda: store.mas_getTotalPlaytime().total_seconds() / 60),
            ("seen", lambda: sum(1 for ev in store.evhand.event_database.values() if getattr(ev, "shown_count", 0))),
            ("sorry", lambda: sum((p._mas_apology_reason_use_db or {}).values())),
            ("roses", lambda: p._date_last_given_roses),
            ("reloads", lambda: p.monika_reload)):
            try:
                fact = read()
                if fact:
                    facts.append(tr(key) % fact)
            except (AttributeError, KeyError, TypeError, ValueError):
                pass
        if getattr(p, "_mas_acs_enable_promisering", False):
            facts.append(tr("ring"))
        import datetime
        metrics = {}
        try:
            metrics["mas_visit"] = max(0, store.mas_getAbsenceLength().days)
            cutoff = datetime.datetime.now() - datetime.timedelta(days=7)
            metrics["mas_games"] = sum(1 for ev in store.mas_games.game_db.values() if getattr(ev,"last_seen",None) and ev.last_seen >= cutoff)
        except (AttributeError, KeyError, TypeError, ValueError):
            pass
        return dict(metrics, **{"estado": STATES[store.mas_curr_affection - 1],
                "afeto": float(store._mas_getAffection()), "contexto": "; ".join(facts)[:400]})

    def plain(text):
        import unicodedata
        if not isinstance(text, basestring):
            return u""
        if isinstance(text, str):
            text = text.decode("utf-8", "ignore")
        return u" ".join(unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode("ascii").split())

    def player_name():
        name = getattr(store, "player", None) or getattr(store.persistent, "playername", None)
        if isinstance(name, str):
            name = name.decode("utf-8", "ignore")
        if not isinstance(name, basestring) or not name.strip():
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
        return bool(re.match(ur"^(?:adeus|goodbye|adi[oó]s)(?:[ ,!….-]+(?:monika|mônica|monica))?[ .!…]*$", text.strip().lower()))

    def safe(text):
        return text.replace("{", "(").replace("}", ")").replace("[", "(").replace("]", ")")

    def fill_name(text):
        import re
        return re.sub(
            ur"(?i)[\(\[\{<]\s*(?:player(?:'s)?\s*(?:name)?|play|playername|jogador(?:a)?|nome\s+do\s+jogador|your\s+name|name)\s*[\)\]\}>]",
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
            if any(ch in paragraph for ch in ("[", "{")):
                clean = paragraph.replace("{", "{{")
            for part in textwrap.wrap(clean, width=165, break_on_hyphens=False):
                face = code
                if result and result[-1][1] == code:
                    face = {'1hua':'1eub','1eub':'1hua','1hub':'1hua','1ekc':'1dkc',
                            '1dkc':'1ekc','1esc':'1ekc','1ekbsa':'1rksdla','1tuu':'1hua',
                            '1hksdlb':'1rksdla','1rksdla':'1eka','1eka':'1eua',
                            '1wud':'1euc','1euc':'1eua'}.get(code,'1euc' if part.endswith('?') else '1eka')
                result.append((part, face))
        return result

    pending = None
    small_pause = False
    limit_notice = None

    def send(message, consent, destination=None, game=None, retry=None, approval=None):
        global pending, small_pause, limit_notice
        limit_notice = None
        small_pause = False
        try:
            payload = dict(game or {}, **{
                "acao": "retry" if retry else "chat", "confirm": bool(retry), "token": retry,
                "anexo": attachment, "convite": inviting, "mensagem": message, "historico": [], "consentimento": consent, "destino": destination,
                "opcoes": store.persistent._ddlcia_options
            })
            if approval:
                payload = pending
                pending = None
                payload["reserveConsent"] = {"allow":True,"token":approval["token"],"dest":approval["dest"]}
            data = request("POST", "/chat", payload)
            if data and data.get("offer") and not approval:
                pending = payload
                return ([], False, False, data["offer"])
            limit_notice = data.get("notice")
            small_pause = bool(data.get("pause"))
            text = data["texto"]
            if not isinstance(text, basestring) or not text.strip():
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

    def control(action, options, editing=False):
        try:
            data = request("POST", "/chat", {"acao": action, "opcoes": options, "idioma": ui_lang(), "editar": editing})
            if data and (data.get("ok") or "destino" in data or "vision" in data):
                return data
        except Exception:
            pass
        return None

    def probe(info):
        try:
            result = request("POST", "/chat", {
                "acao": "probe", "opcoes": store.persistent._ddlcia_options,
                "idioma": ui_lang(), "consentimento": True, "destino": info["destino"],
                "revision": info["revision"], "model": info["model"]
            })
            return result.get("result") if result else None
        except Exception:
            return None

    def resized(info, length):
        values = dict((key, info[key]) for key in ("provider", "base_url", "model", "max_tokens", "revision"))
        values.update(language=lang(), length=length, paid_choice=info.get("paid_choice",False))
        return values

    commands = {"/diagnostico":"diag","/diagnostics":"diag",u"/diagnóstico":"diag","/economia":"save","/economy":"save","/ahorro":"save","/central":"home","/hub":"home","/centro":"home"}

    commands.update({"/letters":"letters","/cartas":"letters","/diary":"diary","/diario":"diary",u"/diário":"diary","/memories":"mem","/recuerdos":"mem","/lembrancas":"mem"})

    commands.update({"/ajuda":"help","/help":"help","/ayuda":"help","/encontros":"dates","/dates":"dates","/encuentros":"dates"})

    def club_call(op, value):
        paths = ("texts.json", "conversa_livre.rpy", "ui/panel.png", "ui/button.png", "ui/button_hover.png", "ui/field.png")
        return local("club", {"op":op, "input":value, "version":"0.3.3",
            "affection":STATES[store.mas_curr_affection - 1], "assets":all(os.path.isfile(os.path.join(folder, name)) for name in paths)})

    def local(action, values=None):
        try:
            payload = {"acao":action, "opcoes":store.persistent._ddlcia_options, "idioma":ui_lang()}
            if values is not None:
                payload["values"] = values
            return request("POST","/chat",payload)
        except Exception:
            return None

    def dates():
        found = {}
        for key, attr, fmt in (("birthday","_mas_player_bday","%m-%d"),("since","_mas_anni_start","%Y-%m-%d")):
            value = getattr(store.persistent, attr, None)
            if hasattr(value,"strftime"):
                found[key] = value.strftime(fmt)
        return found

    def profile_input(key, old):
        title = {"nickname":"nickLabel","likes":"likesLabel","birthday":"birthLabel","since":"sinceLabel"}[key]
        return store.mas_input(tr(title), default=old, length={"nickname":40,"likes":160,"birthday":5,"since":10}[key], screen_kwargs={"use_return_button":True}).strip()

    def book(action, index=0, token=None, confirm=False):
        try:
            return request("POST", "/chat", {"acao":action, "opcoes":store.persistent._ddlcia_options,
                "index":index, "token":token, "confirm":confirm, "idioma":ui_lang()})
        except Exception:
            return None

    def read_entry(item):
        import textwrap
        store.renpy.say(None, item["date"] or tr("bookUnknown"))
        for title, field in ((tr("bookMe"), "question"), (u"Monika", "answer")):
            if item[field]:
                clean = safe(u" ".join(item[field].split()))
                for part in textwrap.wrap(clean, width=155, break_on_hyphens=False):
                    store.renpy.say(None, title + u" — " + part)

    def edit(info):
        values = {"language": lang(), "revision": info.get("revision"), "length": info.get("length","medium")}
        for key, title, limit in (
            ("provider", tr("provider"), 32),
            ("base_url", tr("base_url"), 250),
            ("model", tr("model"), 120),
            ("max_tokens", tr("max_tokens"), 4),

        ):
            if key in ("base_url","model") and values["provider"] != info["provider"] and values["provider"] in ("groq","openrouter"):
                info = dict(info)
                info["base_url"], info["model"] = ("https://api.groq.com/openai/v1", "openai/gpt-oss-120b") if values["provider"]=="groq" else ("https://openrouter.ai/api/v1", "openrouter/free")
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
default persistent._ddlcia_invites = False
default persistent._ddlcia_next_invite = 0
default persistent._ddlcia_intro = False
default persistent._ddlcia_notice = False
default persistent._ddlcia_changes = True
default persistent._ddlcia_points_ready = False
default persistent._ddlcia_budget = ("", 0)
default persistent._ddlcia_options = None
default persistent._ddlcia_consent = None

label ddlcia_invite:
    $ ddlcia_retry_token = None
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
        $ persistent._ddlcia_changes = True
        $ persistent._ddlcia_points_ready = True
    if not persistent._ddlcia_notice:
        "[ddlcia.txt_fanNotice]"
        $ persistent._ddlcia_notice = True
    if not persistent._ddlcia_intro:
        m 1eua "[ddlcia.txt_first]"
        m 1eka "[ddlcia.txt_first2]"
        $ persistent._ddlcia_intro = True
    $ ddlcia_info = ddlcia.run(ddlcia.control, ("config", persistent._ddlcia_options), 4)
    if not ddlcia_info:
        m 1eka "[ddlcia.txt_offline]"
        return
    $ ddlcia_note = ddlcia.run(ddlcia.club_call, ("visit", ""), 4)
    if ddlcia_note and ddlcia_note.get("body"):
        $ ddlcia_note = ddlcia.safe(ddlcia_note["body"])
        "[ddlcia_note]"
    $ ddlcia_note = None
    $ ddlcia_cloud = ddlcia_info["cloud"]
    $ ddlcia_dest = ddlcia_info["destino"]
    if ddlcia_info.get("model_issue"):
        $ ddlcia_problem = ddlcia.tr("err_" + ddlcia_info["model_issue"])
        "[ddlcia_problem]"
    elif ddlcia_info["provider"] == "openrouter" and ddlcia_info["model"] == "openrouter/free":
        "[ddlcia.txt_freeNotice]"

    $ ddlcia_special = ddlcia.run(ddlcia.local, ("occasion",ddlcia.dates()), 6)
    if ddlcia_special:
        python:
            for ddlcia_greeting in ddlcia_special.get("lines",[]):
                renpy.say(m, ddlcia.safe(ddlcia_greeting))
        $ ddlcia_special = None

label ddlcia_write:
    $ ddlcia_retry_token = ddlcia_book_result = None
    $ ddlcia_input = mas_input(ddlcia.tr("input"), length=500, screen="ddlcia_input").strip()
    if ddlcia_input.lower() in ddlcia.commands:
        $ ddlcia_action = ddlcia.commands[ddlcia_input.lower()]
        jump ddlcia_center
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
        $ ddlcia.run(ddlcia.control, ("descartar", persistent._ddlcia_options), 4)
        $ ddlcia.launch("file")
        m 1eua "[ddlcia.txt_fileHelp]"
        jump ddlcia_write
    if ddlcia_input.lower() in ("/ler", "/read"):
        $ ddlcia_doc = ddlcia.run(ddlcia.control, ("anexo", persistent._ddlcia_options), 4)
        $ ddlcia.attachment = ""
        if ddlcia_doc and ddlcia_doc.get("vision") is False:
            "[ddlcia.txt_err_vision]"
        elif ddlcia_doc and ddlcia_doc.get("id"):
            menu:
                "[ddlcia.txt_activeDoc]"
                "[ddlcia.txt_yes]":
                    $ ddlcia.attachment = ddlcia_doc["id"]
                "[ddlcia.txt_cancel]":
                    $ ddlcia.run(ddlcia.control, ("descartar", persistent._ddlcia_options), 4)
        else:
            m 1eka "[ddlcia.txt_err_anexo]"
        jump ddlcia_write
    if ddlcia_input.lower() in ("/remover", "/detach"):
        $ ddlcia.attachment = ""
        $ ddlcia.run(ddlcia.control, ("descartar", persistent._ddlcia_options), 4)
        m 1eua "[ddlcia.txt_detached]"
        jump ddlcia_write
    if ddlcia_input.lower() in ("/desfazer", "/undo", "/deshacer"):
        jump ddlcia_undo_import
    if ddlcia_input.lower() in ("/extras", "/jogos", "/games", "/juegos"):
        jump ddlcia_extras
    if ddlcia_input.lower() in ("/normal","/study","/estudo","/estudio","/quiz","/story","/historia"):
        $ ddlcia_newmode = {"/normal":"freeChat","/quiz":"quizMode","/story":"storyMode","/historia":"storyMode"}.get(ddlcia_input.lower(),"studyMode")
        jump ddlcia_mode_set
    if ddlcia_input.lower() in ("/perfil","/profile"):
        jump ddlcia_profile_open
    if ddlcia_input.lower() in ("/guardar", "/save"):
        jump ddlcia_save_moment
    if ddlcia_input.lower() in ("/album", "/álbum"):
        jump ddlcia_album
    if ddlcia_input.lower() in ("/historico", "/histórico", "/history", "/historial"):
        jump ddlcia_history
    if ddlcia_input.lower() in ("/regenerar", "/retry", "/regenerate"):
        jump ddlcia_retry_ask
    if ddlcia_input.lower() in ("/exportar", "/export"):
        jump ddlcia_export
    if ddlcia_input.lower() in ("/importar", "/import"):
        jump ddlcia_import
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

label ddlcia_check_consent:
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
        $ ddlcia_result = ddlcia.run(ddlcia.send, (ddlcia_input, ddlcia_cloud, ddlcia_dest, ddlcia.snapshot(), ddlcia_retry_token), 67)
    if ddlcia_result and len(ddlcia_result) == 4 and not ddlcia.interrupted:
        hide screen ddlcia_interrupt
        $ ddlcia_offer = ddlcia_result[3]
        $ ddlcia_other = ddlcia.safe(ddlcia_offer["url"] + " / " + ddlcia_offer["model"])
        menu:
            "[ddlcia.txt_reserveAsk] [ddlcia_other]"
            "[ddlcia.txt_yes]":
                show screen ddlcia_interrupt
                $ ddlcia_result = ddlcia.run(ddlcia.send, ("", True, None, None, None, ddlcia_offer), 67)
            "[ddlcia.txt_cancel]":
                $ ddlcia.pending = ddlcia_result = ddlcia_offer = None
                jump ddlcia_write
        $ ddlcia_offer = None
    $ ddlcia.pending = None
    if ddlcia.limit_notice and not ddlcia.interrupted:
        $ renpy.notify(ddlcia.safe(ddlcia.limit_notice))
    if not ddlcia_retry_token and not ddlcia.inviting and ddlcia_result and ddlcia_result[1] and not ddlcia.interrupted:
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
        elif ddlcia_code == "1dka":
            m 1dka "[ddlcia_line]"
        elif ddlcia_code == "1wua":
            m 1wua "[ddlcia_line]"
        elif ddlcia_code == "1sua":
            m 1sua "[ddlcia_line]"
        elif ddlcia_code == "1dkc":
            m 1dkc "[ddlcia_line]"
        $ ddlcia_index += 1
        if ddlcia.small_pause and ddlcia_index < len(ddlcia_result[0]) and not ddlcia.interrupted and ddlcia_code in ("1ekc", "1ekbsa", "1rksdla", "1dkc"):
            $ renpy.pause(0.18)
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
    key "K_F8" action Function(ddlcia.interrupt)

screen ddlcia_input(prompt):
    modal True
    zorder 150
    $ ddlcia_name = ddlcia.player_name()

    add Solid("#160a12d2")

    frame:
        style "ddlcia_panel"
        xalign 0.5
        yalign 0.54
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
    xsize 192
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
    $ ddlcia_length = ddlcia.tr("size" + ddlcia_info.get("length", "medium").capitalize())
    $ ddlcia_desc = ("%(provider)s | %(model)s | %(max_tokens)s tokens | %(language)s" % ddlcia_info).replace("{", "(").replace("}", ")")
    menu:
        "[ddlcia_mode] — [ddlcia_desc] — [ddlcia_length]"
        "[ddlcia.txt_clubBtn]":
            $ ddlcia_action = "home"
            jump ddlcia_center
        "[ddlcia.txt_extrasBtn]":
            jump ddlcia_extras
        "[ddlcia.txt_profileBtn]":
            jump ddlcia_profile_open
        "[ddlcia.txt_book]":
            jump ddlcia_book
        "[ddlcia.txt_testBtn]":
            menu:
                "[ddlcia.txt_testAsk]"
                "[ddlcia.txt_yes]":
                    $ ddlcia_result = ddlcia.run(ddlcia.probe, (ddlcia_info,), 22) or ddlcia.txt_testFail
                    "[ddlcia_result]"
                "[ddlcia.txt_cancel]":
                    pass
            jump ddlcia_settings
        "[ddlcia.txt_replySize]":
            menu:
                "[ddlcia.txt_sizeShort]":
                    $ ddlcia_size = "short"
                "[ddlcia.txt_sizeMedium]":
                    $ ddlcia_size = "medium"
                "[ddlcia.txt_sizeLong]":
                    $ ddlcia_size = "long"
                "[ddlcia.txt_cancel]":
                    jump ddlcia_settings
            $ ddlcia_new = ddlcia.resized(ddlcia_info, ddlcia_size)
            $ ddlcia_checked = ddlcia.run(ddlcia.control, ("config", ddlcia_new, True), 4)
            if ddlcia_checked:
                $ persistent._ddlcia_options = ddlcia_new
                $ ddlcia_info = ddlcia_checked
                m 1hua "[ddlcia.txt_saved]"
            else:
                m 1eka "[ddlcia.txt_unchanged]"
            jump ddlcia_settings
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
            if ddlcia_new and ddlcia_new["provider"] == "openrouter" and ddlcia_new["model"] == "openai/gpt-4o-mini":
                menu:
                    "[ddlcia.txt_paidAsk]"
                    "[ddlcia.txt_yes]":
                        $ ddlcia_new["paid_choice"] = True
                    "[ddlcia.txt_cancel]":
                        jump ddlcia_settings
            if ddlcia_new and ddlcia.run(ddlcia.control, ("config", ddlcia_new, True), 4):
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
        textbutton ddlcia.tr("setup") action Function(ddlcia.launch, True)
        textbutton ddlcia.tr("launch") action Function(ddlcia.launch, False)


label ddlcia_book:
    menu:
        "[ddlcia.txt_bookSave]":
            jump ddlcia_save_moment
        "[ddlcia.txt_bookAlbum]":
            jump ddlcia_album
        "[ddlcia.txt_bookHistory]":
            jump ddlcia_history
        "[ddlcia.txt_bookRetry]":
            jump ddlcia_retry_ask
        "[ddlcia.txt_bookOut]":
            jump ddlcia_export
        "[ddlcia.txt_undoBtn]":
            jump ddlcia_undo_import
        "[ddlcia.txt_bookIn]":
            jump ddlcia_import
        "[ddlcia.txt_back]":
            jump ddlcia_write

label ddlcia_save_moment:
    $ ddlcia_book_result = ddlcia.run(ddlcia.book, ("guardar",), 10)
    if ddlcia_book_result and ddlcia_book_result.get("ok"):
        "[ddlcia.txt_bookSaved]"
    elif ddlcia_book_result:
        "[ddlcia.txt_bookEmpty]"
    else:
        "[ddlcia.txt_bookFail]"
    jump ddlcia_write

label ddlcia_album:
    $ ddlcia_collection = "album"
    $ ddlcia_pos = 0
    jump ddlcia_browse_book

label ddlcia_history:
    $ ddlcia_collection = "history"
    $ ddlcia_pos = 0
    jump ddlcia_browse_book

label ddlcia_browse_book:
    $ ddlcia_book_result = ddlcia.run(ddlcia.book, (ddlcia_collection, ddlcia_pos), 10)
    if not ddlcia_book_result:
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    if not ddlcia_book_result.get("ok"):
        "[ddlcia.txt_bookEmpty]"
        jump ddlcia_write
    $ ddlcia.read_entry(ddlcia_book_result["entry"])
    menu:
        "[ddlcia.txt_bookOlder]" if ddlcia_book_result["more"]:
            $ ddlcia_pos += 1
            jump ddlcia_browse_book
        "[ddlcia.txt_bookNewer]" if ddlcia_pos > 0:
            $ ddlcia_pos -= 1
            jump ddlcia_browse_book
        "[ddlcia.txt_bookDelete]" if ddlcia_collection == "album":
            menu:
                "[ddlcia.txt_bookConfirm]"
                "[ddlcia.txt_yes]":
                    $ ddlcia_removed = ddlcia.run(ddlcia.book, ("remove", ddlcia_pos, ddlcia_book_result["token"], True), 10)
                    if ddlcia_removed and ddlcia_removed.get("ok"):
                        "[ddlcia.txt_bookDone]"
                        $ ddlcia_pos = max(0, ddlcia_pos - 1)
                    else:
                        "[ddlcia.txt_bookFail]"
                    if ddlcia_book_result["total"] <= 1:
                        jump ddlcia_write
                "[ddlcia.txt_cancel]":
                    pass
            jump ddlcia_browse_book
        "[ddlcia.txt_back]":
            jump ddlcia_write

label ddlcia_retry_ask:
    $ ddlcia_book_result = ddlcia.run(ddlcia.book, ("retryInfo",), 10)
    if ddlcia.attachment or not ddlcia_book_result or not ddlcia_book_result.get("ok"):
        "[ddlcia.txt_bookEmpty]"
        jump ddlcia_write
    menu:
        "[ddlcia.txt_bookAgain]"
        "[ddlcia.txt_yes]":
            $ ddlcia_retry_token = ddlcia_book_result["token"]
            jump ddlcia_check_consent
        "[ddlcia.txt_cancel]":
            jump ddlcia_write

label ddlcia_export:
    $ ddlcia_export_info = ddlcia.run(ddlcia.book, ("exportInfo",), 20)
    if not ddlcia_export_info or not ddlcia_export_info.get("ok"):
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    $ ddlcia_export_ask = ddlcia.txt_replaceBackup if ddlcia_export_info["exists"] else ddlcia.txt_bookOutAsk
    menu:
        "[ddlcia_export_ask]"
        "[ddlcia.txt_yes]":
            $ ddlcia_book_result = ddlcia.run(ddlcia.book, ("export", 0, ddlcia_export_info["token"], True), 20)
            if ddlcia_book_result and ddlcia_book_result.get("ok"):
                "[ddlcia.txt_bookDone]"
            else:
                "[ddlcia.txt_bookFail]"
        "[ddlcia.txt_cancel]":
            pass
    jump ddlcia_write

label ddlcia_import:
    "[ddlcia.txt_bookPath]"
    $ ddlcia_book_result = ddlcia.run(ddlcia.book, ("inspect",), 20)
    if not ddlcia_book_result or not ddlcia_book_result.get("token"):
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    menu:
        "[ddlcia.txt_bookInAsk]"
        "[ddlcia.txt_yes]":
            $ ddlcia_book_result = ddlcia.run(ddlcia.book, ("restore", 0, ddlcia_book_result["token"], True), 20)
            if ddlcia_book_result and ddlcia_book_result.get("ok"):
                $ ddlcia.attachment = ""
                "[ddlcia.txt_bookDone]"
            else:
                "[ddlcia.txt_bookFail]"
        "[ddlcia.txt_cancel]":
            pass
    jump ddlcia_write


label ddlcia_undo_import:
    $ ddlcia_book_result = ddlcia.run(ddlcia.book, ("undoInfo",), 20)
    if not ddlcia_book_result:
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    if not ddlcia_book_result.get("ok"):
        "[ddlcia.txt_noUndo]"
        jump ddlcia_write
    menu:
        "[ddlcia.txt_undoAsk]"
        "[ddlcia.txt_yes]":
            $ ddlcia_book_result = ddlcia.run(ddlcia.book, ("undo", 0, ddlcia_book_result["token"], True), 20)
            if ddlcia_book_result and ddlcia_book_result.get("ok"):
                $ ddlcia.attachment = ""
                "[ddlcia.txt_bookDone]"
            else:
                "[ddlcia.txt_bookFail]"
        "[ddlcia.txt_cancel]":
            pass
    jump ddlcia_write

screen ddlcia_profile_screen(values):
    modal True
    zorder 155
    add Solid("#190e17cc")
    frame:
        style "ddlcia_panel"
        xalign 0.5
        yalign 0.5
        xsize 960
        padding (40, 34)
        vbox:
            spacing 15
            text ddlcia.tr("profileBtn") size 34 color "#542337"
            text ddlcia.tr("pHint") size 19 color "#63384a"
            for key, title in (("nickname","nickLabel"),("likes","likesLabel"),("birthday","birthLabel"),("since","sinceLabel")):
                hbox:
                    spacing 12
                    text ddlcia.tr(title) size 20 color "#542337" xsize 290
                    textbutton (ddlcia.safe(values.get(key,"")) or ddlcia.tr("pNone")) action Return((key,"edit")) xsize 435 text_size 19 text_color "#68284a" text_hover_color "#c33772"
                    textbutton ddlcia.tr("pClear") action Return((key,"clear")) text_size 19 text_color "#973059"
            text ddlcia.tr("toneLabel") size 22 color "#542337"
            hbox:
                spacing 16
                for tone in ("pDefault","pFun","pCalm","pPoem"):
                    textbutton ddlcia.tr(tone) action Return(("style",tone)) selected (tone==values["style"]) text_size 20 text_color "#63384a" text_selected_color "#c33772"
            textbutton ddlcia.tr("back") action Return(None) style "ddlcia_button" xalign 1.0

label ddlcia_profile_open:
    $ ddlcia_profile_data = ddlcia.run(ddlcia.local, ("profile",), 8)
    if not ddlcia_profile_data:
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    $ ddlcia_field_values = ddlcia_profile_data["values"]
    $ ddlcia_profile_edit = renpy.call_screen("ddlcia_profile_screen", values=ddlcia_field_values)
    if not ddlcia_profile_edit:
        $ ddlcia_field_values = ddlcia_profile_data = None
        jump ddlcia_write
    $ ddlcia_field_key, ddlcia_field_op = ddlcia_profile_edit
    if ddlcia_field_op == "edit":
        $ ddlcia_field_new = ddlcia.profile_input(ddlcia_field_key, ddlcia_field_values.get(ddlcia_field_key,""))
        if not ddlcia_field_new or ddlcia_field_new.lower() in ("/exit","/sair","/salir"):
            jump ddlcia_profile_open
    else:
        $ ddlcia_field_new = "" if ddlcia_field_op == "clear" else ddlcia_field_op
    if not ddlcia.run(ddlcia.local, ("profile", {ddlcia_field_key:ddlcia_field_new}), 8):
        "[ddlcia.txt_pBad]"
    $ ddlcia_field_new = None
    jump ddlcia_profile_open

label ddlcia_extras:
    $ ddlcia_stats = ddlcia.run(ddlcia.local, ("extras",), 6)
    if not ddlcia_stats:
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    $ ddlcia_today = ddlcia.tr("usageToday") % ddlcia_stats["count"]
    $ ddlcia_activity = ddlcia.tr(ddlcia_stats["activity"])
    $ ddlcia_spare = ddlcia_stats["reserve"] if ddlcia_stats["reserve"] != "off" else ddlcia.txt_off
    menu:
        "[ddlcia_today] · [ddlcia_activity]"
        "[ddlcia.txt_studyMode]":
            $ ddlcia_newmode = "studyMode"
            jump ddlcia_mode_set
        "[ddlcia.txt_quizMode]":
            $ ddlcia_newmode = "quizMode"
            jump ddlcia_mode_set
        "[ddlcia.txt_storyMode]":
            $ ddlcia_newmode = "storyMode"
            jump ddlcia_mode_set
        "[ddlcia.txt_freeChat]":
            $ ddlcia_newmode = "freeChat"
            jump ddlcia_mode_set
        "[ddlcia.txt_guessGame]":
            jump ddlcia_guess
        "[ddlcia.txt_eitherGame]":
            $ ddlcia_option = ""
            jump ddlcia_pairs
        "[ddlcia.txt_reserveBtn] · [ddlcia_spare]":
            "[ddlcia.txt_reserveHelp]"
            $ ddlcia_newspare = renpy.display_menu([(ddlcia.txt_off,"off")] + [(x,x) for x in ("ollama","groq","openrouter","gemini","openai-compat","grok","aionlabs") if x != ddlcia_info["provider"]] + [(ddlcia.txt_cancel,None)])
            if ddlcia_newspare:
                if not ddlcia.run(ddlcia.local, ("extras", {"reserve":ddlcia_newspare}), 6):
                    "[ddlcia.txt_bookFail]"
            jump ddlcia_extras
        "[ddlcia.txt_back]":
            jump ddlcia_write

label ddlcia_mode_set:
    if ddlcia_newmode != "freeChat" and ddlcia_info["demo"]:
        "[ddlcia.txt_testDemo]"
        jump ddlcia_write
    $ ddlcia_change = ddlcia.run(ddlcia.local, ("extras", {"activity":ddlcia_newmode}), 6)
    if ddlcia_change and ddlcia_change.get("draft"):
        $ ddlcia_action = "finish"
        jump ddlcia_center
    if not ddlcia_change:
        "[ddlcia.txt_bookFail]"
    elif ddlcia_newmode == "freeChat":
        "[ddlcia.txt_freeChat]"
    else:
        "[ddlcia.txt_modeHint]"
    jump ddlcia_write

label ddlcia_guess:
    $ ddlcia_guess_value = mas_input(ddlcia.txt_guessAsk, length=3).strip()
    if not ddlcia_guess_value:
        jump ddlcia_write
    if not ddlcia_guess_value.isdigit():
        jump ddlcia_guess
    $ ddlcia_round = ddlcia.run(ddlcia.local, ("extras", {"play":"guess","value":ddlcia_guess_value}), 6)
    if not ddlcia_round:
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    $ ddlcia_feedback = ddlcia_round["reply"]
    m 1hua "[ddlcia_feedback]"
    if not ddlcia_round.get("done"):
        jump ddlcia_guess
    jump ddlcia_write

label ddlcia_pairs:
    $ ddlcia_round = ddlcia.run(ddlcia.local, ("extras", {"play":"either","value":ddlcia_option}), 6)
    if not ddlcia_round:
        "[ddlcia.txt_bookFail]"
        jump ddlcia_write
    $ ddlcia_left, ddlcia_right = ddlcia_round["question"].split(" / ")
    menu:
        "[ddlcia.txt_eitherGame]"
        "[ddlcia_left]":
            $ ddlcia_option = "a"
        "[ddlcia_right]":
            $ ddlcia_option = "b"
        "[ddlcia.txt_back]":
            jump ddlcia_write
    $ ddlcia_feedback = ddlcia.tr("mine") % (ddlcia_left if ddlcia_round["choice"]=="a" else ddlcia_right)
    m 1hua "[ddlcia_feedback]"
    jump ddlcia_pairs

screen ddlcia_center_screen(page):
    modal True
    zorder 155
    if page.get("activity") == "stars" and renpy.loadable("mod_assets/location/spaceroom/spaceroom-n.png"):
        add "mod_assets/location/spaceroom/spaceroom-n.png"
    add Solid("#160a12d2")
    frame:
        style "ddlcia_panel"
        align (0.5, 0.5)
        xsize 970
        ysize 600
        padding (42, 34)
        vbox:
            spacing 12
            viewport:
                xsize 875
                ysize 455
                draggable True
                mousewheel True
                scrollbars "vertical"
                vbox:
                    spacing 9
                    if page.get("paper"):
                        frame:
                            background Solid("#fff4dc")
                            padding (32, 26)
                            text ddlcia.safe(page["body"]) color "#62394a" size 24 xmaximum 740 line_spacing 6
                    else:
                        text ddlcia.safe(page["body"]) color "#532442" size 23 xmaximum 815
                    for item in page["buttons"]:
                        textbutton ddlcia.safe(item[0]) action Return(item) text_size 24 text_color "#832552" text_hover_color "#cd4380" xmaximum 820
            hbox:
                spacing 45
                textbutton ddlcia.tr("clubBtn") action Return(["","home",""])
                textbutton ddlcia.tr("clubBack") action Return(None)

label ddlcia_center:
    $ ddlcia_value = ""
label ddlcia_center_load:
    $ ddlcia_page = ddlcia.run(ddlcia.club_call, (ddlcia_action, ddlcia_value), 70 if ddlcia_action.startswith("generate:") else 6)
    $ ddlcia_value = ""
    if not ddlcia_page or "buttons" not in ddlcia_page:
        "[ddlcia.txt_checkBridge]"
        jump ddlcia_write
    $ ddlcia_item = renpy.call_screen("ddlcia_center_screen", page=ddlcia_page)
    $ ddlcia_page = None
    if not ddlcia_item:
        jump ddlcia_write
    $ ddlcia_action = ddlcia_item[1]
    if ddlcia_action == "close":
        jump ddlcia_write
    if ddlcia_item[2]:
        $ ddlcia_value = mas_input(ddlcia.safe(ddlcia_item[2]), length=300, screen="ddlcia_input").strip()
        if not ddlcia_value:
            jump ddlcia_write
    jump ddlcia_center_load
