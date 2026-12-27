"""Origem HTTPS dedicada à Imagine Admin Dev. Sem credenciais nem publicação de produtos."""
import fcntl
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
D = Path('/var/lib/imagine-ops/admin110')
HOST = 'admin-dev.imaginecomunica.com.br'
CERT = 'imagine-admin-dev'
LIVE = Path('/etc/letsencrypt/live')/CERT
ROOT = Path('/var/www/imagine-admin-dev-acme')
CONF = Path('/etc/nginx/conf.d/imagine-admin-dev.conf')
HOOK = Path('/etc/letsencrypt/renewal-hooks/deploy/imagine-admin-dev')
HOOK_TEXT = """#!/bin/sh
set -eu
[ "$RENEWED_LINEAGE" = "/etc/letsencrypt/live/imagine-admin-dev" ] || exit 0
[ "$(cat /etc/imagine-marketing56/active)" = dev ] || exit 0
/usr/sbin/nginx -t && /usr/bin/systemctl reload nginx
"""
HTTP = """# Imagine Admin Dev | arquivo exclusivo
server {
    listen 80;
    server_name admin-dev.imaginecomunica.com.br;
    if ($host != admin-dev.imaginecomunica.com.br) { return 404; }
    server_tokens off;
    access_log off;
    location ^~ /.well-known/acme-challenge/ {
        root /var/www/imagine-admin-dev-acme;
        default_type text/plain;
        try_files $uri =404;
    }
    location / {
        if ($request_method != GET) { return 405; }
        return 301 https://admin-dev.imaginecomunica.com.br/;
    }
}
"""
TLS = HTTP+"""
server {
    listen 443 ssl;
    server_name admin-dev.imaginecomunica.com.br;
    if ($host != admin-dev.imaginecomunica.com.br) { return 404; }
    if ($ssl_server_name != $host) { return 404; }
    server_tokens off;
    access_log off;
    ssl_certificate /etc/letsencrypt/live/imagine-admin-dev/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/imagine-admin-dev/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    client_max_body_size 64k;
    client_body_buffer_size 65k;
    add_header X-Robots-Tag "noindex, nofollow" always;
    add_header Cache-Control "private, no-store" always;
    add_header X-Frame-Options DENY always;
    add_header X-Content-Type-Options nosniff always;
    # ROTAS AUTORIZADAS
    location / { return 404; }
}
"""


def require(ok, note):
    if not ok:
        raise RuntimeError(note)


def trusted(path):
    require(path.resolve() == path and path.stat().st_uid == 0 and not path.stat().st_mode & 0o022, 'Pasta ou arquivo inseguro')
    return path


def read(path):
    require(not path.is_symlink(), 'Link inesperado')
    return trusted(path).read_text() if path.exists() else None


def put(path, previous, data, mode=0o600):
    trusted(path.parent)
    require(read(path) == previous, 'Arquivo alterado durante a operação')
    if data is None:
        if previous is not None:
            path.unlink()
        return
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as fp:
            fp.write(data)
            os.fchmod(fd, mode)
            fp.flush()
            os.fsync(fd)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def reload_web():
    result = subprocess.run(['nginx', '-t'], capture_output=True)
    require(result.returncode == 0 and b'conflicting server name' not in result.stderr, 'Nginx recusou a configuração')
    subprocess.run(['systemctl','reload','nginx'], check=True, timeout=15)
    time.sleep(1)


def switch(previous, target):
    require(read(CONF) == previous, 'Configuração alterada')
    if previous == target:
        return
    put(CONF, previous, target)
    try:
        reload_web()
    except BaseException:
        put(CONF, target, previous)
        reload_web()
        raise


