"""Dev | Entrada do WhatsApp, com Faísca durante a espera. Login e cookies preservados."""
from pathlib import Path
import os,sys,hashlib,runpy,fcntl,time,traceback

def style136(base,domain):
    # O mesmo recurso local, reaproveitado pela abertura e pelo login nativo.
    import re
    blocks=re.findall(r"    set \$visual124_(\d+) '([^']*)';",base)
    assert blocks and len(blocks)%2==0
    half=len(blocks)//2
    assert blocks[:half]==blocks[half:]
    img=re.search(r'url\("(data:image/(?:png|jpeg|webp);base64,[a-zA-Z0-9+/=]{65000,})"\)', ''.join(x[1] for x in blocks[:half]))
    assert img
    return """
<style id="inicio136">
body>footer:has(a[href="/atendimento/revisao"]){display:none!important}
body:has(#app main.login form.login-card) > footer:has(a[href="/atendimento/revisao"]){display:block!important;background:#f5f7fa}
body>footer a[href="/atendimento/revisao"]{font:13px system-ui;color:#5c6570}
#abrir136{display:none;box-sizing:border-box}
#app:empty ~ #abrir136{display:grid;min-height:100vh;min-height:100svh;place-content:center;justify-items:center;gap:12px;
font:16px/1.45 system-ui,sans-serif;color:#202630;text-align:center;padding:20px;background:radial-gradient(ellipse at 50% 39%,#fff6e9,transparent 55%),#f7f8fa}
#abrir136 img{width:clamp(108px,22vw,155px);height:auto;max-height:170px;object-fit:contain}
#abrir136 b{font-size:clamp(19px,4.5vw,24px);letter-spacing:-.035em}
#abrir136 small{font-weight:700;letter-spacing:.09em;color:#87500d;text-transform:uppercase}
#abrir136 i{width:118px;height:4px;border-radius:30px;overflow:hidden;background:#f4dfc3}
#abrir136 i:after{content:"";display:block;width:51%;height:100%;border-radius:30px;background:#f9941d;animation:move136 1s ease-in-out infinite alternate}
#abrir136 nav{visibility:hidden;animation:slow136 0s 10s forwards;display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-top:7px}
#abrir136 a{color:#263040;font-weight:650;padding:11px 16px;border:1px solid #d1d6df;border-radius:12px;background:#fff;text-decoration:none}
#abrir136 a:first-child{background:#f9941d;color:#211a12;border-color:#f9941d}
#abrir136 a:focus-visible{outline:3px solid #974719;outline-offset:2px}
@keyframes move136{to{transform:translateX(97%)}}
@keyframes slow136{to{visibility:visible}}
@media(prefers-reduced-motion:reduce){#abrir136 i:after{animation:none;width:100%}}
</style>""", """<section id="abrir136" aria-label="Imagine WhatsApp"><img src="@@PIC@@" alt="Faísca"><small>Imagine · WhatsApp</small><b role="status">Estou abrindo sua central…</b><i aria-hidden="true"></i><nav aria-label="Se a central demorar"><a href="/entrar">Tentar novamente</a><a href="https://portal-dev.@@HOST@@/contratar/#aplicativos">Voltar ao Portal</a></nav><noscript>Ative o JavaScript para abrir a central.</noscript></section>""".replace('@@HOST@@',domain).replace('@@PIC@@',img[1])

