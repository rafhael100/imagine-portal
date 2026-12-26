"""Instalação manual e exclusiva do acesso Dev da Conta. Não usar como webhook."""
import fcntl
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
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


ORIGINAL = ('portal', 'crm')
EXTRA = ('agents', 'sites', 'seo', 'universidade', 'performance')


def allowed(scope):
    require(scope in ('agents', 'products'), 'Escopo Dev ausente ou desconhecido')
    return ORIGINAL + (EXTRA if scope == 'products' else ('agents',))


def integrate(base, scope):
    destinations = allowed(scope)
    s = base.decode()
    require('def deniedEntryDev(' not in s, 'Já instalada')
    # Estende apenas a lista dos produtos. A chave de uso único continua
    # obrigatória e a validação de origem continua antes do consumo da chave.
    guard = "                if not PROD56 and ENV56=='dev' and a in ('portal','crm') and not query:"
    s = once(s, guard, guard.replace("('portal','crm')", "ENTRY_PRODUCTS_DEV"))
    guard = "    require(not PROD56 and ENV56=='dev' and a in ('portal','crm'))"
    s = once(s, guard, guard.replace("('portal','crm')", "ENTRY_PRODUCTS_DEV"))
    start = "def restartEntry677(a):"
    s = once(s, start, f"ENTRY_PRODUCTS_DEV={destinations!r}\n" + """
def deniedEntryDev(host,path):
    # Somente a apresentação da recusa no endpoint de entrada.
    if PROD56 or ENV56!='dev' or host!=ORIGIN['whatsapp'][8:]:
        return None
    return next((a for a in ENTRY_PRODUCTS_DEV if path==PREFIX+'entrar/'+a),None)

""" + start)
    s = once(s, "    name='Portal' if a=='portal' else 'CRM'\n    h,n=goodbye104(",
             """    name=name91(a)
    label='Voltar ao '+name
    if a not in ('portal','crm'):
        label='Iniciar nova verificação'
        h,n=goodbye104('Vamos retomar seu acesso', 'Esta etapa de entrada no Imagine '+name+' já foi aberta ou expirou. Se já usou um código, aguarde o próximo no autenticador.')
        h=h.replace('Portal do cliente',escape(name))
    else:
        h,n=goodbye104(""")
    s = once(s, ">Voltar ao '+name+'</a>'),n,None", ">'+escape(label)+'</a>'),n,None")
    s = once(s, "    content=SSO91\n    if a in ('portal','crm'):\n",
             """    content=SSO91
    if a in ENTRY_PRODUCTS_DEV:
        if a not in ('portal','crm'):
            content=content.replace('Portal do cliente',escape(name91(a)))
""")
    # Alguns navegadores enviam Origin nulo ao recarregar um POST.
    # Não substituir a resposta por sucesso, criar cookie ou processar o POST de novo.
    send = "        self.send_response(303 if mode=='redirect' else code)"
    s = once(s, send, """        if code==403 and self.command in ('GET','POST'):
            denied_product=deniedEntryDev(self.headers.get('Host'),self.path)
            if denied_product:
                result,mode,cc=restartEntry677(denied_product)
""" + send)
    compile(s, 'conta-dev', 'exec')
    return s.encode()


