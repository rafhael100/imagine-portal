"""Dev only. Install a scoped extension of Social 2.4 and the R106 staff inbox."""
import fcntl, hashlib, os, sys, time, re, json, traceback
from pathlib import Path

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'social21'
OPS=Path('/var/lib/imagine-ops')
BACKUP=OPS/'valor25/api.before'
BASE24=OPS/'valor24/api.before'
PRIOR=HERE.parent/'social24'
LAST=HERE.parent/'social23'
BASE23=OPS/'valor23/api.before'
PREVIOUS=HERE.parent/'social22'
BASE22=OPS/'valor22/api.before'
ORIGINAL=OPS/'valor1/socialvalor.py'

def checked(path):
    assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
    return path

def sha(path):
    return hashlib.sha256(checked(path).read_bytes()).hexdigest()

def files(folder):
    checked(folder)
    for line in checked(folder/'SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ')
        assert Path(name).name==name and sha(folder/name)==h

def module(path):
    ns={'__name__':'social_dev','__file__':str(path)}
    exec(compile(path.read_text(),str(path),'exec'),ns)
    return ns

def ensure21(base,parts):
    # The matching runtime and UI must be installed. Do not reconstruct or export private data.
    expected=parts['flow']+'\nPAGE74=render2(PAGE74,'+repr(parts['js'])+','+repr(parts['css'])+')\n'
    token='\n'.join('    '+z for z in expected.splitlines()).encode()
    assert base.count(token)==1 and base.count(b'    enabledV2=True\n')==1,'Base Social divergente'
    assert b'def logout104(' in base and b"def api74(" in base

def load():
    assert sha(PREV/'SHA256SUMS')=='d5608c84bc78a6be6083ecc0b7d1b055952ea899c201ce27723555367f1aeec6'
    files(PREV)
    assert sha(PREVIOUS/'SHA256SUMS')=='f0bae4dcb464e70ba12deb9906921094caec6a38ff9b1cb37655a082fb278a50'
    files(PREVIOUS)
    assert sha(LAST/'SHA256SUMS')=='4d019b9b61a6a4104e4a840daa3935131db55e17b4a6a020a2d419a6089a9501'
    files(LAST)
    assert sha(PRIOR/'SHA256SUMS')=='f3f2931d02431a5ecdf5358702091ccc68c8df2431b81e74d0724d43047da71b'
    files(PRIOR)
    files(HERE)
    checked(OPS)
    assert sha(ORIGINAL)=='7022bcfd3bef97cbf85541ed7ac8a6a0cac6641b39f4752fdf67df7de33addbc'
    v1={'__name__':'valor1','__file__':str(ORIGINAL)}
    exec(ORIGINAL.read_text().rsplit("with (x.D/'lock').open",1)[0],v1)
    v1['gateV']()
    ns=dict(v1=v1,x=v1['x'],g=v1['g'],json=json,time=time,re=re)
    tests=(PREV/'deploy.py').read_text().split("with (x.D/'lock').open",1)[0]
    tests=tests.replace("    assert 'review21' in out", """    assert '_valor' not in out and 'timeline22' in out and set(out['channels24'])=={'linkedin','google'} and not any(x['canPublish'] for x in out['channels24'].values())
    assert 'data-social-release="2.5"' in g['PAGE74'] and 'function chat25()' in g['PAGE74']
    assert 'function imagineInbox(' in g['ADMIN79'] and 'data-avisos="R106"' in g['ADMIN79']
    assert 'centralNamespaceDev' in g
    central=g['centralNamespaceDev']
    assert type(central['social'](g,int(time.time())))==list
    assert not any('IMAGINE_CENTRAL_DEV' in s for s in [g['ADMIN79'],g['PAGE74']])
    assert 'review21' in out""")
    exec(tests,ns)
    return ns

