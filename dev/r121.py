"""Dev. Testes e correção do motivo dos avisos de pausa, retomada e encerramento."""
from pathlib import Path
import os,sys,hashlib,subprocess,inspect,fcntl,traceback,time,re
def notices121(s,m):
    # A regra de acesso permanece idêntica. Só a mensagem e o registro distinguem as causas.
    import ast
    once=m['once']
    def fix(x):
        tree=ast.parse(x).body[0]
        assert hashlib.sha256(ast.dump(tree).encode()).hexdigest().startswith('df5225eeeb72a9badbba')
        x=once(x,'        if was!=denied:',"""        causes=r.setdefault('causes121',{})
        previous=causes.get(c['id'])
        if denied:
            causes[c['id']]='closed' if c.get('closed82') else 'manual' if c.get('paused82') else 'billing'
        else:
            causes.pop(c['id'],None)
        if was!=denied:""")
        x=once(x,"            title='Bloqueio por atraso' if denied else 'Liberação financeira'", """            if c.get('closed82'):event,title='encerrado','Contrato encerrado'
            elif c.get('paused82'):event,title='pausado','Pausa administrativa'
            elif denied:event,title='bloqueio','Bloqueio por atraso'
            elif previous=='manual':event,title='retomado','Retomada administrativa'
            elif previous is None and c.get('paused82') is False:event,title='retomado','Retomada do serviço'
            else:event,title='liberação','Liberação financeira'""")
        return once(x,"'bloqueio' if denied else 'liberação',c['id']","event,c['id']")
    s=m['change'](s,'refresh78',fix)
    s=once(s,'    configure119()\n',"""    configure119()
    MSGS78.update(pausado='Serviço pausado pela administração.',retomado='Serviço retomado.',encerrado='Contrato encerrado.')
""")
    return once(s,'data-review="120"\',1)','data-review="120" data-notices="121"\',1)')
def qa121(g):
    from types import FunctionType
    from itertools import product
    import copy
    assert 'data-notices="121"' in g['ADMIN79']
    original=g['refresh78']
    env=dict(original.__globals__,trace75=lambda *p,**k:None)
    fun=FunctionType(original.__code__,env)
    def case(seq,expected):
        c={'name':'Teste','id':'prova','p':'seo'}
        w={'contracts':[c],'bills':[]}
        for pause,close,due in seq:
            c.update(paused82=pause,closed82=close)
            env['compute78']=lambda *args:dict(state='bloqueado' if due else 'ok',amount=100 if due else 0)
            assert bool(fun(w,'2027-01-19').get(c['id']))==(pause or close or due)
            prior=copy.deepcopy(w)
            fun(w,'2027-01-19')
            assert w==prior
        actual=w['r78']['notices']
        assert [z['kind'] for z in actual]==expected
        assert all('atraso' not in z['text'].lower() for z in actual if z['kind'] in ('retomado','pausado','encerrado'))
    case([(1,0,0),(0,0,0),(0,1,0)],['pausado','retomado','encerrado'])
    case([(0,0,1),(0,0,0)],['bloqueio','liberação'])
    for p,r in product((False,True),repeat=2):
        case([(p,0,not p),(1,0,1),(not r,0,r),(0,0,0)],['pausado' if p else 'bloqueio','liberação' if r else 'retomado'])
    print('CHECK avisos, repeticao, atraso e pausa em ambas as ordens OK')
