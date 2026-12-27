"""Entradas públicas do Dev. Não modifica credenciais, vínculos, cookies nem permissões."""
from pathlib import Path
import sys,os,re,hashlib,fcntl,traceback,runpy,inspect,time
from urllib.parse import urlsplit
css124='/* Imagine · acesso à central. Somente o formulário de entrada. */\nhtml body main.center.login:has(>form.panel.login-card){\n --ink124:#18263c;--accent124:#f9941d;--pad124:clamp(28px,5vw,68px);\n display:grid;grid-template-columns:minmax(0,525px) minmax(0,564px);\n grid-template-rows:minmax(674px,auto);justify-content:center;align-content:center;\n min-height:100vh;min-height:100svh;width:100%;max-width:none;height:auto;\n background:radial-gradient(circle at 10% 0%,#fff4e5,transparent 50%),#f5f7fa;\n margin:0;box-sizing:border-box;padding:32px;gap:0;color:var(--ink124);\n font:16px/1.5 system-ui,-apple-system,sans-serif;isolation:isolate;overflow:visible\n}\nmain.center.login:has(>form.panel.login-card)::before{\n content:"Atendimento em\\A um só lugar.";white-space:pre-line;align-self:stretch;\n grid-area:1/1;box-sizing:border-box;padding:94px 8% 0;\n font:750 clamp(33px,3.25vw,45px)/1.09 system-ui,sans-serif;letter-spacing:-.04em;color:#fff;\n background:url("@@FACE@@") center 90% / min(85%,410px) auto no-repeat,\n radial-gradient(ellipse at 48% 76%,#2c4a74,transparent 62%),linear-gradient(120deg,#192c46,#111d32);\n border-radius:28px 0 0 28px;text-align:left\n}\nmain.center.login:has(>form.panel.login-card)::after{\n content:"✦   Imagine    ·    WhatsApp";white-space:pre;\n grid-area:1/1;align-self:start;margin:40px 8%;font-weight:700;color:#ffd49c;font-size:14px\n}\nhtml body main.center.login>form.panel.login-card{\n grid-area:1/2;width:100%;max-width:none;min-width:0;align-self:stretch;justify-self:stretch;\n box-sizing:border-box;margin:0;background:#fff;box-shadow:0 22px 66px #14253b0b;\n border:1px solid #e6eaf0;border-left:0;border-radius:0 28px 28px 0;\n display:flex;align-items:stretch;justify-content:center;flex-direction:column;gap:14px;\n padding:40px var(--pad124);text-align:left;color:var(--ink124);overflow-wrap:anywhere\n}\nmain.center.login>form.panel.login-card .brand{margin:0 0 8px;background:url("@@LOGO@@") left center/132px auto no-repeat;min-height:40px}\nmain.center.login>form.panel.login-card .brand>*{opacity:0}\nmain.center.login>form.panel.login-card h1{margin:0;font:750 clamp(30px,2.6vw,38px)/1.13 system-ui;letter-spacing:-.04em;color:var(--ink124)}\nmain.center.login>form.panel.login-card p:not([role]):not([class]){font-size:16px;color:#526278;line-height:1.45;margin:-3px 0 10px}\nmain.center.login>form.panel.login-card label{font:650 14px/1.45 system-ui;display:grid;gap:6px;margin:0;min-width:0}\nmain.center.login>form.panel.login-card input{height:49px;width:100%;min-width:0;box-sizing:border-box;font:400 16px system-ui;border-radius:12px;border:1px solid #cfd6de;padding:0 13px}\nmain.center.login>form.panel.login-card button{border-radius:12px;min-height:48px;font:700 15px system-ui;padding:11px 12px;height:auto;cursor:pointer}\nmain.center.login>form.panel.login-card button:not(.ghost){color:#20180f;background:var(--accent124);border:1px solid var(--accent124)}\nmain.center.login>form.panel.login-card button:not(.ghost):hover{background:#ffab45}\nmain.center.login>form.panel.login-card button.ghost{background:#fff;border:1px solid #d3dae4;color:#1d3048}\nmain.center.login>form.panel.login-card :is(button,a):disabled{opacity:.6;cursor:wait}\nmain.center.login>form.panel.login-card a{font:650 15px system-ui;min-height:44px;display:flex;justify-content:center;align-items:center;text-align:center;color:#894100;text-decoration:underline;text-underline-offset:4px}\nmain.center.login>form.panel.login-card :is(input,button,a):focus-visible{outline:3px solid #a24900;outline-offset:2px}\n@media(max-width:880px){\n html body main.center.login:has(>form.panel.login-card){grid-template-columns:minmax(0,522px);grid-template-rows:auto auto;padding:18px;--pad124:clamp(18px,6vw,38px)}\n main.center.login:has(>form.panel.login-card)::before{content:"";min-height:92px;padding:0;background-position:right 10px center,center,center;background-size:96px auto,cover,cover;border-radius:22px 22px 0 0}\n main.center.login:has(>form.panel.login-card)::after{margin:0 0 0 var(--pad124);align-self:center;font-size:13px}\n html body main.center.login>form.panel.login-card{grid-area:2/1;border:1px solid #e6eaf0;border-top:0;border-radius:0 0 22px 22px;padding:24px var(--pad124) 18px;gap:12px}\n main.center.login>form.panel.login-card .brand{background-size:109px auto;margin:0;min-height:32px}\n main.center.login>form.panel.login-card h1{font-size:clamp(26px,5.7vw,31px)}\n}\n@media(max-width:370px){\n html body main.center.login:has(>form.panel.login-card){padding:10px}\n main.center.login:has(>form.panel.login-card)::after{font-size:12px}\n main.center.login:has(>form.panel.login-card)::before{background-size:77px auto,cover,cover;min-height:77px}\n}\n'
asset='/imagine-entrada-124.css'
def web124(src,wa,domain):
    def only(x,key,value):
        assert x.count(key)==1,key[:23]
        return x.replace(key,value,1)
    def route(x,needle,token,new,host):
        i=x.index(needle)
        assert x.count(needle)==1 and x.rfind('server_name '+host+'-dev.'+domain+';',0,i)>x.rfind('server {',0,i)
        j=x.rindex(token,0,i)
        k=x.index("';",i)+2
        assert x[j:k].count('return 200')==1 and x[j:k].count('<!doctype html>')==1 and k-j<2600
        return x[:j]+new+x[k:]
    src=route(src,'<title>Imagine Sites</title>',"return 200 '<!doctype html>",'return 303 /via-conta/painel;','sites')
    src=route(src,'<title>Imagine Agentes de IA</title>',"return 200 '<!doctype html>",'return 303 /cliente;','agents')
    tls=list(re.finditer(r'(?m)^[ \t]*server_name[ \t]+portal-dev[.]'+re.escape(domain)+r'[ \t]*;',src))
    assert len(tls)==1
    idx=tls[0].start()
    part=src[idx:src.index('listen 443',idx)]
    fallback='location / { include /etc/nginx/snippets/imagine-preview.conf; }'
    assert part.count(fallback)==1 and 'location = / {' not in part
    # A regra é exclusiva do servidor TLS do Portal. Não se aplica a links com
    # parâmetros, outros métodos ou documentos nos blocos de prévia.
    assert 'entrada124' not in src and 'imagine-portal-' in part
    direct='''
    set $entrada124 "$request_method:$request_uri";
    if ($entrada124 ~ "^(GET|HEAD):/$") { return 303 "/contratar/#inicio"; }
'''
    src=src[:tls[0].end()]+direct+src[tls[0].end():]
    root='location / { proxy_set_header'
    pos=wa.index(root)
    assert wa.count(root)==1 and 'server_name whatsapp-dev.'+domain+';' in wa[:pos] and 'listen 443' in wa[:pos] and 'location = / {' not in wa
    proxy=wa[pos+len('location / {'):wa.index('}',pos)]
    assert 'proxy_pass http://127.0.0.1:' in proxy and 'proxy_set_header' in proxy and not re.search('sub_filter|Accept-Encoding|[{}]',proxy)
    if not re.search(r'proxy_pass http://127[.]0[.]0[.]1:[0-9]+;\s*$',proxy):raise ValueError('proxy')
    extra='''location = /imagine-entrada-124.css {
    alias /var/www/imagine-entrada-124.css;
    default_type text/css;
}
'''
    for path in ('/','/entrar'):
        extra+=f'''location = {path} {{
    proxy_set_header Accept-Encoding "";
    sub_filter_once on;
    sub_filter '</head>' '<link rel="stylesheet" href="/imagine-entrada-124.css"></head>';
    {proxy}
}}
'''
    wa=wa[:pos]+extra+wa[pos:]
    return src,wa
