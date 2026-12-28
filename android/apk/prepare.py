from pathlib import Path
import subprocess, sys, zipfile, shutil
A = Path(__file__).resolve().parent
subprocess.run([sys.executable, str(A.parent / 'build.py')], check=True)
root = A / 'src/main'
for name in ['assets', 'python']:
    (root/name).mkdir(exist_ok=True)
with zipfile.ZipFile(A.parents[1]/'dist/ConversaLivre-Android-v0.3.3-termux.zip') as src, zipfile.ZipFile(root/'assets/Submod.zip','w',zipfile.ZIP_DEFLATED) as out:
    for item in src.namelist():
        data = src.read(item)
        if item.endswith('texts.json'):
            data = data.decode().replace('Termux • python ~/cl/mobile.py','Conversa Livre • Android').replace('Termux','Conversa Livre').encode()
        if item.startswith('CL033/termux/'):
            (root/'python'/Path(item).name).write_bytes(data)
        elif not item.endswith('README.md'):
            out.writestr(item[6:], data)
shutil.copyfile(A/'session.py', root/'python/session.py')
