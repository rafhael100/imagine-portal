"""Inspeção de rotas conhecidas no Dev. Não grava páginas nem cookies."""
from pathlib import Path
import re,sys,os,hashlib,subprocess,runpy,base64
def setup():
    assert sys.flags.isolated and __debug__ and os.geteuid()==0
    os.umask(0o077)
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    path=cwd/'r118.py'
    assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='b3ee5cd79982f10d31382fdb11368c88924543a862d125455a6f5805a2090dca'
    m=runpy.run_path(str(path))
    private=m['trusted118'];rpc=m['call118']
    paths=[private(Path('/etc/nginx/sites-available')/n) for n in ['imagine-dev','whatsapp-dev']]
    assert all((Path('/etc/nginx/sites-enabled')/p.name).resolve()==p for p in paths)
    domain=private(cwd/'origens.txt').read_text().split()[0].split('.',1)[1]
    assert re.fullmatch('[a-z0-9.]+',domain)
    def get(k,path='/'):
        host=k+'-dev.'+domain
        p=rpc('curl','-qsS','-D','-','--noproxy','*','--resolve',host+':443:127.0.0.1','--max-time','9','https://'+host+path)
        h,_,body=p.partition(b'\r\n\r\n')
        fields={k.lower():v.strip() for k,v in (s.split(':',1) for s in h.decode('latin1').splitlines()[1:] if ':' in s)}
        return int(h.split()[1]),fields,body
    return m,paths,domain,get
def images(b):
    return [t.decode() for t in re.findall(rb'data:image/(?:png|webp|jpeg);base64,[A-Za-z0-9+/=]{400,}',b)]
def preflight():
    m,paths,domain,get=setup()
    rpc=m['call118'];rpc('nginx','-t')
    print('sub',b'http_sub_module' in subprocess.run(['nginx','-V'],capture_output=True).stderr)
    for p in paths:
        s=p.read_text()
        print('BASE',p.name,hashlib.sha256(s.encode()).hexdigest())
        for k in ('sites','agents','portal','whatsapp'):
            print(k,'blocks',len(re.findall(r'server_name\s+'+k+r'-dev[.]',s)))
        print('anchors',*[s.count(x) for x in ('location = / {','<title>Imagine Sites</title>','<title>Imagine Agentes de IA</title>','location / { include /etc/nginx/snippets/imagine-preview.conf; }','location / { proxy_set_header','</head>','sub_filter ')])
    for k,p in [('sites','/'),('agents','/'),('portal','/'),('portal','/social/'),('agents','/social/'),('whatsapp','/'),('whatsapp','/entrar'),('whatsapp','/cadastro'),('conta','/via-conta/entrar/sites'),('sites','/via-conta/painel'),('agents','/cliente'),('portal','/contratar/'),('crm','/login')]:
        c,h,b=get(k,p)
        print(k,p,c,len(b),b.count(b'</head>'),[len(x) for x in images(b)][:6])
        if k=='whatsapp' and p=='/':
            print('CSP',[x[:80] for x in h.get('content-security-policy','').split(';') if re.match(' *(style-src|img-src|default-src)',x)])
        if p=='/social/':
            for pat in [b'function login(){',b'admin?',b'if(!a)return login()',b'social=1',b'const href=admin?',b'Imagine Admin',b'function render(){',b'location.replace',b'!!admin']:
                print('SOC',pat,b.count(pat))
if __name__=='__main__':preflight()
