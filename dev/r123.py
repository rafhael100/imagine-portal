"""R123 · Ações carregadas após o cabeçalho preservam a posição do retorno."""
from pathlib import Path
import os,sys,hashlib,subprocess,inspect,fcntl,traceback,time,re
def align123(source):
    old='body a[data-return122]{display:inline-flex;'
    assert source.count(old)==1
    return source.replace(old,'body a[data-return122]{order:-1;display:inline-flex;',1)
def qa123(g):
    for k in ('ADMIN79','HTML48','PAGE74','PAGE75','PAGE76','TEMPLATE25','agentView2612','PAGE80'):
        assert 'body a[data-return122]{order:-1;' in g[k]
    print('CHECK ordem do retorno OK')
def execute123(mode):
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
    old=private(cwd/'r121.py')
    assert hashlib.sha256(old.read_bytes()).hexdigest()=='4904d90590377ef35bfebd95ad1cf6aeb974d7783e852fe261b0616ab00f6602'
    actual=runpy.run_path(str(old))
    qa121=actual['qa121']
    source=actual['notices121'](source,m)
    nav=private(cwd/'r122.py')
    assert hashlib.sha256(nav.read_bytes()).hexdigest()=='659f00cad692efbbe66949c52401cccb72927e24df9fccd8c951d9e0e0a6046b'
    step=runpy.run_path(str(nav))
    qa122=step['qa122']
    source=step['apply122'](source,m)
    candidate=align123(source)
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
                assert b'data-dev-patch="118"' in html and (b'body a[data-return122]{order:-1;' in html)==(want==new)
                print('CHECK painel e servicos OK',flush=True)
                return
            except (subprocess.CalledProcessError,AssertionError):
                if n==5:raise
                time.sleep(2)
    health(current)
    if mode!='back':
        test="g={'__name__':'qa'}\nexec(compile("+repr(new)+",'conta','exec'),g)\n"+inspect.getsource(qa123)+inspect.getsource(qa122)+inspect.getsource(qa121)+inspect.getsource(qa120)+inspect.getsource(qa119)+inspect.getsource(synthetic)+"\nqa123(g)\nqa122(g)\nqa121(g)\nqa120(g)\nqa119(g)\nsynthetic(g)\n"
        m['run118local'](test)
    checkUnits()
    if mode=='verify':assert current==new
    backup=cwd/'conta123.before'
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
    print('R123',mode,'OK')
if __name__=='__main__':
    try:execute123(sys.argv[1])
    except BaseException as e:
        print('REVER',type(e).__name__,str(e)[:72] if isinstance(e,(RuntimeError,ValueError)) else '',[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('linha',e.lineno)
        sys.exit(1)
