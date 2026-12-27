"""Pré-voo e instalação do Imagine Admin. Somente VPS Dev com a R109."""
import fcntl, hashlib, os, re, sys, subprocess, time
from pathlib import Path
OPS=Path('/var/lib/imagine-ops')
HERE=Path(__file__).resolve().parent
V108='ee3c09468cc5ae6bb2c4bff1a3fc16800cd6be7f48c1c01bbb3ea600180e4005'
HASHES={'https.py':'be16c53e22259fc31fb56b0811b5756669528ba0c95196215faf73f15e38f648'}
V109='4804182048c2aa1c74c474a9e8c8f4b62e06f5e333ad2b9f8efa3d435e2423bb'
def ensure(ok,msg):
    if not ok:raise RuntimeError(msg)

def safe(p):
    ensure(p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022,'Caminho privado inválido')
    return p

def content(p,sha):
    body=safe(p).read_bytes()
    ensure(hashlib.sha256(body).hexdigest()==sha,'Origem divergente '+p.name)
    return body

def module(p,sha):
    data={'__name__':'qa','__file__':str(p)}
    exec(compile(content(p,sha),str(p),'exec'),data)
    return data

def package(ref):
    files={}
    for name,sha in HASHES.items():
        p=HERE/name
        if not p.exists():
            ensure(re.fullmatch('[0-9a-f]{40}',ref),'Informe o commit validado')
            url='https://raw.githubusercontent.com/rafhael100/imagine-portal/'+ref+'/dev/admin-origem/'+name
            data=subprocess.check_output(['curl','-qfsS','--retry','2','--max-time','22','--max-filesize','160000',url],timeout=80)
            ensure(hashlib.sha256(data).hexdigest()==sha,'Arquivo divergente '+name)
            with p.open('xb') as dst:dst.write(data)
        files[name]=content(p,sha).decode()
    return files

def run(source,tests):
    script="g={'__name__':'qa'}\nexec("+repr(source.decode())+",g)\n"+tests
    result=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
        '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=70)
    for line in result.stdout.decode(errors='replace').splitlines():
        if line.startswith('QA110 '):print(line[:155],flush=True)
    if result.returncode:
        print('Ensaio',re.findall(rb'File "<(stdin|string)>", line ([0-9]+)',result.stderr)[-7:],
              re.findall(rb'^([A-Za-z]+Error)',result.stderr,re.M)[-1:])
        raise RuntimeError('Conferir ensaio Admin')

def main(mode,ref=''):
    ensure(mode in ('inventory','stage','plan','apply','verify','back'),'Modo inválido')
    ensure(sys.flags.isolated and __debug__ and not os.geteuid(),'Use python3 -IB no Dev')
    os.umask(0o077)
    ensure(safe(HERE)==safe(OPS)/'admin110','Diretório inesperado')
    old=safe(OPS/'conta107')
    prev=safe(OPS/'conta108')
    r=module(prev/'atalhos.py',V108)
    s=module(old/'migrar.py',r['SIGNED']['migrar.py'])
    env=module(old/'conferir.py',r['SIGNED']['conferir.py'])['ops']()
    x=env['x']
    path=x.code
    ensure(path.is_file() and path.resolve()==path and path.stat().st_nlink==1,'Verificar aplicação')
    v=safe(OPS/"conta109")
    a=module(v/"nova.py",V109)
    files=package(ref)
    backup=HERE/'conta.before'
    with (old/'lock').open('a') as f,(x.D/'lock').open('a') as lock,(OPS/'cliente52/qa/lock').open('a') as qa:
        for fd in (f,lock,qa):fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        initial=content(old/'conta.before',s['PRIOR'])
        v107=s['integrate'](initial)
        ensure(safe(prev/'conta.before').read_bytes()==v107,'Cópia de origem divergente')
        base=r['integrate'](v107)
        active=path.read_bytes()
        ensure(safe(v/'conta.before').read_bytes()==base,'Verificar R108')
        base=module(v/'integrar.py',a['HASHES']['integrar.py'])['integrate109'](base,a['package'](''))
        tls=module(HERE/'https.py',HASHES['https.py'])
        print('R109',r['digest'](base),'ativa',base==active,flush=True)
        if mode in ('inventory','stage'):
            ensure(base==active,'Rever R109')
            run(base,INSPECT)
            if mode=='stage':
                tls['guard']()
                tls['stage']()
            return
        raise RuntimeError('Use inventory ou stage')

INSPECT=r"""
import re
from contextlib import closing
assert g['ENV56']=='dev' and not g['PROD56'] and g['CENT48']=='agents'
print('QA110 projetos', sorted(g['PROJECT48']))
print('QA110 rotas', sorted(g['URL48']),g['HOME48'])
with closing(g['db48']()) as d:
    print('QA110 há chaves WebAuthn anteriores',bool(d.execute('select 1 from keys48 limit 1').fetchone()))
h=g['ADMIN79']
for key in ['data.home','agents-dev.imaginecomunica.com.br','?projeto=agents','/social/','/financeiro/','/via-conta/',"data=await api('init');user=data.user;"]:
    print('QA110',key,h.count(key))
for l in sorted(set(re.findall(r".{0,35}(?:data\.home|agents-dev\.imaginecomunica\.com\.br|\?projeto=agents).{0,54}",h))):
    if not any(x in l for x in ('@','base64','password')):print('QA110 JS',l[:110])
"""

if __name__=='__main__':
    try:main(*sys.argv[1:])
    except Exception as exc:
        print(type(exc).__name__,str(exc)[:110] if type(exc)==RuntimeError else 'Rever integração')
        sys.exit(1)
