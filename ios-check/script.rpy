# -*- coding: utf-8 -*-
define config.name = "CLTest"
define config.version = "0.3.0"
init -999 python:
    config.screen_width = 1280
    config.screen_height = 720
    config.save_directory = None
    gui.interface_font = "DejaVuSans.ttf"
    gui.default_font = "DejaVuSans.ttf"
    gui.text_font = "DejaVuSans.ttf"

screen cl_panel(note, options):
    modal True
    add Solid("#fee3ee")
    frame:
        align (0.5,0.5)
        xysize (922,552)
        background Solid("#fffafd")
        padding (36,28)
        viewport:
            draggable True
            mousewheel True
            scrollbars "vertical"
            vbox:
                spacing 14
                text "Conversa Livre" size 47 color "#a52058" bold True
                text "ALPHA 3   /   OFFLINE   /   SEM MAS · NO MAS · SIN MAS" size 23 color "#8a5567"
                text note size 30 color "#56203c" xmaximum 776
                for title, action_id in options:
                    textbutton title action Return(action_id) xsize 786 yminimum 96 padding (22,18) background Solid("#ffd6e7") hover_background Solid("#f9aacb") text_size 32 text_color "#802249"

label main_menu:
    return

label start:
    python:
        import os
        import clios.native as api
        def invoke(operation, **fields):
            return api.call(operation, lang=("pt-BR","en","es")[cl_language], pause=lambda t: renpy.pause(t, hard=True), **fields)
        cl_language = 0
        cl_root = invoke("root").get("path")
        cl_count = api.visits(cl_root) if cl_root else 0
        if cl_root:
            with open(os.path.join(cl_root, "ready"), "wb") as cl_out:
                cl_out.write(b"ok")
            del cl_out
label cl_locale:
    call screen cl_panel("Idioma · Language · Idioma", [("Português",0),("English",1),("Español",2)])
    $ cl_language = _return
    $ primary = ("Testar teclado","Test keyboard","Probar teclado")[cl_language]
    $ prompt = ("Escreva uma saudação","Type a greeting","Escribe un saludo")[cl_language]
    $ change = ("Trocar idioma","Change language","Cambiar idioma")[cl_language]
    $ note = ("Simulação local. Aberturas","Local simulation. Launches","Simulación local. Aperturas")[cl_language] + " · " + str(cl_count)
    if not cl_root:
        $ note = ("Ponte indisponível","Bridge unavailable","Puente no disponible")[cl_language]
label cl_loop:
    call screen cl_panel(note, [(primary,1),(change,2)])
    if _return == 2:
        jump cl_locale
    $ answer = invoke("input",prompt=prompt,limit=500,draft="demo")
    if answer.get("text","").strip():
        $ note = ("Recebi sua mensagem. Ela não foi salva.","I received your message. It was not saved.","Recibí tu mensaje. No se guardó.")[cl_language]
    else:
        $ note = ("Sem mensagem","No message","Sin mensaje")[cl_language]
    $ answer = None
    jump cl_loop
