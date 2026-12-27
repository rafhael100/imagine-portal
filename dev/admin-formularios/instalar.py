"""R111. Conferência sobre a montagem R110. Não altera Nginx, dados ou credenciais."""
import sys,os,re,hashlib,time,fcntl,subprocess
from pathlib import Path
OPS=Path('/var/lib/imagine-ops')
ROOT=Path(__file__).resolve().parent
LAST='5ab3a5b4cb7285cec4ed4d120f655a59f33ba284cdd5c7221f16b4b2dfde928d'
FILES={'ensaio.py':'724e575674a151cefec74f11fc627de6556319157d90003cb6c37142fd5ea0aa',
       'reparo.py':'ff6b0e7d0b968d5fc3425ad12a33e1d02f5e3d2f453b28c57a46bcfa6fc54698'}
def check(x,msg):
    if not x:raise RuntimeError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
def private(p):
    check(p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022,'Conferir diretório ou arquivo')
    return p
def load(path,sha):
    b=private(path).read_bytes()
    check(digest(b)==sha,'Revisar '+path.name)
    return b
def save(p,b):
    with p.open('xb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    check(private(p).read_bytes()==b,'Cópia divergente')
    fd=os.open(p.parent,os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
def module(path,sha):
    obj={'__file__':str(path),'__name__':'ensaio'}
    exec(compile(load(path,sha),str(path),'exec'),obj)
    return obj
def pacote(ref):
    parts={}
    for name,sha in FILES.items():
        p=ROOT/name
        if not p.exists():
            check(re.fullmatch('[a-f0-9]{40}',ref),'Informe a revisão Git')
            url='https://raw.githubusercontent.com/rafhael100/imagine-portal/'+ref+'/dev/admin-formularios/'+name
            b=subprocess.check_output(['curl','-qfsS','--retry','2','--max-time','22','--max-filesize','50000',url],timeout=80)
            check(digest(b)==sha,'Rever download')
            save(p,b)
        parts[name]=load(p,sha).decode()
    return parts
def montar(base,fix):
    marker=b'ADMIN79=adminTela110(ADMIN79)'
    check(base.count(marker)==1 and b'hu111(' not in base and b'def ajustar111(' not in base,'Rever base R110')
    # A configuração dos canais do Social e a dos formulários tinham o mesmo
    # nome global. Isolar somente a definição e a chamada de edição dos projetos.
    check(base.count(b'def config24(k,net):')==1 and b'configProjeto111' not in base,'Rever montagem dos canais')
    for ref in (b'def config24(a,b):',b"if op=='edit':c=config24(a,b)"):
        check(base.count(ref)==1,'Rever formulário de projeto')
        base=base.replace(ref,ref.replace(b'config24',b'configProjeto111'),1)
    check(b'config24(a,b)' not in base and base.count(b'configProjeto111(a,b)')==2,'Rever chamadas dos projetos')
    src=base.replace(marker,marker+b'\n'+fix.encode()+b"\nif ENV56=='dev' and not PROD56:\n    ADMIN79=ajustar111(ADMIN79)\n",1)
    compile(src,'conta-dev-111','exec')
    return src
def ensaio(src,tests):
    code="g={'__name__':'qa'}\nexec("+repr(src.decode())+",g)\n"+tests+"\nensaio111(g)\n"
    code+="""
assert g['config24'].__code__.co_varnames[:2]==('k','net')
assert g['configProjeto111'].__code__.co_varnames[:2]==('a','b')
assert 'configProjeto111' in g['change24'].__code__.co_names
assert 'config24' not in g['change24'].__code__.co_names
print('QA111 Configuracao de projeto e canais do Social separadas OK')
"""
    p=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21','--','python3','-IBu','-'],
        input=code.encode(),capture_output=True,timeout=70)
    for line in p.stdout.decode(errors='replace').splitlines():
        if line.startswith('QA111 '):print(line[:135],flush=True)
    if p.returncode:
        print('Rever ensaio nas linhas',re.findall(rb'File "<(?:stdin|string)>", line ([0-9]+)',p.stderr)[-6:],
              re.findall(rb'^([A-Za-z]+Error)',p.stderr,re.M)[-1:])
        raise RuntimeError('Sem validação do serviço')
def trocar(src,dst,read,write,restart,verify):
    check(read()==src,'Versão alterada')
    try:
        write(dst)
        check(read()==dst,'Conferir gravação')
        restart()
        verify(dst)
    except BaseException:
        active=read()
        if active==dst:
            write(src)
            check(read()==src,'Falha de restauração')
            restart()
            verify(src)
            print('Versão anterior restaurada e conferida')
        elif active!=src:raise RuntimeError('Conflito durante a troca. Verificação manual necessária')
        raise
def main(mode,ref=''):
    check(mode in ('plan','apply','verify','back'),'Modo inválido')
    check(sys.flags.isolated and __debug__ and os.geteuid()==0,'Usar python3 -IB')
    os.umask(0o077)
    check(private(ROOT)==private(OPS)/'admin111','Conferir pasta do Dev')
    prev=private(OPS/'admin110')
    m=module(prev/'final.py',LAST)
    parts=pacote(ref)
    mod=m['module']
    old=private(OPS/'conta107')
    r=mod(private(OPS/'conta108')/'atalhos.py',m['V108'])
    s=mod(old/'migrar.py',r['SIGNED']['migrar.py'])
    env=mod(old/'conferir.py',r['SIGNED']['conferir.py'])['ops']()
    x=env['x']
    path=x.code
    check(path.resolve()==path and path.is_file() and path.stat().st_nlink==1,'Conferir código da Conta')
    with (old/'lock').open('a') as f,(x.D/'lock').open('a') as lock,(OPS/'cliente52/qa/lock').open('a') as qa:
        for fd in (f,lock,qa):fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        v=private(OPS/'conta109')
        a=mod(v/'nova.py',m['V109'])
        raw=m['content'](old/'conta.before',s['PRIOR'])
        v107=s['integrate'](raw)
        check(private(OPS/'conta108/conta.before').read_bytes()==v107,'Base R107')
        v108=r['integrate'](v107)
        check(private(v/'conta.before').read_bytes()==v108,'Base R108')
        v109=mod(v/'integrar.py',a['HASHES']['integrar.py'])['integrate109'](v108,a['package'](''))
        check(private(prev/'conta.before').read_bytes()==v109,'Base R109')
        files=m['package']('')
        base=mod(prev/'integrar.py',m['HASHES']['integrar.py'])['integrate'](v109,files)
        target=montar(base,parts['reparo.py'])
        current=path.read_bytes()
        check(current in (base,target),'A versão instalada diverge da base')
        on=current==target
        backup=ROOT/'conta.before'
        if on or backup.exists():check(private(backup).read_bytes()==base,'Conferir backup R110')
        print('R110',digest(base),'R111',digest(target),'ativa',on,flush=True)
        def health(want):
            check(path.read_bytes()==want,'Versão em disco divergente')
            subprocess.run(['systemctl','is-active','--quiet','imagine-conta21'],check=True)
            m['check_routes'](s['request'],True)
            s['probe'](True)
            _,html=s['request']('https://admin-dev.imaginecomunica.com.br','/imagine-admin/')
            check((b'data-forms="111"' in html)==(want==target),'Versão do painel divergente')
        def restart():
            x.ns['restart']()
            time.sleep(2)
        def write(b):
            check(path.read_bytes()==(base if b==target else target),'Troca concorrente')
            env['new106'](path,b)
        health(current)
        if mode!='back':
            ensaio(target,parts['ensaio.py'])
            m['run'](target,files['qa.py'])
            m['run'](target,a['package']('')['qa.py'])
            s['rehearsal'](target)
            r['render'](target)
        if mode=='verify':check(on,'Correção ainda não aplicada')
        if mode=='apply' and not on:
            if not backup.exists():save(backup,base)
            check(private(backup).read_bytes()==current,'Backup divergente')
            trocar(base,target,path.read_bytes,write,restart,health)
        if mode=='back' and on:trocar(target,base,path.read_bytes,write,restart,health)
        print('Imagine Admin Dev R111',mode,'OK',flush=True)
if __name__=='__main__':
    try:main(*sys.argv[1:])
    except Exception as e:
        print(type(e).__name__,str(e)[:120] if type(e)==RuntimeError else 'Conferir ensaio R111')
        sys.exit(1)
