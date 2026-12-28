"""Rode a partir da pasta do projeto. Apenas servidor loopback temporário, fetch simulado."""

import sys, json, re, datetime, contextlib
from pathlib import Path

root = Path.cwd()
sys.path[:0] = [str(root), str(root / "tests")]
from test_flows import Flow
from bridge import server as s, club as c


@contextlib.contextmanager
def local():
    f = Flow()
    f.setUp()
    try:
        yield f
    finally:
        f.doCleanups()


def record(f):
    return s.load_records(f.file)[s.identity(f.cfg)]


def show(n, desc, value):
    print(f"{n:02} | {desc} | {value}")


for base in ["submod", "android"]:
    src = Path(base + "/ConversaLivre/conversa_livre.rpy").read_text()
    labels = set(re.findall(r"^label (ddlcia_\w+)", src, re.M))
    jumps = set(re.findall(r"\b(?:call|jump) (ddlcia_\w+)", src))
    commands = set(re.findall(r'"(/[^" /]+)"', src)) - {"/chat"}
    wanted = set(
        "/config /perfil /memoria /esquecer /apagar /guardar /album /historico /regenerar /exportar /importar /desfazer /arquivo /ler /remover /estudo /quiz /jogos /historia /normal /extras /sair /diagnostico /economia /cartas /diario /encontros /ajuda".split()
    )
    show(
        1,
        base + " literais ausentes e saltos pendentes",
        (sorted(wanted - commands), sorted(jumps - labels)),
    )
    show(
        2,
        base + " comandos literais fora da ajuda",
        sorted(
            commands
            - set(
                re.findall(r"/[\wáéíóú]+", __import__("inspect").getsource(c.help_page))
            )
        ),
    )
with local() as f:
    for lang in ("pt-BR", "en", "es"):
        for op in [
            "home",
            "diag",
            "save",
            "mem",
            "letters",
            "diary",
            "notes",
            "dates",
            "poems",
            "help",
            "immersion",
        ] + ["cat:" + str(i) for i in range(12)]:
            status, d = f.post(
                acao="club", idioma=lang, values=dict(op=op, affection="NORMAL")
            )
            assert status == 200 and "buttons" in d and d["body"], (op, status)
    show(3, "23 páginas × 3 idiomas, chamadas ao provedor", f.fetch.call_count)
    show(
        4,
        "Criar carta sem histórico mantém página igual",
        f.op("letters") == f.op("compose:letters"),
    )
    f.op("toggle:journalOn")
    f.post(mensagem="Mensagem um")
    f.post(mensagem="Mensagem dois")
    count = f.fetch.call_count
    f.op("compose:letters")
    show(
        5,
        "carta e diário",
        [record(f)["club"][k][0]["body"] for k in ("letters", "diary")],
    )
    show(
        6,
        "criar carta duas vezes, página igual e chamadas adicionais",
        (f.op("letters") == f.op("compose:letters"), f.fetch.call_count - count),
    )
    f.op("begin:poem", "tema")
    show(7, "salvar poema vazio sem aviso", f.op("keep") == f.op("dates"))
    f.post(mensagem="versoAzul")
    f.op("keep")
    f.post(acao="esquecer", termo="versoAzul")
    show(
        8,
        "rascunho ainda contém termo esquecido",
        "versoAzul" in record(f)["club"]["draft"],
    )
    f.op("finish")
    f.op("begin:film", "filmeAzul")
    f.post(acao="esquecer", termo="filmeAzul")
    f.post(mensagem="hey")
    show(
        9,
        "tema esquecido reaparece no envio simulado",
        "filmeAzul" in f.fetch.call_args.args[0].data.decode(),
    )
with local() as f:
    f.op("toggle:follow")
    f.post(mensagem="Amanhã tenho uma prova de matemática", idioma="pt-BR")
    page = f.op("mem")
    show(
        10,
        "sugestão oferecida, sem compromisso gravado",
        (page["buttons"][0][1].startswith("approve:"), record(f)["club"].get("notes")),
    )
    f.op(page["buttons"][0][1])
    note = record(f)["club"]["notes"][0]
    f.op("drop:" + note["id"])
    show(
        11,
        "oferece de novo após excluir",
        f.op("mem")["buttons"][0][1].startswith("approve:"),
    )
    f.op("add:10", "Amanhã tenho uma prova de matemática")
    records = s.load_records(f.file)
    records[s.identity(f.cfg)]["club"]["notes"][0]["due"] = (
        datetime.date.today().isoformat()
    )
    s.save(f.file, records)
    count = f.fetch.call_count
    show(
        12,
        "chat normal com compromisso vencido",
        f.post(mensagem="Olá", idioma="pt-BR")[1],
    )
    show(
        13,
        "convite com o mesmo compromisso",
        f.post(mensagem="Olá", idioma="pt-BR", convite=True)[1],
    )
    show(
        14,
        "chamadas extras e marcação",
        (f.fetch.call_count - count, record(f)["club"]["notes"][0]["done"]),
    )
    f.op("block:4")
    f.post(mensagem="Eu gosto de jazz")
    show(
        15,
        "categoria gostos desativada, registro legado",
        [a["tipo"] for a in record(f).get("atos", [])],
    )