def social124(src):
    target='    navigation122(globals())\n'
    assert src.count(target)==1
    patch="""
    def entry124(html):
        marker="if(!a)return login();"
        assert html.count(marker)==1
        # O modo automático só se aplica à entrada direta. Retorno da Meta, planos,
        # erros de API e navegação interna mantêm o comportamento anterior.
        return html.replace(marker,"""+repr("""if(!a){
  if(!fin&&!sales&&location.pathname==='/social/'&&!location.search&&!location.hash){
    const key='direct124.'+(admin?'team':'client');
    try{
      const now=Date.now(),last=Number(sessionStorage.getItem(key)||0);
      if(now-last>120000){
        sessionStorage.setItem(key,String(now));
        location.replace(admin?'/imagine-admin/?abrir=social':'/via-conta/entrar?social=1');return;
      }
    }catch(_){}
  }
  return login()
 }
 try{sessionStorage.removeItem('direct124.'+(admin?'team':'client'))}catch(_){}""")+""",1)
    globals()['PAGE74']=entry124(globals()['PAGE74'])
"""
    return src.replace(target,target+patch,1)
def setup124():
    assert sys.flags.isolated and __debug__ and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
    path=Path.cwd()/'entry124.py'
    assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='63a80f9766be25f2738d8d7adb0d451508f0930155602efc18305c0b93028858'
    e=runpy.run_path(str(path))
    return e,e['setup']()
