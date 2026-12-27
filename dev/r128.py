"""Dev · navegação das áreas de cliente do CRM e WhatsApp. Não altera integrações, dados ou autorizações."""
from pathlib import Path
import os,sys,re,hashlib,runpy,traceback,time,fcntl,subprocess
fragment='<style id="imagine-c128">\n#app .shell>header:has(.back128){flex-wrap:wrap;gap:9px;min-height:68px;height:auto;padding-block:10px}\n#app .shell>header .back128{display:inline-flex;align-items:center;gap:7px;order:-1;padding:9px 12px;font:650 14px/1.35 system-ui;text-decoration:none;border:1px solid #d9dce1;color:#192337;background:white;border-radius:10px;min-height:44px;box-sizing:border-box}\n.back128 svg{color:#994504;width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:2}\n#app .shell .account{max-width:100%;flex-wrap:wrap}#app .shell .account select{max-width:100%}\n#options128{font:14px/1.52 system-ui;width:min(510px,calc(100% - 26px));box-sizing:border-box;padding:clamp(17px,4vw,28px);border-radius:18px;border:1px solid #e1e4e8;color:#192337;background:white}\n#options128::backdrop{background:rgba(19,29,46,.55)}\n#options128 h2{font-size:23px;letter-spacing:-.03em;margin:6px 0 8px}\n#options128 p{color:#555f70;margin:5px 0 16px}\n#options128 a,#options128 button{display:flex;align-items:center;justify-content:center;border:1px solid #d6dae1;border-radius:10px;background:white;color:#192337;text-decoration:none;min-height:44px;margin-top:9px;font:650 14px system-ui;width:100%;cursor:pointer;box-sizing:border-box}\n#options128 a:first-of-type{background:#f9941d;border-color:#f9941d}\n#options128 a:hover,.back128:hover{box-shadow:0 0 0 2px #d98421}\n#options128 small{color:#844004;text-transform:uppercase;letter-spacing:.12em;font-weight:700}\n@media(max-width:650px){#app .shell>header .brand{margin-left:auto}#app .shell>header .back128{font-size:13px;padding:7px 10px}#app .shell>header .account{width:100%}}\n</style><script type="module">\n(()=>{\n const portal="@@PORTAL@@/contratar/#";\n const app=document.getElementById("app");\n if(!app)return;\n const purchase="Contratar e ampliar";\n const menu="nav.navigation";\n let dialog,owner,company;\n function refresh128(){\n   const bar=app.querySelector(".shell>header"),nav=app.querySelector(menu);\n   if(!bar||!nav||!bar.querySelector(".account")){close128();return}\n   if(!bar.querySelector(".back128")){\n     const a=document.createElement("a");a.href=portal+"aplicativos";a.className="back128";a.dataset.return122="portal";\n     a.innerHTML="<svg viewBox=\\"0 0 24 24\\" aria-hidden=\\"true\\"><path d=\\"M20 12H4m7-7-7 7 7 7\\"/></svg>Voltar ao Portal";\n     bar.prepend(a)\n   }\n   if(dialog&&(!owner?.isConnected||company!==bar.querySelector("#tenant")?.value))close128();\n   for(const b of nav.querySelectorAll("button:not(.directory)")){\n     const name=b.textContent.trim();\n     if(name==="Contratação"){b.textContent=purchase;b.dataset.offer128="yes";b.setAttribute("aria-haspopup","dialog")}\n     else if(name==="Plano e consumo")b.textContent="Consumo";\n     else if(name!==purchase&&b.hasAttribute("data-offer128")){delete b.dataset.offer128;b.removeAttribute("aria-haspopup")}\n   }\n   const usage=app.querySelector(".shell>.module .heading h1");\n   if(usage&&usage.textContent.trim()==="Plano e consumo")usage.textContent="Consumo"\n }\n function close128(){if(dialog){const d=dialog;dialog=null;d.close();d.remove()}}\n app.addEventListener("click",ev=>{\n   const hit=ev.target.closest("button[data-offer128]");\n   if(!hit||!hit.closest(menu)||hit.textContent.trim()!==purchase||!hit.isConnected)return;\n   ev.stopImmediatePropagation();ev.preventDefault();\n   close128();owner=hit;company=app.querySelector("#tenant")?.value;\n   const d=dialog=document.createElement("dialog");d.id="options128";d.setAttribute("aria-labelledby","title128");\n   d.innerHTML="<small>Imagine WhatsApp</small><h2 id=\\"title128\\">Contratar e ampliar</h2><p>Escolha um novo plano ou peça uma proposta para números adicionais, voz ou mudança de plano. Revise sua escolha no Portal antes de confirmar.</p>";\n   for(const [to,label] of [["ampliar/whatsapp","Nova contratação"],["consulta/whatsapp/adicional","Adicionais"],["consulta/whatsapp/upgrade","Upgrade"]]){\n     const a=document.createElement("a");a.href=portal+to;a.textContent=label;d.append(a)\n   }\n   const back=document.createElement("button");back.type="button";back.textContent="Voltar ao WhatsApp";back.onclick=close128;d.append(back);\n   document.body.append(d);\n   d.addEventListener("close",()=>{if(dialog===d)dialog=null;d.remove();if(hit.isConnected)hit.focus()},{once:true});\n   d.showModal()\n },true);\n app.addEventListener("change",e=>{if(e.target.id==="tenant")close128()},true);\n new MutationObserver(refresh128).observe(app,{childList:true,subtree:true,characterData:true});\n refresh128()\n})();\n</script>\n'
def crm128(s,portal):
    def one(x,y):
        nonlocal s
        if s.count(x)!=1:raise ValueError('ponto CRM '+str(len(x))+'/'+str(s.count(x)))
        s=s.replace(x,y,1)
    title="""($language==='en'?'Usage and plans':($language==='es'?'Consumo y planes':'Consumo e planos'))"""
    s=s.replace("$t('Plano e pedidos')",title)
    s=s.replace("'billing'=>"+title,"'billing'=>"+title)
    assert title in s
    one('<header><div class="identity">','''<header>@if(!$admin)
    <a class="back128" data-return122="portal" href="'''+portal+'''aplicativos"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4m7-7-7 7 7 7" stroke="#a94e04" stroke-width="2" fill="none"/></svg>{{ $say('Voltar ao Portal','Back to Portal','Volver al Portal') }}</a>
    @endif
    <div class="identity">''')
    i=s.index("@elseif($section==='billing')")
    j=s.index('<div class="duo">',i)
    k=s.index("@if($owner&&count($data['orders'])<50)",j)
    end=s.index('</tbody></table></div></section>',k)+len('</tbody></table></div></section>')
    assert end-i<5600 and "Uso do teste" in s[j:k] and '/pedidos' in s[k:end] and '@endif' in s[end:end+35]
    content=s[j:k].replace('Uso do teste','Consumo').replace('Trial usage','Usage').replace('Uso de prueba','Consumo')
    s=s[:i]+"@elseif($section==='billing')\n"+content+"""
    <section class="card offers128"><h2>{{ $say('Contratar e ampliar','Plans and add-ons','Contratar y ampliar') }}</h2>
    @if($owner)
    <p>{{ $say('Escolha um plano ou peça uma proposta para sua equipe. Revise a escolha no Portal antes de confirmar.','Choose a plan or request a quote. Review it in the Portal before confirming.','Elige un plan o solicita una propuesta. Revísala en el Portal antes de confirmar.') }}</p>
    <a class="btn" href="@@ROOT@@ampliar/crm">{{ $say('Nova contratação','New plan','Nueva contratación') }}</a>
    <a class="btn alt" href="@@ROOT@@consulta/crm/adicional">{{ $say('Adicionais','Add-ons','Adicionales') }}</a>
    <a class="btn alt" href="@@ROOT@@consulta/crm/upgrade">Upgrade</a>
    @else
    <p>{{ $say('Solicite a mudança ao responsável da empresa.','Ask the company owner to request a change.','Solicita el cambio al responsable de la empresa.') }}</p>
    @endif
    </section></div>
""".replace('@@ROOT@@',portal)+s[end:]
    css="""
.studio #main>header:has(.back128){flex-wrap:wrap;min-height:68px;gap:12px;padding-block:10px;height:auto}
.studio #main .back128{display:inline-flex;background:white;min-height:44px;border-radius:10px;align-items:center;gap:7px;border:1px solid #d9dce1;color:#192337;font:650 14px/1.35 system-ui;box-sizing:border-box;padding:8px 12px;text-decoration:none}
.studio #main .back128:hover,.studio #main .offers128 a:hover{border-color:#d68020;background:#fff3e4;color:#192337}
.studio #main .offers128 a{display:inline-flex;align-items:center;justify-content:center;margin:6px 4px 2px 0;border:1px solid #d9dce1;min-height:44px;background:white;color:#192337;border-radius:10px;font-weight:650;text-decoration:none}
.studio #main .offers128 a:first-of-type{background:#f9941d;border-color:#f9941d;color:#192337}
@media(max-width:740px){.studio #main>header:has(.back128){display:flex;justify-content:space-between}.studio #main>header:has(.back128)>.identity{order:3;width:100%}.studio #main>header .back128{font-size:13px;padding:7px 9px}}
"""
    s=s.replace('</style>',css+'</style>')
    assert 'offers128' in s and 'action="/pedidos' not in s
    return s
