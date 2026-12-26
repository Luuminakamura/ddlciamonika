import json,threading,http.client,mobile,server
from pathlib import Path
from unittest.mock import patch
mobile.HOME=Path.cwd()
with patch('builtins.input',return_value='0'):
    cfg,offline=mobile.choose()
with mobile.start(cfg,offline,0) as h:
    thread=threading.Thread(target=h.serve_forever,daemon=True);thread.start()
    def send(data,code=None):
        headers={'Content-Type':'application/json'}
        if code:headers['X-CL-Code']=code
        c=http.client.HTTPConnection(*h.server_address,timeout=7)
        c.request('POST','/chat',json.dumps(data),headers);r=c.getresponse();v=json.loads(r.read());c.close();return r.status,v
    pin=h.pin.decode()
    assert send({'acao':'config'})[0]==404
    assert send({'acao':'config'},pin)[1]['demo']
    for lang in ['pt-BR','en','es']:
        status,v=send({'mensagem':'Oi','idioma':lang},pin)
        assert status==200 and len(v['expressoes'])==3,v
    assert send({'acao':'apagar'},pin)[0]==200
    assert not (mobile.HOME/'demo.json').exists()
    h.shutdown();thread.join()
for choice in '12345':
    with patch('builtins.input',side_effect=[choice,'','',''] if choice=='5' else [choice,'','']), patch('sys.stdin.isatty',return_value=True),patch('getpass.getpass',return_value='mock'):
        cfg,offline=mobile.choose()
        assert cfg['cloud']==(choice!='5') and not offline
        assert not (mobile.HOME/'config.json').exists()
print('Android package smoke OK')
