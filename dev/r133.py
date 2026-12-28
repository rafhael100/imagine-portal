"""Dev | Menu da central do cliente. A sessão, os convites e a operação do canal continuam nativos."""
from pathlib import Path
import os,sys,hashlib,runpy,fcntl,time,traceback

def menu133(ui):
    def replace(a,b):
        nonlocal ui
        assert ui.count(a)==1,a
        ui=ui.replace(a,b)
    replace('</style>',"""
.shell .hx-crumb .back128{order:-2;background:white;white-space:nowrap;letter-spacing:normal}
.shell .hx-crumb:has(.back128){font-size:0;gap:0}
.shell .hx-crumb:has(.back128)>:not(.back128,.hx-open){display:none}
.shell .hx-crumb .hx-open{margin-left:8px}
.shell [data-skip133]{display:none!important}
@media(max-width:1020px){
 #app .shell:has(.hx-root)>header:has(.back128){height:auto;min-height:68px;flex-wrap:wrap;gap:8px}
 #app .shell .hx-crumb:has(.back128){position:static;height:auto;min-height:50px;order:-3;margin-right:auto}
 #app .shell .hx-crumb .back128{padding:8px 10px}
}
</style>""")
    # O mesmo botão e o mesmo diálogo do cliente clássico, no cabeçalho da central de atendimento.
    back=ui[ui.index('     const a=document.createElement("a");a.href=portal'):ui.index('     bar.prepend(a)')]
    replace('   if(!bar||!nav',r'''   const hx=app.querySelector(".hx-root");
   if(hx&&app.querySelector(".hx-crumb")){central133(hx);return}
   if(!bar||!nav''')
    replace(' function refresh128(){',r''' let skip133;
 function name133(b){return b.textContent.trim()}
 function label133(b,from,to){
   if(name133(b)===from){
     const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);
     while(w.nextNode()){
       const t=w.currentNode;
       if(t.nodeValue.trim()===from){t.nodeValue=t.nodeValue.replace(from,to);break}
     }
   }
   for(const k of ["title","aria-label"])if(b.getAttribute(k)===from)b.setAttribute(k,to)
 }
 function central133(hx){
   const crumb=app.querySelector(".hx-crumb");
   if(!crumb.querySelector(".back128")){
''' + back + r'''     crumb.append(a)
   }
   if(dialog&&(!owner?.isConnected||company!==app.querySelector("#tenant")?.value))close128();
   const fin=app.querySelector(".hx-fin-nav");
   const group=fin?Array.from(fin.querySelectorAll("button")):[];
   const usage=group.find(b=>["Plano e consumo","Consumo"].includes(name133(b)));
   const access=group.find(b=>["Assinatura",purchase].includes(name133(b)));
   if(dialog&&owner?.dataset.offer133&&!access)close128();
   if(fin){
     if(fin.getAttribute("aria-label")==="Financeiro")fin.setAttribute("aria-label","Consumo e planos");
     for(const b of group){
       if(["Visão financeira","Histórico"].includes(name133(b)))b.dataset.skip133="yes";
       else delete b.dataset.skip133;
     }
     if(usage)label133(usage,"Plano e consumo","Consumo");
     if(access){label133(access,"Assinatura",purchase);access.dataset.offer133="yes";access.setAttribute("aria-haspopup","dialog")}
   }
   const items=app.querySelectorAll(".hx-root .hx-navbtn,.hx-root .hx-find button,.hx-root [role=dialog] button,.hx-root button[aria-label],.hx-groups button");
   for(const b of items){
     if(b.closest(".hx-fin-nav"))continue;
     label133(b,"Financeiro","Consumo");
     label133(b,"Plano e consumo","Consumo");
     if(["Histórico","Visão financeira","Assinatura"].includes(name133(b))&&b.closest(".hx-find,[role=dialog]")&&b.classList.contains("hx-navbtn"))b.dataset.skip133="yes"
   }
   for(const b of app.querySelectorAll(".shell button:not(.hx-navbtn,.hx-fin-link)")){
     if(!b.firstChild||b.closest(".hx-fin-nav"))continue;
     label133(b,"Consultar financeiro","Ver consumo")
   }
   if(!fin){skip133=null;return}
   const h=Array.from(app.querySelectorAll(".shell h1")).find(b=>["Financeiro","Plano e consumo","Histórico","Assinatura","Consumo"].includes(name133(b)));
   if(h)label133(h,"Plano e consumo","Consumo");
   const active=group.find(b=>["page","true"].includes(b.getAttribute("aria-current")));
   const restricted=active?!!(active.dataset.skip133||active===access):h&&["Financeiro","Histórico","Assinatura"].includes(name133(h));
   if(!restricted){skip133=null;return}
   const stamp=active||h;
   if(skip133===stamp)return;
   skip133=stamp;
   if(usage&&!usage.disabled){usage.click();return}
   if(!usage&&fin.querySelector("[data-skip133]"))location.replace(portal+"aplicativos")
 }
 function refresh128(){''')
    replace('   if(!hit||!hit.closest(menu)||hit.textContent.trim()!==purchase||!hit.isConnected)return;',r'''   if(!hit||!hit.isConnected||hit.disabled||name133(hit)!==purchase)return;
   if(!hit.closest(menu)&&!(hit.closest(".hx-fin-nav")&&hit.dataset.offer133))return;''')
    replace('ev.target.closest("button[data-offer128]")','ev.target.closest("button[data-offer128],button[data-offer133]")')
    replace('owner=hit.closest(menu).querySelector','owner=hit.closest(menu)?.querySelector')
    return ui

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
    configure.__globals__['fragment']=standard
    old,ui=configure(base,domain)
    configure.__globals__['fragment']=menu133(standard)
    new,after=configure(base,domain)
    assert after==menu133(ui) and old!=new and new.count('function central133')==2
    before=old.encode();next_version=new.encode()
    path=paths[1]
    snapshot=Path.cwd()/'wa.before133'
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
                assert b.count((after if want==next_version else ui).encode())==1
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
    try:main(sys.argv[1]);print('R133',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        sys.exit(1)
