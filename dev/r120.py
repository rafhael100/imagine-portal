"""Dev. Testes e correção do controle de edição da seleção de licenças."""
from pathlib import Path
import os,sys,hashlib,subprocess,inspect,fcntl,traceback,time,re
def build120(s,m):
    patch=m['once']
    s=patch(s,"form.querySelector('[type=submit]').disabled=over;","form.querySelector('button.primary').disabled=over;")
    s=patch(s,"    if extra:info.append(str(extra)+' adicionais a '+value82(29000)+' cada')","""    if extra==1:info.append('1 agente adicional por '+value82(29000))
    elif extra>1:info.append(str(extra)+' agentes adicionais a '+value82(29000)+' cada')""")
    s=patch(s,"    configure119()\n","""    configure119()
    ADMIN79=ADMIN79.replace('data-catalog="119"','data-catalog="119" data-review="120"',1)
    JS81=JS81.replace("'Revisar pedido com '+n+' serviços'","'Revisar pedido com '+n+(n===1?' serviço':' serviços')")
""")
    return s
def qa120(g):
    assert 'data-review="120"' in g['ADMIN79']
    h=g['PAGE80']
    assert "form.querySelector('button.primary').disabled=over" in h
    assert "form.querySelector('[type=submit]').disabled=over" not in h
    assert '<button class="primary">' in h
    a=g['cart80'](dict(agents=['equipe',1,[0,4,0,0]],social='Essencial',seo='growth'),10,'2026-12-27')
    assert a['monthly']==265800 and a['first']==199038 and a['fixed']==79000
    assert '1 agente adicional por' in a['items'][0]['detail']
    b=g['cart80'](dict(agents=['equipe',0,[0,3,0,0]],social='Essencial',seo='growth'),10,'2026-12-27')
    assert b['monthly']==236800 and b['fixed']==79000
    print('CHECK revisao 4/3 licencas, totais e edicao OK')
def execute120(mode):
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
    candidate=build120(source,m)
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
                assert b'data-dev-patch="118"' in html and (b'data-review="120"' in html)==(want==new)
                print('CHECK painel e servicos OK',flush=True)
                return
            except (subprocess.CalledProcessError,AssertionError):
                if n==5:raise
                time.sleep(2)
    health(current)
    if mode!='back':
        test="g={'__name__':'qa'}\nexec(compile("+repr(new)+",'conta','exec'),g)\n"+inspect.getsource(qa120)+inspect.getsource(qa119)+inspect.getsource(synthetic)+"\nqa120(g)\nqa119(g)\nsynthetic(g)\n"
        m['run118local'](test)
    checkUnits()
    if mode=='verify':assert current==new
    backup=cwd/'conta120.before'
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
    print('R120',mode,'OK')
if __name__=='__main__':
    try:execute120(sys.argv[1])
    except BaseException as e:
        print('REVER',type(e).__name__,str(e)[:72] if isinstance(e,RuntimeError) else '',[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('linha',e.lineno)
        sys.exit(1)
