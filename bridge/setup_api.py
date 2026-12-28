"""Assistente da ponte local."""
import tkinter as tk
from tkinter import ttk, messagebox
import re
if __package__:
    from .i18n import tr, select
else:
    from i18n import tr, select
import socket
import sys

if __package__:
    from . import server
else:
    import server


def settings(choice, key):
    provider = {"1": "gemini", "2": "openai-compat", "3": "grok", "4": "aionlabs", "5":"groq", "6":"openrouter"}[choice]
    key = key.strip().strip("\ufeff\u200b").strip()
    key = re.sub(r"^(?:(?:GROQ|OPENROUTER|XAI|OPENAI|GEMINI|GOOGLE|AIONLABS|AION_LABS)_API_KEY\s*=\s*|(?:Authorization:\s*)?Bearer\s+)", "", key, flags=re.I).strip()
    if len(key) >= 2 and key[0] in ("'", '"') and key[-1] == key[0]:
        key = key[1:-1].strip()
    if not key:
        raise ValueError(tr("blank"))
    if any(c.isspace() for c in key):
        raise ValueError(tr("spaces"))
    if not key.isascii() or not key.isprintable() or key.startswith(("http:", "https:")):
        raise ValueError(tr("invalid"))
    if len(key) > 4096:
        raise ValueError(tr("length"))
    return dict(provider=provider, api_key=key, quick=True, max_tokens=1536)


def dialog(root, path):
    root.title(tr("title"))
    root.resizable(False, False)
    box = ttk.Frame(root, padding=22)
    box.pack()
    provider = tk.StringVar(root, "1")
    secret = tk.StringVar(root)
    note = tk.StringVar(root, tr("waiting"))
    ttk.Label(box, text=tr("choose"), font=("Segoe UI", 12, "bold")).pack(anchor="w")
    row = ttk.Frame(box)
    row.pack(anchor="w", pady=10)
    for name, value in (("Gemini", "1"), ("OpenAI", "2"), ("Grok (xAI)", "3"), ("Aion Labs", "4"), ("Groq","5"), ("OpenRouter","6")):
        ttk.Radiobutton(row, text=name, variable=provider, value=value).pack(side="left", padx=5)
    ttk.Label(box, text=tr("key")).pack(anchor="w")
    row = ttk.Frame(box)
    row.pack(pady=5, fill="x")
    entry = ttk.Entry(row, textvariable=secret, show="•", width=42, exportselection=False)
    entry.pack(side="left", expand=True, fill="x")
    secret.trace_add("write", lambda *_: note.set(tr("count") % len(secret.get())))

    def paste():
        try:
            secret.set(root.clipboard_get().strip())
            entry.xview_moveto(1)
        except tk.TclError:
            note.set(tr("clipboard"))

    def submit(event=None):
        try:
            data = settings(provider.get(), secret.get())
            server.configure(data)
        except ValueError as exc:
            note.set(str(exc) or tr("check"))
            return
        if path.exists() and not messagebox.askyesno("Conversa Livre", tr("replace"), parent=root):
            return
        try:
            server.save(path, data)
        except OSError:
            note.set(tr("write"))
            return
        secret.set("")
        root.saved = True
        root.quit()

    ttk.Button(row, text=tr("paste"), command=paste).pack(side="left", padx=(8,0))
    ttk.Label(box, textvariable=note, wraplength=390).pack(anchor="w")
    ttk.Label(box, text=tr("notice")).pack(anchor="w", pady=14)
    ttk.Button(box, text=tr("start"), command=submit).pack(fill="x")
    def backup():
        try:
            data=settings(provider.get(),secret.get())
            if data["provider"] in server.reserve_keys(path) and not messagebox.askyesno(
                    tr("reserveSetup"),tr("reserveReplace"),parent=root):
                return
            server.store_reserve(path,data)
            secret.set("")
            note.set(tr("reserveInstructions"))
        except (ValueError,OSError):
            note.set(tr("check"))
    ttk.Button(box,text=tr("reserveSave"),command=backup).pack(fill="x")
    root.bind("<Return>", submit)
    root.protocol("WM_DELETE_WINDOW", root.quit)
    entry.focus_set()
    return entry, secret, submit


def main():
    root = tk.Tk()
    def render(lang):
        select(lang)
        for child in root.winfo_children():
            child.destroy()
        dialog(root, server.ROOT / "config.json")
        ttk.Button(root, text=tr("language"), command=lambda: render({"en":"pt-BR", "pt-BR":"es", "es":"en"}[lang])).pack(pady=6)
    render("es" if "es" in sys.argv else "pt-BR" if "pt-BR" in sys.argv else "en")
    root.mainloop()
    root.destroy()
    if not getattr(root, "saved", False):
        return
    print(tr("configured"))
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", 8765)) == 0:
            raise SystemExit(tr("busy"))
    server.main()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit(1)
    except OSError:
        raise SystemExit(tr("write"))


def attach():
    server.pc_attach()
