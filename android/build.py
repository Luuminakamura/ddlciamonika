from pathlib import Path
import re,sys,subprocess,tempfile,zipfile,hashlib,textwrap
A=Path(__file__).resolve().parent
R=A.parent
sys.path.insert(0,str(R))
from build_release import check
out=R/'dist/ConversaLivre-Android-v0.3.3-termux.zip'
out.parent.mkdir(exist_ok=True)
base='game/Submods/ConversaLivre/'
files={'README.md':(A/'README.md').read_bytes(),'LICENSE':(R/'LICENSE').read_bytes(),'termux/mobile.py':(A/'mobile.py').read_bytes()}
for n in ['conversa_livre.rpy','texts.json','ui/button.png','ui/button_hover.png','ui/field.png','ui/panel.png']:
    files[base+n]=(A/'ConversaLivre'/n).read_bytes()
files['termux/texts.json']=files[base+'texts.json']
for n in ['i18n','server','demo','relationship','club']:
    s=(R/'bridge'/(n+'.py')).read_text('utf8')
    if n=='i18n':s=re.sub('^CATALOG = .*$', 'CATALOG = ROOT / "texts.json"',s,flags=re.M)
    files['termux/'+n+'.py']=s.encode()
for block in re.split(r'^init .*python(?: in ddlcia)?:\n',files[base+'conversa_livre.rpy'].decode(),flags=re.M)[1:]:
    compile(textwrap.dedent(re.split(r'^\S',block,1,flags=re.M)[0]),'mobile.rpy','exec')
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/out.name
    with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in files.items():
            check(n,b)
            z.writestr('CL033/'+n,b)
    with zipfile.ZipFile(f) as z:
        assert not z.testzip()
        z.extractall(tmp)
    subprocess.run([sys.executable,'-B','-c',(A/'smoke.py').read_text('utf8')],cwd=Path(tmp)/'CL033/termux',check=True)
    out.write_bytes(f.read_bytes())
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