def shell136(base,domain):
    css,html=style136(base,domain)
    assert not any(x in css+html for x in ("'","$","\\"))
    lines=[]
    for name,s,tag in [('style',css,'</head>'),('entry',html,'<div id="app"></div>')]:
        keys=[]
        for i in range(0,len(s),2350):
            key='$'+name+'136_'+str(i//2350)
            lines.append("    set "+key+" '"+s[i:i+2350].replace('\n',r'\n')+"';")
            keys.append(key)
        add=''.join(keys)
        if name=='style':
            assert base.count("$visual124_0$visual124_1")==2
            base=base.replace("$visual124_0$visual124_1",add+"$visual124_0$visual124_1")
        else:
            lines.append("    sub_filter '"+tag+"' '"+tag+add+"';")
    lines.append("""    sub_filter 'Meta App Review · Test access' 'Acesso para revisão da Meta';""")
    assert base.count('sub_filter_once on;')==2 and 'inicio136' not in base
    return base.replace('sub_filter_once on;','sub_filter_once on;\n'+'\n'.join(lines)),css,html

def main(mode):
    assert mode in ('plan','apply','verify','back')
    assert sys.flags.isolated and __debug__ and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
    p=Path.cwd()/'r128.py'
    assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='213a8806f853af4437df656331b994187ca45b0dd9bd017c87e7b4523efca934'
    prev=runpy.run_path(str(p))
    v,(e,(m,paths,domain,get))=prev['setup128']()
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    lock=private(Path.cwd()/'lock118').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    base=private(Path.cwd()/'wa.before128').read_text()
    assert hashlib.sha256(base.encode()).hexdigest().startswith('e365bdc94ab')
    assert 'server_name whatsapp-dev.'+domain+';' in base
    configure=prev['wa128']
    src=private(Path.cwd()/'r131.py')
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='4c015ad55ad68334870442e56ddf6c44bc5bb421456e726a4f0c455c160d6353'
    standard=runpy.run_path(str(src))['menu131'](prev['fragment'])
    oldfile=private(Path.cwd()/'r133.py')
    assert hashlib.sha256(oldfile.read_bytes()).hexdigest()=='c94b51474021a70a8f8987dc9f4a1fa42b0a42e846dc4c00fb0a687a89a0cf68'
    standard=runpy.run_path(str(oldfile))['menu133'](standard)
    last=private(Path.cwd()/"r134.py")
    assert hashlib.sha256(last.read_bytes()).hexdigest()=="0c41a5e37a4dfff883eb9819a53cb5329e111b01420b2acab4247943dde564d3"
    menu134=runpy.run_path(str(last))["menu134"]
    configure.__globals__['fragment']=menu134(standard)
    old,ui=configure(base,domain)
    new,css,html=shell136(old,domain)
    assert old!=new and new.count('function finder134')==2
    before=old.encode();next_version=new.encode()
    path=paths[1]
    snapshot=Path.cwd()/'wa.before136'
    current=private(path).read_bytes()
    assert current in (before,next_version)
    if mode=='verify':assert current==next_version
    def check(want):
        assert path.read_bytes()==want
        rpc('nginx','-t')
        rpc('systemctl','is-active','--quiet','imagine-conta21.service','nginx.service')
        for u in ('/','/entrar','/cadastro'):
            code,h,b=get('whatsapp',u)
            assert code==200
            if u!='/cadastro':
                assert b.count(ui.encode())==1
                assert b.count(b'<div id="app"></div>')==1
                if u=='/entrar':assert b.count(b'<a href="/atendimento/revisao"')==1
                if want==next_version:
                    assert b.count(html.encode())==b.count(css.encode())==1 and b'Meta App Review' not in b
                    assert b.index(css.encode())<b.index(b'<body>')<b.index(html.encode())
                else:assert b'abrir136' not in b
                assert b.count(v['asset'].encode())==1
            else:assert b'imagine-c128' not in b
        for k,u in [('portal','/contratar/'),('performance','/cliente-performance/'),('admin','/imagine-admin/'),('crm','/login'),('portal','/social/'),('agents','/cliente'),('comercial','/'),('sites','/cliente-sites/'),('seo','/'),('universidade','/')]:
            assert get(k,u)[0]==(303 if k in ('seo','universidade') else 200)
        print('CHECK entrada, menu e rotas Dev OK')
    check(current)
    if mode=='plan':return
    if mode=='apply' and current==before and not snapshot.exists():
        with snapshot.open('xb') as b:b.write(before);b.flush();os.fsync(b.fileno())
    assert private(snapshot).read_bytes()==before
    print('CHECK backup OK')
    dest=before if mode=='back' else next_version
    if dest==current:return
    def reload():
        rpc('nginx','-t');rpc('systemctl','reload','nginx.service');time.sleep(2)
    try:
        write(path,current,dest)
        reload()
        check(dest)
    except BaseException:
        if path.read_bytes()==dest:
            write(path,dest,current)
            reload()
            check(current)
            print('CHECK restaurado')
        raise
if __name__=='__main__':
    try:main(sys.argv[1]);print('R136',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        sys.exit(1)