with local() as f:
    for style in ["pDefault", "pCalm", "pFun", "pPoem"]:
        f.post(acao="profile", values={"style": style})
        f.post(mensagem="Oi", idioma="pt-BR")
        s.select("pt-BR")
        prompt = json.loads(f.fetch.call_args.args[0].data)["messages"][0]["content"]
        show(
            16,
            style + " regras detectadas",
            [k for k in ("pCalm", "pFun", "pPoem") if s.tr(k + "Rule") in prompt],
        )
    for name, (label, prompt, rule) in c.ACTIVITIES.items():
        f.op("begin:" + name, "teste")
        f.post(mensagem="Oi", idioma="pt-BR")
        show(
            17,
            name + " instrucao enviada",
            c.t(rule)
            in json.loads(f.fetch.call_args.args[0].data)["messages"][0]["content"],
        )
        closing = f.op("finish")
        if any(a == "discard" for _, a, _ in closing["buttons"]):
            f.op("discard")  # confirmação exigida na segunda rodada
    f.op("limit", "1")
    show(
        18,
        "apagar e consultar consumo",
        (s.usage(f.http)["count"], f.post(acao="apagar")[0], s.usage(f.http)["count"]),
    )
with local() as f:
    f.op("toggle:faces")
    for text in ["Você é incrível", "Estou corada", "Estou surpresa", "Ha ha ha"]:
        data = dict(texto=text, expressao="1eua")
        c.enhance(data, {"faces": True}, "NORMAL")
        show(19, text, data["expressao"])
    for text in [
        '("text":"Oi")',
        'Olha: ["a"] é uma lista',
        '{"text":"exemplo"}',
        'Resposta: {"texto":"truncado',
        '{"lines":[{"text":"oi"},{"text":"ab',
    ]:
        show(20, text, s.display_answer(text))
    f.op("toggle:share")
    for n in range(6):
        f.op("add:4", "Jazz" + str(n))
    f.op("star:" + record(f)["club"]["notes"][-1]["id"])
    f.post(mensagem="oi")
    show(
        21,
        "sexta nota importante é enviada",
        b"Jazz5" in f.fetch.call_args.args[0].data,
    )
    f.op("toggle:journalOn")
    f.op("toggle:follow")
    raw = s.backup(f.http, f.cfg, "export")
    key = s.backup(f.http, f.cfg, "inspect", raw)
    s.backup(f.http, f.cfg, "restore", raw, key)
    show(
        22,
        "após restaurar, consentimentos",
        [record(f)["club"].get(k) for k in ("journalOn", "share", "follow")],
    )
with local() as f:
    for name in ["guess", "either"]:
        show(
            23,
            name,
            f.post(
                acao="extras",
                values={"play": name, "value": "50" if name == "guess" else "a"},
            )[0],
        )
    for mode in ("studyMode", "storyMode", "quizMode"):
        f.post(acao="extras", values={"activity": mode})
        f.post(mensagem="oi", idioma="pt-BR")
        s.select("pt-BR")
        show(
            24,
            mode,
            s.tr(mode + "Rule")
            in json.loads(f.fetch.call_args.args[0].data)["messages"][0]["content"],
        )