def probe_http(destinations, enhanced=True):
    import re
    def request(app, path, origin=None, payload=None, status=200):
        host = app+'-dev.imaginecomunica.com.br'
        cmd = ['curl','-qsS','--max-time','8','--noproxy','*','--resolve',host+':443:127.0.0.1',
               '--write-out','%{http_code}','https://'+host+path]
        if payload is not None:
            cmd.extend(['-H','Origin: '+origin,'--data-binary','@-'])
        data = subprocess.check_output(cmd, input=payload, timeout=10)
        require(data[-3:]==str(status).encode(), app+' '+path+' status '+str(data[-3:]))
        return data[:-3]

    for name in destinations:
        origin = 'https://'+name+'-dev.imaginecomunica.com.br'
        path = '/via-conta/entrar/'+name
        start = request(name, '/via-conta/entrar')
        key = re.search(br'name="chave" value="([0-9a-f]{64})"', start)
        require(key and path.encode() in start, 'Entrada ausente '+name)
        payload = b'chave='+key[1]
        form = request('whatsapp', path, origin, payload)
        require(b'expired677' in form and b'id="signin"' in form, 'Login ausente '+name)
        screens = [request('whatsapp', path)]
        if enhanced:
            screens += [request('whatsapp', path, origin, payload),
                        request('whatsapp', path, 'null', b'chave='+b'0'*64, 403)]
        for screen in screens:
            require(b'data-entry677' in screen and b'id="signin"' not in screen and
                    key[1] not in screen and b'<script' not in screen and
                    (origin+'/via-conta/entrar').encode() in screen, 'Reinício inválido '+name)
        print('HTTPS conferido',name,flush=True)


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


def release(action, scope, ops, env_flag):
    destinations = allowed(scope)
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
    backup = ops / 'links24.before'
    with (x.D/'lock').open('a') as lock, (ops/'cliente52/qa/lock').open('a') as qa:
        for fd in (lock, qa):
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        active = path.read_bytes()
        base = check_permissions(backup).read_bytes() if backup.exists() else active
        require(b'def centralAdminDev(' in base and b'def render25(' in base and b'R106' in base and b'def site81(path,nonce):' in base, 'Base Dev não reconhecida')
        require(b'professionalsPilot' in base, 'Laboratório Dev ausente')
        require(base==integrate(check_permissions(ops/"entradaProdutos.before").read_bytes(),scope).replace(b"store24()",b"openPanel24()"),"Base inesperada")
        k=b"[\x27comercial\x27]"
        updated=once(base,b"ORIGIN"+k,b"ORIGINS56"+k)
        require(active in (base,updated), 'A versão ativa foi alterada')
        installed = active == updated
        print('Atual',digest(active),'candidato',digest(updated),flush=True)
        if installed and action != 'back': probe_http(destinations)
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
        if action != 'back':
            script += f"""assert g['ENTRY_PRODUCTS_DEV']=={destinations!r}
assert "professionalsPilot" in g
import inspect,tempfile,pathlib
assert len(inspect.signature(g["openPanel24"]).parameters)==0
assert len(inspect.signature(g["store24"]).parameters)==4
with tempfile.TemporaryDirectory() as t:
    g["DB"]=pathlib.Path(t)/"qa.db"
    with g["closing"](g["openPanel24"]()) as db:
        for app in ("sites","seo","universidade","performance"):
            assert not g["all24"](db,("teste","demo",app))
            page=g["workspace24"](db,("teste","demo",app),dict(),lambda *a:"")
            assert g["ORIGINS56"]["comercial"]+"/social/" in str(g["box24"](app,page))
for dest in g['ENTRY_PRODUCTS_DEV']:
    screen,nonce,cc=g['restartEntry677'](dest)
    assert nonce and cc is None and 'data-entry677' in screen
    assert g['ORIGIN'][dest]+'/via-conta/entrar' in screen and '<script' not in screen
    assert 'expired677' in g['login'](dest,'1'*64)[0]
    assert g['deniedEntryDev'](g['ORIGIN']['whatsapp'][8:],'/via-conta/entrar/'+dest)==dest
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
            probe_http(destinations if expect_latest else ORIGINAL, enhanced=expect_latest)
        transition(active, target, action == 'apply', path.read_bytes, lambda data: ns['new106'](path,data),
                   x.ns['restart'], health, verify_http)
        print('Entrada Dev OK' if action == 'apply' else 'Versão anterior OK')


if __name__ == '__main__':
    try:
        require(len(sys.argv)==3, 'Informe ação e escopo')
        release(sys.argv[1], sys.argv[2], Path('/var/lib/imagine-ops'), Path('/etc/imagine-marketing56/active'))
    except Exception as e:
        print(type(e).__name__, str(e)[:120] if type(e) in (RuntimeError, ValueError) else 'Conferir ambiente Dev')
        sys.exit(1)