def qa124(g):
    assert g['ENV56']=='dev' and not g['PROD56'] and len(g['PROJECT48'])==10
    html=g['PAGE74']
    assert html.count("location.replace(admin?'/imagine-admin/?abrir=social':'/via-conta/entrar?social=1')")==1
    assert "location.pathname==='/social/retorno'" in html
    assert 'data-return122' in html
    assert "if(sales)return intro()" in html
    print('CHECK Social, retorno e login OK')
def main124(mode):
    assert mode in ('plan','apply','verify','back')
    e,(m,paths,domain,get)=setup124()
    cwd=Path.cwd()
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    locks=[]
    for q in [cwd/'lock118',Path('/var/lib/imagine-ops/conta107/lock'),Path('/var/lib/imagine-ops/cliente52/qa/lock')]:
        f=private(q).open('a');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
    paths.append(private(Path('/opt/imagine-conta21/api.py')))
    public=Path('/var/www')/asset[1:]
    assert private(public.parent) and not public.is_symlink()
    backups=[cwd/(p.name+'.before124') for p in paths]
    digest=lambda s:hashlib.sha256(s).hexdigest()
    old=[private(b).read_bytes() if b.exists() else p.read_bytes() for b,p in zip(backups,paths)]
    for b,expect in zip(old,['0b29eb290fb1','82ab780f001a','53cb60050775b5d7']):
        print('BASE',digest(b)[:18],flush=True)
        assert digest(b).startswith(expect)
    ng,wa=web124(old[0].decode(),old[1].decode(),domain)
    app=social124(old[2].decode())
    compile(app,'app','exec')
    new=[x.encode() for x in [ng,wa,app]]
    now=[p.read_bytes() for p in paths]
    assert now==old or now==new
    if mode=='verify':assert now==new
    rpc('nginx','-t')
    c,h,b=get('conta','/via-conta/entrar/sites')
    pictures=e['images'](b)
    assert c==200 and len(pictures)==2 and len(pictures[0])>65000 and 2000<len(pictures[1])<30000
    css=css124.replace('@@FACE@@',pictures[0]).replace('@@LOGO@@',pictures[1]).encode()
    if public.exists():assert private(public).read_bytes()==css
    print('CHECK modelo oficial e estilos',len(css),flush=True)
    test="g={'__name__':'qa'}\nexec(compile("+repr(new[-1])+",'conta','exec'),g)\n"+inspect.getsource(qa124)+"\nqa124(g)\n"
    m['run118local'](test)
    def health(live):
        rpc('systemctl','is-active','--quiet','imagine-conta21.service','nginx.service')
        for k,path,dest in [('sites','/','/via-conta/painel'),('agents','/','/cliente'),('portal','/','/contratar/#inicio')]:
            c,h,b=get(k,path)
            loc=h.get('location','')
            print('CHECK',k,c,loc.endswith(dest),flush=True)
            if live:assert c==303 and loc in [dest,'https://'+k+'-dev.'+domain+dest]
            else:assert c==200
        for k,p in [('whatsapp','/'),('whatsapp','/entrar'),('whatsapp','/cadastro')]:
            c,h,b=get(k,p)
            print('CHECK',k,p,c,b.count(asset.encode()),flush=True)
            assert c==200 and b.count(asset.encode())==int(live and p!='/cadastro')
        if live:
            c,h,b=get('whatsapp',asset)
            assert c==200 and h.get('content-type','').startswith('text/css') and b==css
        for k in ['agents','portal']:
            c,h,b=get(k,'/social/')
            assert c==200 and (b'direct124.' in b)==live
        for k,p in [('admin','/imagine-admin/'),('comercial','/'),('crm','/'),('crm','/login'),('portal','/contratar/'),('agents','/cliente'),('sites','/via-conta/painel'),('seo','/'),('universidade','/'),('performance','/')]:
            c,h,b=get(k,p)
            print('CHECK',k,p,c,flush=True)
            if k in ('sites','seo','universidade','performance'):assert c==303 and '/via-conta/' in h['location']
            else:assert c==200
        print('CHECK entradas OK',flush=True)
    if mode!='back':health(now==new)
    if mode=='plan':return
    for b,s in zip(backups,old):
        if not b.exists() and now==old and mode=='apply':
            with b.open('xb') as f:f.write(s);f.flush();os.fsync(f.fileno())
        assert private(b).read_bytes()==s
    print('CHECK backups OK',flush=True)
    if mode=='verify' or (mode=='apply' and now==new):return
    target=old if mode=='back' else new
    if target==now:return
    pending=[];created=False;reloaded=False;restarted=False
    def restart():
        rpc('systemctl','restart','imagine-conta21.service')
        for n in range(16):
            time.sleep(1)
            try:
                if get('admin','/imagine-admin/')[0]==200:return
            except Exception:pass
        raise RuntimeError('conta')
    try:
        if mode=='apply' and not public.exists():
            with public.open('xb') as f:
                created=True;f.write(css);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),0o644)
        for i in (0,1):
            pending.append(i);write(paths[i],now[i],target[i])
        rpc('nginx','-t');print('CHECK nginx -t OK',flush=True)
        pending.append(2);write(paths[2],now[2],target[2]);restarted=True;restart()
        reloaded=True;rpc('systemctl','reload','nginx.service');time.sleep(2)
        health(mode!='back')
        if mode=='back' and private(public).read_bytes()==css:public.unlink()
    except BaseException:
        for i in reversed(pending):
            if paths[i].read_bytes()==target[i]:write(paths[i],target[i],now[i])
        if reloaded:rpc('nginx','-t');rpc('systemctl','reload','nginx.service')
        if restarted:restart()
        if created and public.exists() and public.read_bytes()==css:public.unlink()
        print('CHECK restaurado',flush=True)
        raise
if __name__=='__main__':
    try:main124(sys.argv[1]);print('R124',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-6:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        if hasattr(e,'stderr'):print('ponto',re.findall(rb'imagine-dev:[0-9]+|whatsapp-dev:[0-9]+|[a-z ]{5,30}directive',e.stderr or b'')[:2])
        sys.exit(1)