def http25check(ns):
    ns['http2']()
    for prefix in ('portal','agents'):
        host=prefix+'-dev.imaginecomunica.com.br'
        base='https://'+host
        def query(path,*args):
            return ns['g']['cmd']('curl','-qsS','--http1.1','--noproxy','*','--max-time','10',
                 '--resolve',host+':443:127.0.0.1',base+path,*args,'-w','\n%{http_code}').rsplit(b'\n',1)
        html,status=query('/social/')
        assert status==b'200' and all(t in html for t in (b'data-social-release="2.5"',b'function trail22()',b'function exit22()',b'class="auth22"',b'function edit23(',b'function summary23(',b'function manage24(',b'function providerCard24('))
        assert b'function chat25()' in html and b'function sendThread25(' in html
        if prefix=='agents':
            panel,status=query('/imagine-admin/')
            assert status==b'200' and b'function imagineInbox(' in panel and b'im-avisos106' in panel
            denied,status=query('/imagine-admin/api','-H','Origin: '+base,'-H','Content-Type: application/json','--data',json.dumps(dict(act='manage49',op='centralAvisos',action='list')))
            assert b'"rows"' not in denied and (status in (b'401',b'403') or
                (status in (b'200',b'400',b'409') and json.loads(denied).get('error') in ('SESSAO','CONFIRMAR')))
        names=['plan22','shown22','begin24','request24','choose24','triage24']+(['exitProof22'] if prefix=='portal' else [])
        for name in names:
            body,status=query('/social/api','-H','Origin: '+base,'-H','Content-Type: application/json','--data',json.dumps(dict(op=name)))
            assert status==b'401' and b'"proof"' not in body
    print('HTTPS Social 2.5 e bloqueios anônimos OK',flush=True)

def install(mode,ns):
    x,g,gate=ns['x'],ns['g'],ns['v1']['gateV']
    gate()
    current=x.code.read_bytes()
    saved=checked(BACKUP).read_bytes() if BACKUP.exists() else None
    before=saved if saved is not None else current
    parts=module(PREV/'build21.py')['parts']()
    ensure21(before,parts)
    old=checked(BASE22).read_bytes()
    prior=checked(BASE23).read_bytes()
    assert prior==module(PREVIOUS/'patch.py')['assemble22'](old),'Esperado Social 2.2 verificado'
    previous=checked(BASE24).read_bytes()
    assert previous==module(LAST/'patch.py')['assemble23'](prior),'Esperado Social 2.3 verificado'
    assert before==module(PRIOR/'patch.py')['assemble24'](previous),'Esperado Social 2.4 verificado'
    after=module(HERE/'patch_admin.py')['patch'](module(HERE/'patch.py')['assemble25'](before))
    assert current in (before,after),'Atualização concorrente. Não sobrescrever.'
    def restore():
        gate()
        assert checked(BACKUP).read_bytes()==before
        if x.code.read_bytes()==after:
            g['new106'](x.code,before)
            x.ns['restart']()
            time.sleep(2)
        assert x.code.read_bytes()==before
        x.ns['health']()
        print('Versão anterior conferida')
    if mode=='back':
        if current==after:restore()
        return
    if current==after or mode=='verify':
        assert current==after and saved==before
        ns['test2'](after,False)
        http25check(ns)
        print('SOCIAL 2.5 VERIFICADO')
        return
    x.verify(after.decode())
    ns['test2'](after,False)
    ns['http2']()
    print('PLANO SOCIAL 2.5 OK',flush=True)
    if mode=='plan':return
    assert mode=='apply'
    BACKUP.parent.mkdir(mode=0o700,exist_ok=True)
    checked(BACKUP.parent)
    if saved is None:
        with BACKUP.open('xb') as stream:
            stream.write(before)
            stream.flush()
            os.fsync(stream.fileno())
    assert checked(BACKUP).read_bytes()==before
    gate()
    assert x.code.read_bytes()==before
    try:
        g['new106'](x.code,after)
        x.ns['restart']()
        time.sleep(2)
        http25check(ns)
        ns['test2'](after,False)
        assert x.code.read_bytes()==after
    except BaseException:
        restore()
        raise
    print('SOCIAL 2.5 ATIVO')

if __name__=='__main__':
    if not __debug__ or os.geteuid()!=0 or not sys.flags.isolated:
        raise RuntimeError('Requer Python isolado no Dev')
    os.umask(0o077)
    assert len(sys.argv)==2 and sys.argv[1] in ('plan','apply','verify','back')
    try:
        ns=load()
        with (ns['x'].D/'lock').open('a') as first,(OPS/'cliente52/qa/lock').open('a') as second:
            for handle in (first,second):
                fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
            install(sys.argv[1],ns)
    except Exception as err:
        print('Interrompido',type(err).__name__,[(p.name,p.lineno) for p in traceback.extract_tb(err.__traceback__)[-6:]])
        sys.exit(1)