def wa128(s,host):
    ui=fragment.replace('@@PORTAL@@','https://portal-dev.'+host)
    assert not any(x in ui for x in ["'",'$','@@'])
    assert len(ui)<12000 and ui.count('<script')==1
    chunks=[];keys=[]
    for i in range(0,len(ui),1800):
        part=ui[i:i+1800].replace(chr(92),chr(92)*2).replace('\n',r'\n')
        key='$menu128_'+str(i//1800)
        chunks.append("    set "+key+" '"+part+"';")
        keys.append(key)
    add='\n'.join(chunks)+"\n    sub_filter '</body>' '"+''.join(keys)+"</body>';"
    assert s.count('sub_filter_once on;')==2 and s.count('location / { proxy_set_header')==1
    # Os dois caminhos de acesso têm estilos próprios. Demais links do Vue preservam a navegação de origem.
    s=s.replace('sub_filter_once on;','sub_filter_once on;\n'+add)
    return s,ui
def setup128():
    assert __debug__ and sys.flags.isolated and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
    p=Path.cwd()/'r124.py'
    assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='c5793f1eef46c198a82a78db90b12b07bc514f8325d5c8bf69488c4d304fc343'
    prev=runpy.run_path(str(p))
    return prev,prev['setup124']()
def blade128(src):
    # Compilação do modelo em memória com as mesmas bibliotecas já instaladas no CRM Dev.
    code=r"""require '/var/www/html/vendor/autoload.php';
    $compiler=new Illuminate\View\Compilers\BladeCompiler(new Illuminate\Filesystem\Filesystem(),'/tmp');
    echo $compiler->compileString(stream_get_contents(STDIN));"""
    cli=['docker','exec','-i','imagine-crm-private-journey-app-1','php']
    cp=subprocess.run(cli+['-r',code],input=src,capture_output=True,timeout=25)
    if cp.returncode or b'back128' not in cp.stdout:
        print('blade',cp.returncode,re.findall(rb'(?:Error|Exception): [a-zA-Z ]{1,65}',cp.stderr+cp.stdout)[:1]);raise RuntimeError('blade')
    lint=subprocess.run(cli+['-l'],input=cp.stdout,capture_output=True,timeout=15)
    if lint.returncode:
        print('lint',re.findall(rb'on line [0-9]+',lint.stdout+lint.stderr));raise RuntimeError('lint')
    print('CHECK CRM Blade e PHP OK')
def main(mode):
    assert mode in ['plan','apply','back','verify']
    prev,(e,(m,paths,domain,get))=setup128()
    cwd=Path.cwd()
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    lock=private(cwd/'lock118').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    crm=Path('/opt/imagine-crm22/crm-private-journey.blade.php')
    assert crm.resolve()==crm and crm.stat().st_uid==0 and not crm.stat().st_mode&0o022 and crm.stat().st_nlink==1
    nginx=paths[1]
    cb=cwd/'crm.before128';wb=cwd/'wa.before128'
    old=[private(q).read_bytes() if q.exists() else p.read_bytes() for q,p in [(cb,crm),(wb,nginx)]]
    sha=lambda b:hashlib.sha256(b).hexdigest()
    print('CHECK base',*[sha(x)[:15] for x in old])
    assert sha(old[0]).startswith('3dc18806a297') and sha(old[1]).startswith('e365bdc94ab')
    assert 'server_name whatsapp-dev.'+domain+';' in old[1].decode()
    u=crm128(old[0].decode(),'https://portal-dev.'+domain+'/contratar/#')
    v,ui=wa128(old[1].decode(),domain)
    target=[u.encode(),v.encode()]
    now=[crm.read_bytes(),nginx.read_bytes()]
    assert now in (old,target)
    if mode=='verify':assert now==target
    if mode!='back':blade128(target[0])
    def check(state):
        rpc('nginx','-t')
        assert [crm.read_bytes(),nginx.read_bytes()]==state
        rpc('systemctl','is-active','--quiet','imagine-conta21.service','nginx.service')
        assert rpc('docker','exec','imagine-crm-private-journey-app-1','sha256sum','/var/www/html/resources/views/crm-private-journey.blade.php').split()[0].decode()==sha(state[0])
        for path in ['/','/entrar','/cadastro']:
            c,h,b=get('whatsapp',path)
            assert c==200
            if path!='/cadastro':
                assert b.count(prev['asset'].encode())==1 and 'content-security-policy' not in h
                if state==target and b.count(ui.encode())!=1:
                    print('interface',b.count(b'imagine-c128'),len(b));raise ValueError('wa')
                if state==old:assert b'imagine-c128' not in b
            else:assert b'imagine-c128' not in b
        for key,path in [('crm','/'),('crm','/login'),('admin','/imagine-admin/'),('comercial','/'),('agents','/cliente'),('portal','/contratar/'),('portal','/social/'),('performance','/cliente-performance/'),('sites','/cliente-sites/'),('seo','/'),('universidade','/')]:
            c,h,doc=get(key,path)
            assert c==(303 if key in ('seo','universidade') else 200)
            if key in ('sites','performance'):assert b'product127' in doc and b'const P126=' in doc
            if path=='/contratar/':assert b'function open126' in doc
            if path=='/social/':assert b'product127' in doc
        print('CHECK CRM, WhatsApp, Portal e demais rotas OK')
    check(now)
    if mode=='plan':return
    for backup,current in zip([cb,wb],old):
        if not backup.exists() and mode=='apply' and now==old:
            with backup.open('xb') as fp:fp.write(current);fp.flush();os.fsync(fp.fileno())
        assert private(backup).read_bytes()==current
    print('CHECK backups OK')
    dest=old if mode=='back' else target
    if dest==now:return
    # O mount de um único arquivo do CRM exige manter o inode original.
    with crm.open('r+b') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert os.fstat(f.fileno()).st_ino==crm.stat().st_ino and f.read()==now[0]
        def replace(data):
            f.seek(0);f.write(data);f.truncate();f.flush();os.fsync(f.fileno())
        touched=False
        try:
            write(nginx,now[1],dest[1])
            rpc('nginx','-t')
            touched=True;replace(dest[0])
            rpc('systemctl','reload','nginx.service');time.sleep(2)
            check(dest)
        except BaseException:
            if touched:replace(now[0])
            if nginx.read_bytes()==dest[1]:
                write(nginx,dest[1],now[1]);rpc('nginx','-t');rpc('systemctl','reload','nginx.service');time.sleep(2)
            check(now)
            print('CHECK restaurado')
            raise
if __name__=='__main__':
    try:main(sys.argv[1]);print('R128',sys.argv[1],'OK')
    except BaseException as ex:
        print('REVER',type(ex).__name__,[x.lineno for x in traceback.extract_tb(ex.__traceback__)][-6:])
        if isinstance(ex,subprocess.CalledProcessError):print(re.findall(rb'(?:emerg|error)[^\n]{1,52}',ex.stderr or b'')[:2])
        sys.exit(1)
