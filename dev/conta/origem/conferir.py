"""Inventário somente leitura. Não exibe valores de sessão, parâmetros ou chaves."""
import ast
import hashlib
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys

HOST = 'conta-dev.imaginecomunica.com.br'
BASE = Path('/var/lib/imagine-ops')
FLAG = Path('/etc/imagine-marketing56/active')
RELEASE = '6431db7c54c4a6cb219bbf9f2bebb16cece5eeb53387aba8e1014924021e513d'


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe(p):
    check(p.resolve() == p and p.stat().st_uid == 0 and not p.stat().st_mode & 0o022, 'Permissões inesperadas')
    return p


def ops():
    check(sys.flags.isolated and __debug__ and os.getuid() == 0, 'Use python3 -IB como administrador no Dev')
    check(safe(FLAG).read_text().strip() == 'dev', 'Exclusivo do Dev')
    safe(BASE)
    safe(BASE/'cliente106')
    old = safe(BASE/'cliente106/release106.py')
    check(digest(old.read_bytes()) == RELEASE, 'Conferir o instalador local')
    code, sep, _ = old.read_text().rpartition("with (x.D/'lock').open")
    check(sep and 'def new106(' in code, 'Primitivas indisponíveis')
    ns = {'__name__': 'qa_conta', '__file__': str(old)}
    exec(code, ns)
    return ns


def addresses(host):
    try:
        return sorted({e[4][0] for e in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)})
    except socket.gaierror:
        return []


def dns():
    for name in (HOST, HOST.replace('conta-', 'sites-')):
        print(name, addresses(name))
    if shutil.which('dig'):
        zone = HOST.partition('.')[2]
        def resolve(server, domain, kind):
            cmd = ['dig', '+tries=1', '+timeout=3', '+short', domain, kind]
            return subprocess.check_output(cmd+(['@'+server] if server else []), timeout=6, text=True).splitlines()
        ns = resolve('', zone, 'NS')
        for server in ns[:4]:
            if re.fullmatch(r'[a-zA-Z0-9.-]+[.]', server):
                print(server, 'A / AAAA', *(resolve(server, HOST, k) for k in ['A','AAAA']))


def nginx():
    conf = subprocess.check_output(['nginx', '-T'], text=True)
    print('Host configurado', HOST in conf, 'sites-enabled', '/etc/nginx/sites-enabled/*' in conf,
          'conf.d', '/etc/nginx/conf.d/*.conf' in conf, 'certbot', shutil.which('certbot'))
    print('Certificado dedicado', Path('/etc/letsencrypt/live/imagine-conta-dev/fullchain.pem').is_file(),
          'opções TLS', Path('/etc/letsencrypt/options-ssl-nginx.conf').is_file())
    for group, pattern in [
        ('socket', r'unix:/run/[-a-zA-Z0-9_./]*conta[-a-zA-Z0-9_./]*\.sock'),
        ('upstream', r'proxy_pass http://127\.0\.0\.1:18087\b'),
        ('limites', r'limit_req zone=[a-zA-Z0-9_-]+[^;\n]{0,55};'),
        ('auth', r'location (?:[=^~* ]*)/atendimento/(?:session|login|mfa/challenge)?\s*\{'),
        ('ACME', r'location [\^~ ]*/\.well-known/acme-challenge/?\s*\{')]:
        print(group, sorted(set(re.findall(pattern, conf)))[:6])
    for unit in ['imagine-conta21', 'nginx', 'certbot.timer']:
        print(unit, subprocess.run(['systemctl','is-active',unit],capture_output=True,text=True).stdout.strip())


def layout(source):
    print('Base', digest(source))
    code = source.decode()
    attrs = ['app==WA','posted(WA)','ORIGIN[WA]',"ORIGIN['whatsapp']","' '.join(ORIGIN.values())",
             'ORIGIN.items()', 'ORIGIN[target]', 'form(WA,', 'app in ORIGIN', 'ORIGINS56']
    rows = code.splitlines()
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.FunctionDef) and node.name in (
                'do_GET','page','form','redeem103','route103','logout104','deniedEntryDev','login'):
            part = '\n'.join(rows[node.lineno-1:node.end_lineno])
            print(node.name, node.lineno, *(a+'='+str(part.count(a)) for a in attrs if a in part))
    print('Templates', *(k+'='+str(code.count(k)) for k in
              ('/atendimento/session','/atendimento/login','/atendimento/mfa/challenge','confirmar','/via-conta/entrar/')))
    line = next(r for r in rows if r.startswith('SSO91='))
    tmpl = ast.literal_eval(line.split('=',1)[1])
    print('Rotas de login', sorted(set(re.findall(r'/(?:atendimento/|via-conta/|entrar)[a-z0-9/-]*', tmpl))))


if __name__ == '__main__':
    ns = ops()
    dns()
    nginx()
    layout(ns['x'].code.read_bytes())
