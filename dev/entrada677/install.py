"""Instalação manual e exclusiva do acesso Dev da Conta. Não usar como webhook."""
import fcntl
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PERFORMANCE = '/servicos/anuncios-patrocinados/'
SOCIAL = '/servicos/gestao-de-redes-sociais/'
HOST = 'comercial-dev.imaginecomunica.com.br'
R106 = '6431db7c54c4a6cb219bbf9f2bebb16cece5eeb53387aba8e1014924021e513d'


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def check_permissions(path):
    require(path.resolve() == path and path.stat().st_uid == 0 and not path.stat().st_mode & 0o022,
            'Caminho não confiável')
    return path


def digest(b):
    return hashlib.sha256(b).hexdigest()


"""Recuperação do formulário de entrada único. Não renova nem reaproveita credenciais."""
def once(source, marker, code):
    if source.count(marker) != 1:
        raise ValueError('Versão de entrada divergente')
    return source.replace(marker, code, 1)


def integrate(base):
    s = base.decode()
    if 'def restartEntry677(' in s:
        raise ValueError('Correção já instalada')
    marker = "                state,=self.pop(posted(a),'start',a)"
    s = once(s, marker, """                if not PROD56 and ENV56=='dev' and a in ('portal','crm') and not query:
                    if read and not body:
                        return restartEntry677(a)
                    ticket677=posted(a)
                    try:
                        state,=self.pop(ticket677,'start',a)
                    except PermissionError:
                        return restartEntry677(a)
                else:
                    state,=self.pop(posted(a),'start',a)""")
    marker = "def login(a,code,tag=''):"
    s = once(s, marker, '''def restartEntry677(a):
    require(not PROD56 and ENV56=='dev' and a in ('portal','crm'))
    name='Portal' if a=='portal' else 'CRM'
    h,n=goodbye104('Vamos retomar seu acesso', 'Esta etapa de entrada já foi aberta ou expirou. Volte ao '+name+' para iniciar uma nova verificação. Se já usou um código, aguarde o próximo no autenticador.')
    link='<a class="go91" href="'+escape(ORIGIN['portal'])+'/contratar/#entrar">Voltar ao login</a>'
    require(h.count(link)==1)
    if a=='crm':h=h.replace('Portal do cliente','Imagine CRM')
    return h.replace(link,'<a class="go91" data-entry677 href="'+escape(ORIGIN[a]+PREFIX+'entrar')+'">Voltar ao '+name+'</a>'),n,None

''' + marker)
    rules = [
        ('     if(!res.ok)throw Error(String(res.status));',"""     if(!res.ok){
       if(url==='/atendimento/mfa/challenge' && res.status===422){
         // Nunca repetir a submissão. Conferir apenas se o desafio continua pendente.
         const state677=await send('/atendimento/session');
         if(!state677.mfa_required)throw Error('expired677');
         csrf=state677.csrf||csrf
       }
       throw Error(String(res.status))
     }"""),
        ("     else if(['401','422'].includes(ex.message))showError(step?'Confira o código do autenticador.':'Confira o e-mail e a senha.');",
         """     else if(['expired677','419','410'].includes(ex.message))showError('A verificação expirou. Selecione “Tentar novamente” para iniciar uma nova entrada.',true);
     else if(['401','422'].includes(ex.message))showError(step?'Código não aceito. Confira a conta no autenticador e digite o próximo código de seis números. Não reutilize o anterior.':'Confira o e-mail e a senha.');"""),
        ("   if(step)otp.focus()", """   if(restart)retry.focus();else if(step)otp.focus()"""),
        (" retry.onclick=()=>location.replace('@@restart@@');", """ retry.onclick=()=>location.replace('@@restart@@');
 otp.addEventListener('paste',ev=>{
   const pin=ev.clipboardData?.getData('text').replace(/\\s/g,'');
   if(/^[0-9]{6}$/.test(pin)){ev.preventDefault();otp.value=pin}
 });""")
    ]
    marker = '    content=SSO91\n    for k,v in slots.items()'
    insertion = "    content=SSO91\n    if a in ('portal','crm'):\n"
    for before, after in rules:
        insertion += f'        require(content.count({before!r})==1)\n        content=content.replace({before!r},{after!r},1)\n'
    s = once(s,marker,insertion+'    for k,v in slots.items()')
    compile(s,'conta-dev','exec')
    return s.encode()

def probe_http():
    import re
    def request(app,path,origin=None,payload=None):
        host=app+'-dev.imaginecomunica.com.br'
        cmd=['curl','-qfsS','--max-time','8','--noproxy','*','--resolve',host+':443:127.0.0.1','https://'+host+path]
        if payload:
            cmd.extend(['-H','Origin: https://'+origin+'-dev.imaginecomunica.com.br','--data-binary','@-'])
        return subprocess.check_output(cmd, input=payload, timeout=10)
    for name in ('portal','crm'):
        path='/via-conta/entrar/'+name
        start=request(name,'/via-conta/entrar')
        token=re.search(br'name="chave" value="([0-9a-f]{64})"',start)
        require(token and path.encode() in start, 'Não iniciou '+name)
        form=request('whatsapp',path,name,b'chave='+token[1])
        require(b'expired677' in form and b'id="signin"' in form, 'Login ausente '+name)
        screen=request('whatsapp',path)
        require(b'data-entry677' in screen and b'id="signin"' not in screen, 'Reinício ausente '+name)
    print('HTTPS Portal e CRM, chave inicial, formulário e recuperação conferidos')


