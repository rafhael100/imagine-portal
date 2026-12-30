"""Operação manual. Exclusivo para a Conta Dev na R108."""
import fcntl, hashlib, os, re, sys, subprocess, time
from pathlib import Path
OPS=Path('/var/lib/imagine-ops')
HERE=Path(__file__).resolve().parent
V108='ee3c09468cc5ae6bb2c4bff1a3fc16800cd6be7f48c1c01bbb3ea600180e4005'
HASHES={
    "automacao.py": "231565e695c5899dc39fe30d9cabcb6f37f01e54602689f6e38d6aa5922c3659",
    "integrar.py": "dd7cb3613ac230dcce5ef66567fe7b56ef0762d0eada2991c6343bd5e15f9546",
    "operacao.py": "4786338567e75808ba4364cd65b0e01ee0cf3d0eb4b82058e70e342aaa968c59",
    "painel.css": "14286f5f8648df51836d48ad3e542e6a8237433321f8f88587a39e7530c06cd7",
    "painel.js": "82935badc79c414f6af0cb47b7539edea495e5deacc6142fe2d61e6415117c4a",
    "qa.py": "fdb326c3e44fe2fa646053d44e53a8dbdc45fa6a4bc7735c29342290a3d88600",
    "treino.py": "a2f43d1aa172b572bc2420676c5945fb82c8237cd76bdd0fac8c40aae7e3b2dc"
}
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
            url='https://raw.githubusercontent.com/rafhael100/imagine-portal/'+ref+'/dev/conta/sites/'+name
            data=subprocess.check_output(['curl','-qfsS','--retry','2','--max-time','22','--max-filesize','160000',url],timeout=80)
            ensure(hashlib.sha256(data).hexdigest()==sha,'Arquivo divergente '+name)
            with p.open('xb') as dst:dst.write(data)
        files[name]=content(p,sha).decode()
    return files

STATUS=r"""
assert g['ENV56']=='dev' and not g['PROD56']
from contextlib import closing
with closing(g['openPanel24']()) as db:
    d=g['painelIA109'](db)
s=d['school']
print('QA109 ciclo',s['round'],s['day'],'apto',s['ready'],'reserva',d['budget']['count'],'x USD 0.01')
for k in s['lessons']:
    group=[c for c in s['cases'] if c['area']==k]
    print('QA109',k,len(group),' '.join(c['state'] for c in group))
print('QA109 tokens',sum(c.get('tokens',0) for c in s['cases']),'USD calculado',format(sum(c.get('cost',0) for c in s['cases'])/1e9,'.7f'))
"""

def run(source,tests):
    script="g={'__name__':'qa'}\nexec("+repr(source.decode())+",g)\n"+tests
    result=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
        '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=70)
    for line in result.stdout.decode(errors='replace').splitlines():
        if line.startswith('QA109 '):print(line[:155],flush=True)
    if result.returncode:
        print('Ensaio',re.findall(rb'File "<(stdin|string)>", line ([0-9]+)',result.stderr)[-7:],
              re.findall(rb'^([A-Za-z]+Error)',result.stderr,re.M)[-1:])
        raise RuntimeError('Conferir exercício Sites')

def main(mode,ref=''):
    ensure(mode in ('plan','apply','verify','status','history','back'),'Modo inválido')
    ensure(sys.flags.isolated and __debug__ and not os.geteuid(),'Use python3 -IB no Dev')
    os.umask(0o077)
    ensure(safe(HERE)==safe(OPS)/'conta109','Diretório inesperado')
    old=safe(OPS/'conta107')
    prev=safe(OPS/'conta108')
    r=module(prev/'atalhos.py',V108)
    s=module(old/'migrar.py',r['SIGNED']['migrar.py'])
    env=module(old/'conferir.py',r['SIGNED']['conferir.py'])['ops']()
    x=env['x']
    path=x.code
    ensure(path.is_file() and path.resolve()==path and path.stat().st_nlink==1,'Verificar aplicação')
    files=package(ref)
    backup=HERE/'conta.before'
    with (old/'lock').open('a') as f,(x.D/'lock').open('a') as lock,(OPS/'cliente52/qa/lock').open('a') as qa:
        for fd in (f,lock,qa):fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        initial=content(old/'conta.before',s['PRIOR'])
        v107=s['integrate'](initial)
        ensure(safe(prev/'conta.before').read_bytes()==v107,'Cópia de origem divergente')
        base=r['integrate'](v107)
        active=path.read_bytes()
        target=module(HERE/'integrar.py',HASHES['integrar.py'])['integrate109'](base,files)
        ensure(active in (base,target),'A Conta mudou. Rever a versão instalada.')
        installed=active==target
        if installed or backup.exists():ensure(safe(backup).read_bytes()==base,'Backup divergente')
        if mode in ('verify','status'):ensure(installed,'Instalação pendente')
        if mode in ('status','history'):
            if mode=='history':ensure(backup.exists(),'Sem cópia para conferir histórico')
            run(target,STATUS)
            return
        print('R109',r['digest'](target),flush=True)
        if mode=='back' and not installed:return
        def health():
            subprocess.run(['systemctl','is-active','--quiet','imagine-conta21'],check=True)
            s['probe'](True)
            # Sem sessão, Sites serve a passagem com Faísca. A aplicação vem do Admin central.
            _,entry=s['request']('https://sites-dev.imaginecomunica.com.br','/imagine-admin/')
            ensure(b'<title>Imagine Admin</title>' in entry and b'veil91' in entry,'Entrada Sites ausente')
            _,page=s['request']('https://agents-dev.imaginecomunica.com.br','/imagine-admin/?abrir=sites')
            ensure(b'data-environment="dev"' in page and b'function reload49(' in page,'Admin central ausente')
            live=path.read_bytes()
            ensure(live in (base,target) and page.count(b'const S109=')==int(live==target),'Versão do painel divergente')
            print('Admin Dev · entrada Sites e aplicação central OK', 'R109' if live==target else 'R108',flush=True)
        def restart():
            x.ns['restart']()
            time.sleep(2)
        if mode!='back':
            run(target,files['qa.py'])
            r['render'](target)
            s['rehearsal'](target)
            health()
        if mode=='apply' and not installed:
            if not backup.exists():
                with backup.open('xb') as out:
                    out.write(base)
                    out.flush()
                    os.fsync(out.fileno())
            ensure(safe(backup).read_bytes()==base,'Cópia inválida')
            print('R108 preservada e conferida',flush=True)
            r['exchange'](base,target,path.read_bytes,lambda data:env['new106'](path,data),restart,health)
        if mode=='back':
            r['exchange'](target,base,path.read_bytes,lambda data:env['new106'](path,data),restart,health)
        if mode in ('verify','apply'):run(target,STATUS)
        print('Conta Dev ·',mode,'OK',flush=True)

if __name__=='__main__':
    try:main(*sys.argv[1:])
    except Exception as exc:
        print(type(exc).__name__,str(exc)[:110] if type(exc)==RuntimeError else 'Rever integração')
        sys.exit(1)