def guard():
    require(sys.flags.isolated and __debug__ and os.geteuid()==0 and HERE==D, 'Somente console Dev privado e Python isolado')
    os.umask(0o077)
    trusted(D.parent)
    trusted(D)
    require(read(Path('/etc/imagine-marketing56/active')).strip()=='dev','Exclusivo do ambiente Dev')
    trusted(D.parent/'conta107')
    require(hashlib.sha256(trusted(D.parent/'conta107/conferir.py').read_bytes()).hexdigest()=='2034cf13cbb571eddb32bbd09e96a961fcd3b89842baefe76834a0f255346a65','Revisar conferir.py')
    sys.path.insert(0, str(D.parent/'conta107'))
    from conferir import addresses
    ips = addresses(HOST)
    local = {i['local'] for j in json.loads(subprocess.check_output(['ip','-j','-4','addr'])) for i in j['addr_info']}
    require(ips==['85.17.188.240'] and ips==addresses(HOST.replace('admin-','sites-')) and ips[0] in local and
            ipaddress.ip_address(ips[0]).is_global, 'Confira A e AAAA na VPS Dev')
    print('DNS e IPv4 local conferidos', HOST, flush=True)


def static_test(path, tls=False):
    port, scheme = ('443','https') if tls else ('80','http')
    return subprocess.check_output(['curl','-qsS','--max-time','8','--noproxy','*',
            '--resolve', HOST+':'+port+':127.0.0.1', '-w','%{http_code}',scheme+'://'+HOST+path],timeout=10)


def cert():
    if not LIVE.exists():
        accounts = Path('/etc/letsencrypt/accounts/acme-v02.api.letsencrypt.org/directory')
        require(accounts.is_dir() and len(list(accounts.glob('*/regr.json')))==1, 'Conferir conta ACME existente')
        require(not Path('/etc/letsencrypt/renewal/imagine-admin-dev.conf').exists(), 'Conferir renovação anterior')
        result = subprocess.run(['certbot','certonly','--non-interactive','--webroot','-w',str(ROOT),
                                '--cert-name',CERT,'-d',HOST,'--keep-until-expiring'],
                                timeout=180, capture_output=True)
        require(result.returncode==0,'Certbot não emitiu o certificado. Confira o diagnóstico ACME.')
    cmd = ['openssl','x509','-in',str(LIVE/'fullchain.pem'),'-noout']
    out = subprocess.check_output(cmd+['-ext','subjectAltName'],text=True)
    require(re.findall(r'DNS:([^,\s]+)',out)==[HOST],'Conferir nomes no certificado')
    subprocess.run(cmd+['-checkend','604800'], check=True)
    subprocess.run(cmd+['-dates','-issuer'], check=True)


def stage():
    cfg = subprocess.check_output(['nginx','-T'],text=True)
    before = read(CONF)
    previous_hook = read(HOOK)
    require(previous_hook in (None,HOOK_TEXT) and before in (None,HTTP,TLS), 'Host já existente ou já em uso')
    require('include /etc/nginx/conf.d/*.conf;' in cfg and (before or HOST not in cfg), 'Conflito no Nginx')
    require(subprocess.run(['systemctl','is-active','--quiet','certbot.timer']).returncode==0,'Conferir renovação')
    if before is None:
        info=D/'origem-antes.json'
        if read(info) is None:
            put(info,None,json.dumps({'vhost':None,'hook':previous_hook,'certificado':LIVE.exists()},sort_keys=True))
        require(json.loads(read(info))['vhost'] is None, 'Conferir inventário inicial')
    trusted(Path('/var/www'))
    for folder in (ROOT, ROOT/'.well-known', ROOT/'.well-known/acme-challenge'):
        if not folder.exists():
            folder.mkdir()
            folder.chmod(0o755)
        trusted(folder)
    test = folder/('confere-'+os.urandom(12).hex())
    put(test,None,'imagine-admin-dev',0o644)
    try:
        if before is None:
            switch(None,HTTP)
        require(static_test('/.well-known/acme-challenge/'+test.name)==b'imagine-admin-dev200', 'Verificar webroot ACME')
        cert()
        if previous_hook is None:
            put(HOOK,None,HOOK_TEXT,0o700)
        switch(read(CONF),TLS)
        require(static_test('/',True).endswith(b'404'), 'Conferir HTTPS antes de ativar')
        print('HTTPS dedicado com renovação. Nenhum produto redirecionado.', flush=True)
    except BaseException:
        if read(CONF) in (HTTP,TLS):
            switch(read(CONF),before)
        if previous_hook is None and read(HOOK)==HOOK_TEXT and not LIVE.exists():
            put(HOOK,HOOK_TEXT,None)
        raise
    finally:
        test.unlink(missing_ok=True)


if __name__=='__main__':
    guard()
    with (D/'lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        stage()
