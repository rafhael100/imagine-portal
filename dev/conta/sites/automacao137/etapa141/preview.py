"""Ensaio autorizado e descartável. Recebe o Portal Dev em um processo de teste independente."""
import base64, ipaddress, json, os, re, secrets, socket, subprocess, tempfile, time
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

def check(ok):
    if not ok:raise RuntimeError('Prévia não confirmada')

def project(root,source,signer):
    # O Wrangler só recebe a chave pública e o módulo que serve as páginas.
    name='imagine-sites-piloto-'+secrets.token_hex(5)
    public=base64.b64encode(signer.public_key().public_bytes(
        serialization.Encoding.Raw,serialization.PublicFormat.Raw)).decode('ascii')
    config={'name':name,'main':'worker.mjs','compatibility_date':'2026-07-01','workers_dev':True,
        'preview_urls':False,'observability':{'enabled':False},'kv_namespaces':[{'binding':'PILOT'}],
        'vars':{'PILOT_NAME':name,'PUBLIC_KEY':public}}
    # O sufixo da conta de prévia só é informado depois do primeiro deploy.
    marker='host=env.PILOT_HOST'
    check(source.count(marker)==1)
    replacement=r"host=(u.hostname.split('.')[0]===env.PILOT_NAME&&/^[a-z0-9-]+\.[a-z0-9-]+\.workers\.dev$/.test(u.hostname))?u.hostname:null"
    payload=source.replace(marker,replacement)
    check(payload.count('x.end!==x.approvedAt+86400')==1)
    payload=payload.replace('x.end!==x.approvedAt+86400','x.end!==x.approvedAt+3600')
    (root/'worker.mjs').write_text(payload)
    (root/'wrangler.jsonc').write_text(json.dumps(config))
    return name,public

def isolated_env(root):
    # Sem cookies, configuração anterior, chaves de conta ou diretórios compartilhados.
    return dict(HOME=str(root),XDG_CONFIG_HOME=str(root/'config'),XDG_CACHE_HOME=str(root/'cache'),
        TMPDIR=str(root),PATH=os.defpath,CI='true',NO_COLOR='1',WRANGLER_SEND_METRICS='false',
        WRANGLER_LOG_PATH=str(root/'logs'))

def deploy(root,cli,name,runner=subprocess.run):
    check(cli.is_absolute() and cli.name=='wrangler')
    home=isolated_env(root)
    def command(args,timeout):
        opts=dict(cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                  env=home,text=True,timeout=timeout,errors='replace')
        try:res=runner([str(cli),*args],**opts)
        except (OSError,subprocess.SubprocessError):raise RuntimeError('Wrangler indisponível') from None
        if res.returncode:
            # Nunca reproduzir a saída bruta. Ela pode incluir o link privado de posse.
            if '429' in res.stdout:raise RuntimeError('Limite temporário do provedor. Não repetir agora.')
            raise RuntimeError('Wrangler não confirmou a prévia. Não repetir automaticamente.')
        return res.stdout
    version=command(['--version'],20)
    check(any(int(v)>=102 for v in re.findall(r'\b4\.(\d+)\.\d+\b',version)))
    started=int(time.time())
    output=command(['deploy','--temporary','--config','wrangler.jsonc'],180)
    hosts=set(re.findall(r'https://('+re.escape(name)+r'\.[a-z0-9-]{1,63}\.workers\.dev)(?=[/\s]|$)',output))
    check(len(hosts)==1)
    return hosts.pop(),started

def run_preview(g,flow,verify,worker,wrangler,*,approved=False):
    check(approved is True and __debug__ and g.get('__name__')=='qa' and g.get('ENV56')=='dev' and not g.get('PROD56'))
    check(os.geteuid()!=0)
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'etapa140'))
    from channel import Pilot140
    from rehearsal import isolated140
    class Preview(Pilot140):
        ttl=3600
    sk=Ed25519PrivateKey.generate()
    with tempfile.TemporaryDirectory(prefix='sites-piloto-') as tmp:
        folder=Path(tmp)
        name,public=project(folder,worker,sk)
        host,started=deploy(folder,Path(wrangler),name)
    ch=Preview(host,sk)
    del sk
    check(ch.public==public)
    until=time.monotonic()+90
    while True:
        try:
            ips={x[4][0] for x in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)}
            check(ips and all(ipaddress.ip_address(ip).is_global for ip in ips))
            ch.closed()
            break
        except (OSError,RuntimeError):
            if time.monotonic()>=until:raise RuntimeError('HTTPS da prévia pendente') from None
            time.sleep(4)
    # Admite somente endereços públicos já resolvidos neste ensaio e TLS na porta 443.
    isolated140(g,flow,verify,ch,lambda p:isinstance(p,tuple) and p[0] in ips and p[1]==443)
    check(len(ch.evidence)==3)
    return {'url':'https://'+host+'/','inicio_utc':started,'paginas':ch.evidence}
