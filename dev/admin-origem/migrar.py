"""Pré-voo e instalação do Imagine Admin. Somente VPS Dev com a R109."""
import fcntl, hashlib, os, re, sys, subprocess, time
from pathlib import Path
OPS=Path('/var/lib/imagine-ops')
HERE=Path(__file__).resolve().parent
V108='ee3c09468cc5ae6bb2c4bff1a3fc16800cd6be7f48c1c01bbb3ea600180e4005'
HASHES={'https.py': 'be16c53e22259fc31fb56b0811b5756669528ba0c95196215faf73f15e38f648', 'central.py': '69dba2a29b0271876962bc47542a0538cb30cb077f3d45f5d0ad9382962851e9', 'integrar.py': '349279f0fa0413f74394f164fde30261ecac593c1143c49865b7ed1d66730b21', 'interface.js': 'e1eec15be50a3b38741ef2c4f40b441fc0333b708a220e76103fa52ac9385ec8', 'rotas.conf': 'ab26e3f5787b3559d04495b5935d951a815a51e96d7728f6e099c6dc3ab6ab82', 'qa.py': 'fdeedeb6ee317d5e86ba4e1ff899c90faeffa28a8dc3f29f74f63fabe17dd070'}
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
        adapter=module(HERE/'integrar.py',HASHES['integrar.py'])
        target=adapter['integrate'](base,files)
        live=tls['TLS'].replace('    # ROTAS AUTORIZADAS',files['rotas.conf'].rstrip())
        conf=tls['CONF']
        is_on=active==target
        ensure(active==base or is_on,'A Conta mudou')
        if mode!='back':tls['guard']()
        prior_rules=files['rotas.conf'][files['rotas.conf'].index('    location = / {'):]
        ensure(r['digest'](prior_rules.encode())=='a9d0136b5adc3898be46914341811c9bbd833c2975aa704fdc3b5e7388289119','Rever regra de compatibilidade')
        prior=tls['TLS'].replace('    # ROTAS AUTORIZADAS',prior_rules.rstrip())
        update=is_on and tls['read'](conf)==prior
        ensure(tls['read'](conf)==((prior if update else live) if is_on else tls['TLS']),'Conferir origem do Admin')
        original=HERE/'nginx.before'
        if mode=='back' and not is_on:return
        if is_on or backup.exists():ensure(safe(backup).read_bytes()==base,'Backup da Conta divergente')
        if is_on or original.exists():ensure(safe(original).read_text()==tls['TLS'],'Backup de HTTPS divergente')
        def health():
            subprocess.run(['systemctl','is-active','--quiet','imagine-conta21'],check=True)
            on=path.read_bytes()==target
            ensure(tls['read'](conf)==((prior if update else live) if on else tls['TLS']),'Conferir host')
            check_routes(s['request'],on,update)
            s['probe'](True)
        def restart():
            x.ns['restart']()
            time.sleep(2)
        if mode!='back':
            print('R110',r['digest'](target),flush=True)
            run(target,CHECK+files['qa.py'])
            run(target,a['package']('')['qa.py'])
            s['rehearsal'](target)
            r['render'](target)
            health()
        ensure(mode!='verify' or (is_on and not update),'Ainda não ativado')
        if mode=='apply' and update:
            snap=HERE/'nginx.r110'
            if not snap.exists():tls['put'](snap,None,prior)
            ensure(tls['read'](snap)==prior and path.read_bytes()==target,'Verificar backup do host')
            tls['switch'](prior,live)
            update=False
            try:health()
            except BaseException:
                tls['switch'](live,prior)
                update=True
                health()
                raise
            print('Atalho validado sem reiniciar a Conta Dev',flush=True)
        if mode=='apply' and not is_on:
            for name,b in ((backup,base),(original,tls['TLS'].encode())):
                if not name.exists():
                    with name.open('xb') as out:
                        out.write(b)
                        out.flush()
                        os.fsync(out.fileno())
                ensure(safe(name).read_bytes()==b,'Backup inválido')
            print('Backups R109 e Nginx verificados',flush=True)
        if (mode=='apply' and not is_on) or mode=='back':
            src,dst=(target,base) if is_on else (base,target)
            before,after=((prior if update else live),tls['TLS']) if is_on else (tls['TLS'],live)
            def write(b):
                ensure(path.read_bytes()==(src if b==dst else dst),'Versão mudou')
                env['new106'](path,b)
            def reboot():
                final=path.read_bytes()==dst
                chosen=after if final else before
                if tls['read'](conf)!=chosen:
                    tls['switch'](before if final else after,chosen)
                restart()
            r['exchange'](src,dst,path.read_bytes,write,reboot,health)
        print('Imagine Admin Dev',mode,'OK',flush=True)

CHECK=r"""
from contextlib import closing
with closing(g['db48']()) as d:
    assert not d.execute('select 1 from keys48 limit 1').fetchone(), 'Revisar compatibilidade WebAuthn antes da troca'
"""

def check_routes(request,on,update=False):
    home='https://admin-dev.imaginecomunica.com.br'
    old='https://agents-dev.imaginecomunica.com.br'
    path='/imagine-admin/'
    start=(home if on else old)+path
    if on:
        technical='/via-conta/administracao'
        request(old,technical)
        if not update:
            h,_=request(home,technical+'?ignorar=1',303)
            ensure('location: '+old+technical+'\r' in h.lower()+'\r','Rever destino técnico')
            print('Atalho técnico dos Agentes OK',flush=True)
        for addr,where in [(home,'/'),(old,path),(old,path+'?abrir=sites')]:
            h,_=request(addr,where,303)
            ensure('location: '+start+('?abrir=sites' if '?' in where else '')+'\r' in h.lower()+'\r','Rever retorno do Admin')
        for p in ('/via-conta/entrar','/social/','/financeiro/','/atendimento/','/imagine-admin/whatsapp','/imagine-admin/retorno'):
            request(home,p,404)
    else:request(home,'/',404)
    hdr,html=request(home if on else old,path)
    ensure((b'data-admin-origin="110"' in html)==on and b'adminFormDev' in html and b'const S109=' in html and
           b'adminPasswordDev' in html and b'adminCodeDev' in html,'Rever login')
    print('Admin Dev · entrada, isolamento e dois fatores OK',flush=True)
    for p in ('whatsapp','crm','portal','comercial','universidade','sites','seo','performance'):
        h,html=request('https://'+p+'-dev.imaginecomunica.com.br',path)
        ensure((start+'autorizar').encode() in html and start[:-len(path)] in h and 'HttpOnly' in h,'Conferir SSO '+p)
        print('Admin HTTPS OK',p,flush=True)
    if on:
        h,html=request(old,path+'?vincular110=inicio')
        ensure((start+'vinculo110').encode() in html and home in h and 'HttpOnly' in h,'Conferir passagem nativa')
        print('Admin HTTPS OK Agentes e passagem nativa',flush=True)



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
