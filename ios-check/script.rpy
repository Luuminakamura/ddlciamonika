# -*- coding: utf-8 -*-
define config.name = "CLTest"
define config.version = "0.2.0"

label start:
    "Conversa Livre · Offline · Ren'Py + Swift"
    menu:
        "Português":
            $ choice = 0
        "English":
            $ choice = 1
        "Español":
            $ choice = 2
    python:
        import clios.native as api
        def invoke(operation, **fields):
            return api.call(operation, lang=("pt-BR","en","es")[choice], pause=lambda t: renpy.pause(t, hard=True), **fields)
        path = invoke("root").get("path")
    if not path:
        "Ponte indisponível / Bridge unavailable / Puente no disponible"
        return
    $ count = api.visits(path)
    "Swift · OK · [count]"
    $ prompt = ("Teste local. Escreva algo.","Offline test. Type something.","Prueba local. Escribe algo.")[choice]
    $ received = bool(invoke("input",prompt=prompt,limit=500,draft="demo").get("text","").strip())
    if received:
        $ response = ("Recebi sua mensagem.","Message received.","Mensaje recibido.")[choice]
        "[response]"
    else:
        "Sem mensagem / No message / Sin mensaje"
    return
