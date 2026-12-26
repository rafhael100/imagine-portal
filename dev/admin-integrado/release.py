"""Operação manual no Dev. A autenticação continua no serviço original."""
import fcntl
import hashlib
from pathlib import Path
import os
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
OPS=Path('/var/lib/imagine-ops')
PREVIOUS='5c7c69374bb0d91be9cba93fcb7f3bd74cba62b52d4a13f46d04470fc88633a2'
FILES={
    "interface.py": "5719ef8497d4e5f58c1dba50fc21a8a7f46afce5df3a3c06550090d9c293895a",
    "central.css": "49cfd94609d4fa3db18a63b8d51c893cff9d78441541a36d069694ec0abe838b",
    "agents.css": "cc340c7bec4350db275620c1987d5dd2e28d050c35a0e6a3ed31c8642249e1ee",
    "brand.css": "528bdf76b3d46bae71243019bd0052b8c6db2248317aa680c2258c94ac0fcb5c",
    "queue.js": "53596548b277aacc4692acc813e93073a881cd8554c9e25bd3749bba897f6bd0",
    "build.py": "e1b6f1e655d0bd9b7aa038849ce29ee6eb74181f05c754b351a394d54214f3da"
}  # preenchido na revisão


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def check(value,message):
    if not value:
        raise RuntimeError(message)


def trusted(p):
    check(p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode & 0o022,'Caminho inseguro')
    return p


def verified(path,expected):
    raw=trusted(path).read_bytes()
    check(digest(raw)==expected,'Revisar '+path.name)
    return raw


def get_url(path):
    host='agents-dev.imaginecomunica.com.br'
    return subprocess.check_output(['curl','-qfsS','--noproxy','*','--max-time','9','--resolve',
            host+':443:127.0.0.1','https://'+host+path],timeout=11)


def check_https(previous,expected):
    previous['check_http'](True)
    for url in ('/imagine-admin/','/admin'):
        page=get_url(url)
        check((b'data-im-ui="admin-2612"' in page)==expected,'Revisar HTTPS '+url)
        if url=='/imagine-admin/':
            check(b'data-avisos="R106"' in page and b'autocomplete="one-time-code"' in page,
                  'Revisar Admin e segundo fator')
        else:
            check(b'/imagine-admin/' in page and b'id="access"' in page,'Revisar acesso dos Agentes')
    print('HTTPS Admin e Agentes OK',flush=True)


def probe(target,present):
    # Mesmo usuário do serviço, sem dados de usuário, sem cookies e sem chamadas a provedores.
    script="g={'__name__':'check_ui'}\nexec("+repr(target.decode())+",g)\n"
    script+="""
assert not g['PROD56'] and g['ENV56']=='dev'
assert 'centralAdminDev' in g and 'professionalsPilot' in g
assert 'data-whatsapp="whatsapp-837-v019"' in g['site81']('/servicos/imagine-whatsapp/','check')
assert 'data-im-ui=' not in g['TEMPLATE25']
"""
    if present:
        script+="""
assert 'im-projects' in g['ADMIN79'] and 'imQueueGuide' in g['agentView2612']
assert 'type="password"' in g['entryUi2612'](ENTRY)
"""
    start=target.decode().index('def admin352(')
    code=target.decode()[start:]
    opening="h=" + "'"*3
    shell=code.split(opening,1)[1].split("'"*3,1)[0]
    rest=code.split('id="access"',1)[0].rsplit("h+="+3*"'",1)[-1]
    form='id="access"'+code.split('id="access"',1)[1].split(3*"'",1)[0]
    script="ENTRY="+repr(shell+rest+form)+"\n"+script
    run=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
            '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=65)
    if run.returncode:
        # Apenas identificação da etapa. Não imprimir o código carregado no ensaio.
        lines=run.stderr.decode(errors='replace').splitlines()
        err=lines[-1] if lines else 'sem diagnóstico'
        if err.startswith(('ValueError: Referência de interface','ValueError: substring not found','AssertionError','SyntaxError:')):
            print(err[:112],flush=True)
        raise RuntimeError('Ensaio de apresentação não passou')
    print('Ensaio Conta e telas administrativas OK',flush=True)


def run(action):
    check(os.geteuid()==0 and sys.flags.isolated and __debug__ and action in ('plan','apply','verify','back'),
          'Use python3 -IB release.py plan, apply, verify ou back')
    os.umask(0o077)
    trusted(OPS)
    trusted(HERE)
    def dev():
        check(trusted(Path('/etc/imagine-marketing56/active')).read_text().strip()=='dev','Somente Dev')
    dev()
    for name,sig in FILES.items():
        verified(HERE/name,sig)
    old=trusted(OPS/'wa837-76c81c1')
    before={'__file__':str(old/'release.py'),'__name__':'previous_ui'}
    exec(verified(old/'release.py',PREVIOUS),before)
    for name,sig in before['FILES'].items():
        verified(old/name,sig)
    sys.path.insert(0,str(old))
    from integrate import integrate as whatsapp
    # O instalador anterior importa um módulo homônimo. Usar o conteúdo
    # verificado sem mudar o caminho de busca nem o cache de módulos.
    builder={'__file__':str(HERE/'build.py'),'__name__':'admin_builder2612'}
    exec(verified(HERE/'build.py',FILES['build.py']),builder)
    integrate=builder['integrate']
    op=trusted(OPS/'cliente106')/'release106.py'
    prefix,divider,_=verified(op,before['R106']).decode().rpartition("with (x.D/'lock').open")
    check(divider and 'def new106(' in prefix,'Base de operações')
    ns={'__file__':str(op),'__name__':'check2612'}
    exec(prefix,ns)
    x=ns['x']
    path=x.code
    backup=OPS/'admin-integrado-2612.before'
    check(path.is_file() and path.resolve()==path and path.stat().st_nlink==1,'Serviço divergente')
    with (x.D/'lock').open('a') as lock,(OPS/'cliente52/qa/lock').open('a') as qa:
        for fd in (lock,qa):
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ref=trusted(OPS/'whatsapp837-v019.before').read_bytes()
        before['check_previous'](OPS,ref)
        base=whatsapp(ref)
        active=path.read_bytes()
        target=integrate(base)
        check(active in (base,target),'Conta mudou após a vitrine')
        installed=active==target
        if backup.exists():
            check(trusted(backup).read_bytes()==base,'Cópia não corresponde à versão anterior')
        print('Base',digest(base),'interface',digest(target),flush=True)
        if action!='back':
            check_https(before,installed)
        if action=='verify':
            check(installed,'Interface ausente')
            return
        if installed==(action!='back'):
            print('Versão já está ativa')
            return
        wanted=base if action=='back' else target
        x.verify(wanted.decode())
        probe(wanted,action!='back')
        if action=='plan':
            print('Plano validado, sem instalação')
            return
        dev()
        if action=='apply' and not backup.exists():
            with backup.open('xb') as stream:
                stream.write(base)
                stream.flush()
                os.fsync(stream.fileno())
        check(trusted(backup).read_bytes()==base,'Cópia divergente')
        def health():
            time.sleep(2)
            x.ns['health']()
        before['transition'](active,wanted,action=='apply',path.read_bytes,
            lambda data:ns['new106'](path,data),x.ns['restart'],health,lambda state:check_https(before,state))
        print('Admin Dev atualizado' if action=='apply' else 'Versão restaurada',flush=True)


if __name__=='__main__':
    try:
        run(sys.argv[1])
    except Exception as exc:
        print(type(exc).__name__,str(exc)[:135] if type(exc) in (ValueError,RuntimeError) else 'Conferir ambiente Dev')
        sys.exit(1)

