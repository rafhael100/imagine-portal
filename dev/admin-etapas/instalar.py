"""Instalação manual do login em duas telas. Uso exclusivo na Conta Dev."""
from pathlib import Path
import os,sys,hashlib,fcntl,subprocess,time,traceback

HERE=Path(__file__).resolve().parent
OPS=Path('/var/lib/imagine-ops')
PREVIOUS='1649742ebf9ee60518e99ff620cd35bef383af8db2ed574859621490d3744d73'
BIND='55cdc5c626c1b1b99a19256e919c8d6d4bff595d292eb26c856f2867e0fefb86'
FILES={
    "montar.py": "dd792aeb2664858df6a511579edb3b8b8ff8dc74ea2da42e9c5fe0569964214d",
    "fatores.py": "6bdf7e8daf4b9b1d6bb885ceeb69bda5bcabf96dee2e49355e6523e7e03ebd2b",
    "etapas.css": "4862b177c9117e6931f27bd829522c470e09ba2013e11d4909bccc83c953f1e8",
    "etapas.js": "9a204037e2212ec0c1b6a4f36661a2bfbaa27b89b05c76e443a91f440f8fafbe",
    "identidade.php": "8ad9d7331d576d70ac74fbcf71e1edf156500c75768b93e56875f22ecdeadc4d",
    "test_etapas.py": "c855098a65ebf7230add1ad89e7e1dbfb5c05f8efba1a94f93548bc74c5729c4",
    "test_identidade.php": "c5c4960967eda98e071bdd518955a0dd439071bb730650461d1e056340355aa3"
}  # manifesto


def require(ok,reason):
    if not ok:raise RuntimeError(reason)


def digest(raw):return hashlib.sha256(raw).hexdigest()


def safe(p):
    stat=p.stat()
    require(p.resolve()==p and stat.st_uid==0 and not stat.st_mode&0o022,'Revisar permissões locais')
    return p


def checked(p,sha):
    raw=safe(p).read_bytes()
    require(digest(raw)==sha,'Conteúdo inesperado '+p.name)
    return raw


def previous():
    folder=safe(OPS/'ajuda-c823574da3')
    prev=folder/'instalar.py'
    old={'__file__':str(prev),'__name__':'previous_help'}
    exec(checked(prev,PREVIOUS),old)
    old['materialize']()
    base=safe(OPS/'profissionais-v3.before').read_bytes()
    require(base==old['admin_base'](OPS),'Base anterior divergente')
    code=old['upgrade'](base)
    path=safe(OPS/'cliente106')/'release106.py'
    raw=checked(path,old['R106'])
    pre,marker,_=raw.decode().rpartition("with (x.D/'lock').open")
    require(marker and 'def new106(' in pre,'Revisar R106')
    ops={'__file__':str(path),'__name__':'qa_admin_2612'}
    exec(pre,ops)
    return old,ops,code


def dev():
    require(safe(Path('/etc/imagine-marketing56/active')).read_text().strip()=='dev','Somente Dev')


def check_public(old,wanted):
    old['probe_http']()
    page=subprocess.check_output(['curl','-qfsS','--noproxy','*','--max-time','9',
        '--resolve','agents-dev.imaginecomunica.com.br:443:127.0.0.1',
        'https://agents-dev.imaginecomunica.com.br/imagine-admin/'],timeout=11)
    require(b'data-avisos="R106"' in page and b'autocomplete="one-time-code"' in page,'Admin indisponível')
    for marker in (b'adminFormDev',b'adminPasswordDev',b'adminCodeDev',b'adminCancelDev'):
        require((marker in page)==wanted,'Revisar tela de entrada')


def simulate(code):
    src=(HERE/'test_etapas.py').read_text().split('class Integrated(')[0]
    src+="\ng={'__name__':'qa'}\nexec("+repr(code.decode())+",g)\n"
    src+="""
assert not g['PROD56'] and g['ENV56']=='dev'
assert 'adminFormDev' in g['ADMIN79'] and 'adminFormDev' not in g['TEMPLATE25']
assert 'imQueueGuide' in g['agentView2612'] and 'function helpIA(' in g['agentView2612']
assert 'data-whatsapp="whatsapp-837-v019"' in g['site81']('/servicos/imagine-whatsapp/','check')
with tempfile.TemporaryDirectory() as folder:exercise(g,Path(folder))
"""
    test=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
                         '--','python3','-IBu','-'],input=src.encode(),capture_output=True,timeout=75)
    if test.returncode:
        import re
        lines=re.findall(rb'File "<(?:stdin|string)>", line ([0-9]+)',test.stderr)
        print('Ensaio, linhas',[int(i) for i in lines[-5:]])
        raise RuntimeError('Ensaio de fatores da Conta não passou')
    require(b'OK titular' in test.stdout,'Simulação incompleta')
    print('OK entrada do titular, equipe, revogação, segundo fator e expiração em dados fictícios',flush=True)