def execute121(mode):
    import runpy
    assert sys.flags.isolated and __debug__ and os.geteuid()==0 and mode in ('plan','apply','back','verify')
    os.umask(0o077)
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    path=cwd/'r118.py'
    assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='b3ee5cd79982f10d31382fdb11368c88924543a862d125455a6f5805a2090dca'
    m=runpy.run_path(str(path))
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    locks=[]
    for p in [cwd/'lock118',Path('/var/lib/imagine-ops/conta107/lock'),Path('/var/lib/imagine-ops/cliente52/qa/lock')]:
        fd=private(p).open('a')
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        locks.append(fd)
    code=private(Path('/opt/imagine-conta21/api.py'))
    ids=private(cwd/'perfil.txt').read_text().split()
    helper='\n'.join(inspect.getsource(m[k]) for k in ('check','once','idea'))
    source=m['source118'](private(cwd/'conta118.before').read_text(),ids,m['ROTATION'],m['SURFACES'],helper)
    graph=m['graph'](private(cwd/'graph118.before').read_text(),ids[0],m['RELAY'])
    assert graph.encode()==private(Path('/usr/local/lib/imagine-graph531.py')).read_bytes()
    previous=private(cwd/'r119.py')
    assert hashlib.sha256(previous.read_bytes()).hexdigest()=='8afc1051eb425f3db45c6e60343f32cfa896bf1cee492c3e3b771f439fba93ab'
    bundle=runpy.run_path(str(previous))
    source=bundle['build119'](source,m)
    last=private(cwd/'r120.py')
    assert hashlib.sha256(last.read_bytes()).hexdigest()=='a75dd6101e5ea0ade47f82817801e7af8b1d37d4add4314280d8dca62bf0150f'
    prior=runpy.run_path(str(last))
    qa120=prior['qa120']
    source=prior['build120'](source,m)
    candidate=notices121(source,m)
    qa119,synthetic,checkUnits=(bundle[k] for k in ('qa119','synthetic','checkUnits'))
    compile(candidate,'conta','exec')
    base=source.encode();new=candidate.encode()
    current=code.read_bytes()
    assert current in (base,new)
    print('CHECK base e alvo',*[hashlib.sha256(b).hexdigest()[:16] for b in [base,new]],flush=True)
    domain=private(cwd/'origens.txt').read_text().split()[0]
    assert re.fullmatch('[a-z0-9]+-dev[.][a-z0-9.]+',domain)
    host='admin-dev.'+domain.split('.',1)[1]
    def health(want):
        assert code.read_bytes()==want
        rpc('systemctl','is-active','--quiet','imagine-conta21.service')
        rpc('systemctl','is-active','--quiet','imagine-graph531.socket')
        for n in range(6):
            try:
                html=rpc('curl','-qfsS','--noproxy','*','--resolve',host+':443:127.0.0.1','--max-time','7','https://'+host+'/imagine-admin/')
                assert b'data-dev-patch="118"' in html and (b'data-notices="121"' in html)==(want==new)
                print('CHECK painel e servicos OK',flush=True)
                return
            except (subprocess.CalledProcessError,AssertionError):
                if n==5:raise
                time.sleep(2)
    health(current)
    if mode!='back':
        test="g={'__name__':'qa'}\nexec(compile("+repr(new)+",'conta','exec'),g)\n"+inspect.getsource(qa121)+inspect.getsource(qa120)+inspect.getsource(qa119)+inspect.getsource(synthetic)+"\nqa121(g)\nqa120(g)\nqa119(g)\nsynthetic(g)\n"
        m['run118local'](test)
    checkUnits()
    if mode=='verify':assert current==new
    backup=cwd/'conta121.before'
    if current==new or mode=='apply':
        if not backup.exists() and current==base:
            with backup.open('xb') as b:
                b.write(base);b.flush();os.fsync(b.fileno())
        assert private(backup).read_bytes()==base
        print('CHECK backup OK',flush=True)
    target=base if mode=='back' else new
    if mode in ('apply','back') and target!=current:
        def restart(want):
            rpc('systemctl','restart','imagine-conta21.service')
            time.sleep(3)
            health(want)
        try:
            write(code,current,target)
            restart(target)
        except BaseException:
            if code.read_bytes()==target:
                write(code,target,current)
                restart(current)
                print('CHECK restaurado')
            raise
    print('R121',mode,'OK')
if __name__=='__main__':
    try:execute121(sys.argv[1])
    except BaseException as e:
        print('REVER',type(e).__name__,str(e)[:72] if isinstance(e,RuntimeError) else '',[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('linha',e.lineno)
        sys.exit(1)