with local() as f:
    f.op("toggle:follow")
    f.op("add:10", "Amanhã tenho uma consulta médica")
    state = record(f)["club"]
    show(
        25,
        "retomada de compromisso manual sensível",
        c.followup(state, state["notes"][0]["due"]),
    )
    f.post(mensagem="Tenho medo de hospitais.")
    show(
        26, "frase sensível no histórico sem diário", "hospitais" in f.file.read_text()
    )
    f.op("begin:poem", "tema")
    f.post(mensagem="um verso")
    f.post(acao="extras", values={"activity": "freeChat"})
    show(27, "rascunho após /normal", record(f)["club"]["draft"])
    f.op("toggle:journalOn")
    f.post(mensagem="teste diário")
    f.op("erase:diary:0")
    f.post(mensagem="mais um teste")
    show(
        28,
        "diário recriado após eliminar página e continuar falando",
        len(record(f)["club"]["diary"]),
    )
    f.op("toggle:economy")
    f.op("context", "1")
    f.post(mensagem="teste economia")
    show(
        29,
        "contexto com uma mensagem, papéis",
        [t["role"] for t in json.loads(f.fetch.call_args.args[0].data)["messages"]],
    )
with local() as f:
    for i in range(2):
        f.post(mensagem="dia")
    f.op("begin:coffee", "bebida")
    f.post(mensagem="café juntos")
    f.op("finish")
    f.post(mensagem="mude de assunto")
    show(
        30,
        "após fim, regra de café removida e fala anterior ainda no histórico",
        (
            "imaginary coffee"
            not in json.loads(f.fetch.call_args.args[0].data)["messages"][0]["content"],
            "café juntos" in str(json.loads(f.fetch.call_args.args[0].data)),
        ),
    )
    show(
        31,
        "relatório efetivamente criado",
        f.op("report")["body"].endswith(".json")
        and f.file.with_name("ConversaLivre-diagnostic.json").exists(),
    )
for base in ["submod", "android"]:
    import zipfile, io

    path = Path(base + "/ConversaLivre")
    if base == "android":
        apk = zipfile.ZipFile(next((root / "dist").glob("*.apk")))
        z = zipfile.ZipFile(io.BytesIO(apk.read("assets/Submod.zip")))
    else:
        z = zipfile.ZipFile(root / "dist/ConversaLivre-v0.3.3.zip")
    for name in ("conversa_livre.rpy", "texts.json"):
        show(
            32,
            base + " " + name + " igual à referência",
            z.read("game/Submods/ConversaLivre/" + name) == (path / name).read_bytes(),
        )
with local() as f:
    f.op("add:4", "gosto de piano")
    f.op("add:4", "não gosto mais de piano")
    show(33, "preferências conflitantes coexistem", len(record(f)["club"]["notes"]))
    f.op("toggle:journalOn")
    f.post(mensagem="Começo do dia")
    f.op("begin:stars", "constelações")
    f.post(mensagem="Noite de estrelas")
    show(
        34,
        "diário contém o encontro posterior",
        any(
            word in str(record(f)["club"]["diary"]).lower()
            for word in ("estrelas", "stars", "estrellas")
        ),
    )
    f.op("finish")
    for k in ("studyMode", "storyMode", "quizMode"):
        f.post(acao="extras", values={"activity": k})
        f.op("begin:coffee", "café")
        assert record(f)["activity"] == "freeChat"
        f.op("finish")
    show(35, "modo ao terminar encontro após outro modo", record(f)["activity"])
with local() as f:
    f.op("begin:poem", "estudo")
    f.post(mensagem="verso de teste")
    f.op("keep")
    f.op("erase:poems:0")
    show(36, "poema excluído, rascunho continua", bool(record(f)["club"]["draft"]))
    f.op("keep")
    show(37, "salvar de novo recria poema apagado", len(record(f)["club"]["poems"]))
    f.op("finish")
    f.op("toggle:follow")
    f.op("add:10", "Amanhã tenho uma prova")
    f.op("add:10", "Amanhã tenho uma entrevista")
    state = record(f)["club"]
    day = state["notes"][0]["due"]
    show(
        38,
        "duas oportunidades no mesmo dia",
        [bool(c.followup(state, day)) for _ in range(2)],
    )
with local() as f:
    day = datetime.date.today().isoformat()
    rows = [
        dict(
            date=day,
            title="Título de carta para testar lista extensa",
            body="texto",
            favorite=False,
        )
        for _ in range(850)
    ]
    s.save(f.file, {s.identity(f.cfg): {"club": {"letters": rows}}})
    d = f.op("letters")
    show(
        39,
        "bytes de resposta para 850 cartas sintéticas, teto dos clientes 65536",
        len(json.dumps(d, ensure_ascii=False).encode()),
    )
for base in ["submod", "android"]:
    src = Path(base + "/ConversaLivre/conversa_livre.rpy").read_text()
    show(
        40,
        base + " teto encontrado",
        "read(65537)" in src and "len(raw) > 65536" in src,
    )
