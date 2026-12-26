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
    provider = {"1": "gemini", "2": "openai-compat", "3": "grok", "4": "aionlabs"}[choice]
    key = key.strip().strip("\ufeff\u200b").strip()
    key = re.sub(r"^(?:(?:XAI|OPENAI|GEMINI|GOOGLE|AIONLABS|AION_LABS)_API_KEY\s*=\s*|(?:Authorization:\s*)?Bearer\s+)", "", key, flags=re.I).strip()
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
    for name, value in (("Gemini", "1"), ("OpenAI", "2"), ("Grok (xAI)", "3"), ("Aion Labs", "4")):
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
    import http.client, json
    from tkinter import filedialog, scrolledtext
    select('es' if 'es' in sys.argv else 'pt-BR' if 'pt-BR' in sys.argv else 'en')
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(parent=root, filetypes=[(tr('fileBtn'), '*.txt *.md *.csv *.json')])
    if not path:
        root.destroy()
        return
    name = server.Path(path).name
    try:
        with open(path, 'rb') as stream:
            text = server.validate_document(name, stream.read(12289))
    except (OSError, ValueError):
        messagebox.showerror(tr('fileBtn'), tr('fileBad'), parent=root)
        root.destroy()
        return
    root.title(name)
    root.deiconify()
    tk.Label(root,text=tr('preview'),wraplength=540).pack(pady=10)
    box = scrolledtext.ScrolledText(root, width=70,height=18,wrap='word')
    box.insert('1.0', text)
    box.configure(state='disabled')
    box.pack()
    def confirm():
        conn = http.client.HTTPConnection('127.0.0.1',8765,timeout=4)
        try:
            payload = json.dumps(dict(acao='stage',name=name,text=text),ensure_ascii=False).encode()
            conn.request('POST','/chat',payload,{'Content-Type':'application/json'})
            if conn.getresponse().status != 200:
                raise ValueError()
            messagebox.showinfo(tr('fileBtn'),tr('staged'),parent=root)
            root.destroy()
        except (OSError, http.client.HTTPException, ValueError):
            messagebox.showerror(tr('fileBtn'),tr('offline'),parent=root)
        finally:
            conn.close()
    ttk.Button(root,text=tr('fileBtn'),command=confirm).pack(pady=10)
    root.mainloop()
