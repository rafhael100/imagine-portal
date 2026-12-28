"""Dev | Validar credenciais locais de serviço dinâmico mesmo sem o módulo NSS."""
from pathlib import Path
import hashlib,inspect,os,runpy,sys,textwrap,traceback,json,re,datetime

def worker144(pid,uid):
    import os
    from pathlib import Path
    folder=Path('/run/systemd/dynamic-uid')
    name='imagine-ads-dev'
    if folder.resolve()!=folder or folder.stat().st_uid!=0 or folder.stat().st_mode&0o022:raise PermissionError()
    for source,target in [(name,str(uid)),(str(uid),name)]:
        link=folder/('direct:'+source)
        if link.lstat().st_uid!=0 or os.readlink(link)!=target:raise PermissionError()
    proc=Path('/proc')/str(pid)
    if not any(row=='0::/system.slice/'+name+'.service' for row in (proc/'cgroup').read_text().splitlines()):raise PermissionError()
    return True

def patch144(s,pic):
    old="if pid<1 or uid<=0 or uid!=pwd.getpwnam(expected).pw_uid:raise PermissionError()"
    assert s.count(old)==1 and s.count('    def peer143(')==1
    new="""if pid<1 or uid<=0 or expected!='imagine-ads-dev':raise PermissionError()
        worker144(pid,uid)"""
    return s.replace('    def peer143(',textwrap.indent(inspect.getsource(worker144),'    ')+'\n    def peer143(').replace(old,new)

def check144(g):
    import os
    assert not g['PROD56'] and g['ENV56']=='dev'
    try:g['worker144'](os.getpid(),os.geteuid())
    except OSError:pass
    else:raise AssertionError()
    print('CHECK processo diferente recusado')


if __name__=='__main__':
    try:
        assert sys.flags.isolated and __debug__ and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
        p=Path.cwd()/'r130.py'
        assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
        assert hashlib.sha256(p.read_bytes()).hexdigest()=='5ca2067c0595109db489fa2ea6fc28a0b2f9abbf0e7256087089648257dd91e7'
        v=runpy.run_path(str(p))
        def approved(n,digests):
            p=Path.cwd()/('r'+str(n)+'.py')
            assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
            assert hashlib.sha256(p.read_bytes()).hexdigest() in digests
            return runpy.run_path(str(p))
        a=approved(126,{'b9e72736262c3fc40b979fa802f0ea8850111466407ec0efe2bf866c35ac08d4'})
        b=approved(127,{'b1dd9748a7906b3749f2cf0471f345a7a6a407c06b53e6940658cc593aee171e','e5106c91f1138eb8c57e485957b913de3c19bc9787d3db19b9220dcccb0d6228'})
        c=approved(129,{'aa0243d8e8055a36dfcd409432f8322488c583612b0eb7c13daa167ed6d2939c'})
        def prior(s,p):return c['patch129'](b['patch127'](a['patch126'](s,p),p),p)
        def prior130(s,p):return v['patch130'](prior(s,p),p)
        d=approved(132,{'575965a875ecda26a21ed37b9e07685a378399316f83cd21a87f239ea1ffbe03'})
        def prior132(s,p):return d['patch132'](prior130(s,p),p)
        h=approved(135,{'cc5397b52a87b84f10b8f4498371f34ebb41cf3c25f5162297ee7881d334af4c'})
        def prior135(s,p):return h['patch135'](prior132(s,p),p)
        os.umask(0o077)
        proof=Path.cwd()/'dates137.json'
        historic=approved(137,{'d5f112de6efea0cd6a06f333bd2121f73299e62bd9f0e87efc27be987b9972fe'})
        evidence=json.loads(historic['trusted137'](proof).read_bytes())
        assert len(evidence)==2 and all(re.fullmatch('[0-9a-f]{32}',k) and datetime.date.fromisoformat(t).isoformat()==t for k,t in evidence.items())
        historic['patch137'].__globals__['evidence']=evidence
        prev=approved(138,{'d0ff14306445eeb40360924a780cebd5f0dcd28ec7b204f5a2a63121a30b4ef2'})
        prev['patch138'].__globals__['historic']=historic
        def prior138(s,p):return prev['patch138'](prior135(s,p),p)
        current=approved(139,{'b61c505bd8028cd62c5e370ec300bfc00529877cb42e58617430f4af5bcf1ccf'})
        def prior139(s,p):return current['patch139'](prior138(s,p),p)
        r140=approved(140,{'8befcd94c06be89806d4836a3dcd9f135095e2f7f2ebb1633bb04ae2868da171'})
        def prior140(s,p):return r140['patch140'](prior139(s,p),p)
        r141=approved(141,{'789dac955bd0165898feaeae64819237f726c4c7edb58a9c46b759475790f963'})
        def prior141(s,p):return r141['patch141'](prior140(s,p),p)
        r142=approved(142,{'63a01ee51c0e5bb1c4c6fa0b59a06f588699e2f2c0d90537158a54c6d7b5f7cf'})
        def prior142(s,p):return r142['patch142'](prior141(s,p),p)
        current143=approved(143,{'802894b7e68e2dbf3a67176d1f553646685f5557f13d7c3140745c61b27e82bb'})
        def prior143(s,p):return current143['patch143'](prior142(s,p),p)
        mode=sys.argv[1]
        if mode=='audit':
            g=runpy.run_path(str(historic['trusted137'](Path('/opt/imagine-conta21/api.py'))))
            r142['simulate142'](g)
            current143['status143'](g)
        else:
            assert mode in ['apply','back','verify','plan']
            reader=historic['trusted137'](Path('/usr/local/lib/imagine-ads-dev/reader.py'))
            backup=historic['trusted137'](Path.cwd()/'leitor143.before')
            assert hashlib.sha256(backup.read_bytes()).hexdigest()=='efb6c167c9504821205989414dbaee42cf6e88386a1f8ddce599faca229ea5ed'
            assert current143['reader143'](backup.read_text())==reader.read_text()
            a['deploy'](mode,144,prior143,patch144,check144)
        print('R144',mode,'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)