def transition(active, target, installed, read, write, restart, health, check):
    require(read() == active, 'O serviço mudou durante o ensaio')
    try:
        write(target)
        restart()
        health()
        check(installed)
        require(read() == target, 'Arquivo ativo divergente')
    except BaseException:
        if read() == target:
            write(active)
            restart()
            health()
            check(not installed)
            require(read() == active, 'Reversão incompleta')
            print('Base anterior restaurada e verificada')
        raise


def release(action, ops, env_flag):
    require(sys.flags.isolated and __debug__ and os.geteuid() == 0, 'Use python3 -IB como administrador no Dev')
    require(action in ('plan', 'apply', 'verify', 'back'), 'Escolha plan, apply, verify ou back')
    os.umask(0o077)
    check_permissions(ops)
    check_permissions(HERE)
    check_permissions(ops/'cliente106')
    old = check_permissions(ops/'cliente106/release106.py')
    require(digest(old.read_bytes()) == R106, 'Instalador local não reconhecido')
    def dev():
        require(check_permissions(env_flag).read_text().strip() == 'dev', 'Somente Dev')
    dev()
    # Reutiliza as primitivas locais de substituição, restart e saúde da Conta.
    # Exclui a entrada de execução da R106. Não chama o instalador nem o WhatsApp.
    ns = {'__file__': str(old), '__name__':'qa677'}
    pre, sep, _ = old.read_text().rpartition("with (x.D/'lock').open")
    require(sep and 'def new106(' in pre, 'Base de operações incompatível')
    exec(pre, ns)
    x = ns['x']
    path = x.code
    require(path.is_file() and path.resolve() == path and path.stat().st_nlink == 1, 'Arquivo ativo inválido')
    backup = ops / 'entrada677.before'
    with (x.D/'lock').open('a') as lock, (ops/'cliente52/qa/lock').open('a') as qa:
        for fd in (lock, qa):
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        active = path.read_bytes()
        base = check_permissions(backup).read_bytes() if backup.exists() else active
        require(b'def centralAdminDev(' in base and b'def render25(' in base and b'R106' in base and b'def site81(path,nonce):' in base, 'Base Dev não reconhecida')
        updated = integrate(base)
        require(active in (base,updated), 'A versão ativa foi alterada')
        installed = active == updated
        print('Atual',digest(active),'candidato',digest(updated),flush=True)
        if installed: probe_http()
        if action == 'verify' or installed == (action != 'back'):
            require(action != 'verify' or installed, 'Correção ainda ausente')
            print('Estado conferido')
            return
        target = base if action == 'back' else updated
        x.verify(target.decode())
        script = "g={'__name__':'qa'}\nexec("+repr(target.decode())+",g)\n"
        script += """assert not g['PROD56'] and g['ENV56']=='dev'
assert 'data-avisos="R106"' in g['PAGE80']
assert 'function chat25()' in g['PAGE74']
assert 'data-crm=' in g['site81']('/servicos/imagine-crm/','check')
assert 'data-performance=' in g['site81']('/servicos/anuncios-patrocinados/','check')
for dest in ('portal','crm'):
    page=g['login'](dest,'1'*64)[0]
    assert 'id="signin"' in page
    if 'restartEntry677' in g:
        assert 'expired677' in page
        assert 'data-entry677' in g['restartEntry677'](dest)[0]
"""
        probe = subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
                                '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=60)
        require(probe.returncode == 0, 'Ensaio local da Conta falhou')
        if action == 'plan':
            print('Plano validado, sem instalação')
            return
        dev()
        if not backup.exists():
            with backup.open('xb') as stream:
                stream.write(base)
                stream.flush()
                os.fsync(stream.fileno())
        require(check_permissions(backup).read_bytes() == base, 'Falha ao conferir backup')
        def health():
            time.sleep(2)
            x.ns['health']()
        def verify_http(expect_latest):
            if expect_latest:probe_http()
        transition(active, target, action == 'apply', path.read_bytes, lambda data: ns['new106'](path,data),
                   x.ns['restart'], health, verify_http)
        print('Entrada Dev OK' if action == 'apply' else 'Versão anterior OK')


if __name__ == '__main__':
    try:
        release(sys.argv[1], Path('/var/lib/imagine-ops'), Path('/etc/imagine-marketing56/active'))
    except Exception as e:
        print(type(e).__name__, str(e)[:120] if type(e) in (RuntimeError, ValueError) else 'Conferir ambiente Dev')
        sys.exit(1)