def php_test():
    raw=(HERE/'test_identidade.php').read_text()
    assert raw.count('/* INSERIR_IDENTIDADE */')==1
    data=raw.replace('/* INSERIR_IDENTIDADE */',(HERE/'identidade.php').read_text()[6:])
    t=subprocess.run(['docker','exec','-i','imagine-whatsapp-dev-app-1','php',
                      '-d','display_errors=0','-d','log_errors=0'],input=data.encode(),capture_output=True,timeout=20)
    require(t.returncode==0 and t.stdout.strip()==b'OK','Ensaio PHP isolado falhou')
    print('OK operações privadas com simuladores PHP',flush=True)


def transition(origin,target,read,save,restart,health,planned):
    require(read()==origin,'Mudança durante o ensaio')
    try:
        for i in (1,0):save(i,target[i])
        require(read()==target,'Instalação incompleta')
        restart()
        health(planned)
        require(read()==target,'Conferir alteração concorrente')
    except BaseException:
        actual=read()
        for i in (0,1):
            if actual[i]==target[i]:save(i,origin[i])
        require(read()==origin,'Revisar reversão por alteração concorrente')
        restart()
        health(not planned)
        print('Versão anterior restaurada')
        raise


def run(action):
    require(sys.flags.isolated and __debug__ and os.geteuid()==0,'Use python3 -IB como administrador no Dev')
    require(action in ('plan','apply','back','verify'),'Ação inválida')
    os.umask(0o077)
    dev()
    safe(OPS)
    require(safe(HERE).parent==OPS and HERE.name.startswith('etapas-'),'Pasta de operação inválida')
    for name,h in FILES.items():checked(HERE/name,h)
    build={'__file__':str(HERE/'montar.py'),'__name__':'etapas_build'}
    exec(checked(HERE/'montar.py',FILES['montar.py']),build)
    old,ops,code=previous()
    x=ops['x']
    paths=(x.code,x.php)
    backups=(OPS/'admin-etapas-api.before',OPS/'admin-etapas-adaptador.before')
    def read():
        for p in paths:
            require(safe(p).is_file() and p.stat().st_nlink==1,'Arquivo de serviço inválido')
        return tuple(p.read_bytes() for p in paths)
    with (x.D/'lock').open('a') as lock,(OPS/'cliente52/qa/lock').open('a') as guard:
        for f in (lock,guard):fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        active=read()
        bridge=safe(backups[1]).read_bytes() if backups[1].exists() else active[1]
        block=bridge[bridge.index(b'  // A liga'):bridge.index(b"  if($op==='admin48.login'")]
        require(digest(block)==BIND,'Vínculo do adaptador divergente')
        base=(code,bridge)
        candidate=(build['integrar'](code),build['adaptar'](bridge))
        require(active in (base,candidate),'A Conta ou o adaptador foram atualizados')
        installed=active==candidate
        for p,b in zip(backups,base):
            if p.exists():require(safe(p).read_bytes()==b,'Backup divergente')
        print('Base',digest(code)[:16],'Admin',digest(candidate[0])[:16],'adaptador',digest(candidate[1])[:16],flush=True)
        if action!='back':
            check_public(old,installed)
        if action=='verify' or (installed and action!='back') or (not installed and action=='back'):
            require(action!='verify' or installed,'Atualização ainda não instalada')
            if installed:require(all(safe(p).read_bytes()==b for p,b in zip(backups,base)),'Verifique as cópias')
            print('Identidade dos arquivos e estado conferidos')
            return
        target=base if action=='back' else candidate
        x.phpcheck(target[1])
        x.verify(target[0].decode())
        if action!='back':
            php_test()
            simulate(target[0])
        if action=='plan':
            print('Plano validado, sem instalar')
            return
        for p,b in zip(backups,base):
            if not p.exists():
                with p.open('xb') as fp:
                    fp.write(b)
                    fp.flush()
                    os.fsync(fp.fileno())
            require(safe(p).read_bytes()==b,'Falha ao conferir backup')
        dev()
        def save(i,data):
            if i==0:ops['new106'](paths[0],data)
            else:x.swap(paths[1],data)
        def health(wanted):
            time.sleep(2)
            x.ns['health']()
            check_public(old,wanted)
        transition(active,target,read,save,x.ns['restart'],health,action=='apply')
        print('Login administrativo em duas etapas OK' if action=='apply' else 'Reversão OK')


if __name__=='__main__':
    try:run(sys.argv[1])
    except Exception as e:
        print(type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)[-4:]],
              str(e)[:100] if type(e) in (RuntimeError,ValueError) else 'Revisar base de homologação')
        sys.exit(1)
