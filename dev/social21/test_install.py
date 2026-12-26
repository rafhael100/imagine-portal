"""Ensaio de instalação em diretório temporário, com sistema de serviços e HTTP simulados."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
import sys,os,hashlib,time,json,re
from patch import assemble2
from build21 import parts
pV2=parts()
exec(Path(__file__).with_name("deploy.py").read_text().split("with (x.D/'lock')")[0])
with TemporaryDirectory() as tmp:
    D=Path(tmp)
    D=D/'valor21'
    D.mkdir()
    original=D.parent/'v1.py'
    integrate=lambda b:b+b'\n# vitrine isolada\n'
    startup=b'    if not PROD56:\n        init74();init75()\n'
    api=Path('../valor/qa/candidate.py').read_bytes()+b'\nif False:\n'+startup
    body=b"<?php\n if($op==='admin48.notices106'){exit;}\n"
    for candidate in (api.replace(startup,b'        init74()\n'),api+startup,api+b'        timerV2()\n'):
        try:assemble2(candidate,body,pV2,True)
        except ValueError:pass
        else:raise AssertionError('Inicialização ausente ou duplicada')
    (D.parent/'api.before').write_bytes(api)
    (D.parent/'social838.before').write_bytes(api)
    (D/'api.py.before').write_bytes(api)
    (D/'adapter.before').write_bytes(body)
    (D/'titular.json').write_text(json.dumps(['12345678-1234-4aaa-a123-00000000000'+str(i) for i in range(6)]))
    x=NS(code=D/'api.py',php=D/'adapter.php',ns={'restart':lambda:None,'health':lambda:None},verify=lambda text:compile(text,'mock','exec'),phpcheck=lambda t:None)
    api=integrate(api)
    x.code.write_bytes(api);x.php.write_bytes(body)
    g=dict(patch106=lambda a,b,p:(a,b),parts={},safe106=lambda p:p,new106=lambda f,b:f.write_bytes(b))
    v1=dict(gateV=lambda:None,prev=D/'dummy',valPatch=lambda b,p:b,partsV={})
    test2=lambda a,b:None
    probeBridge21=lambda b:None
    real=time.sleep;time.sleep=lambda _:None
    for active in [False,True]:
        old,new=versions2(active)
        assert new[0].count(startup+b'        timerV2()\n')==1
        assert ((b'pipelineV2' in new[1])==active)
        release2('plan',active)
        def http2():raise ConnectionError()
        try:release2('apply',active)
        except ConnectionError:pass
        else:raise AssertionError()
        assert (x.code.read_bytes(),x.php.read_bytes())==old
        def http2():assert (x.code.read_bytes(),x.php.read_bytes())==new
        release2('apply',active)
        release2('verify',active)
        release2('back',active)
        assert (x.code.read_bytes(),x.php.read_bytes())==old
    time.sleep=real
    x.code.write_bytes(api+b'# altered')
    try:release2('apply',True)
    except AssertionError:pass
    else:raise AssertionError('revisão divergente')
    print('OK • instalação simulada, dois modos, restauração automática e divergência')
