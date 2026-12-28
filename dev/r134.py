"""Dev | Texto do retorno e busca do menu na central de atendimento."""
from pathlib import Path
import os,sys,hashlib,runpy,fcntl,time,traceback

def menu134(ui):
    def sub(a,b):
        nonlocal ui
        assert ui.count(a)==1
        ui=ui.replace(a,b)
    sub('#app .shell>header .back128{display:inline-flex;', '#app .shell .hx-crumb a.back128,#app .shell>header .back128{display:inline-flex;')
    sub(' function central133(hx){',r"""
 function finder134(){
   const pane=app.querySelector("[aria-label=\"Buscar menu\"][role=dialog],dialog[aria-label=\"Buscar menu\"],[role=dialog] input[aria-label=\"Buscar menu\"]")?.closest("dialog,[role=dialog]");
   if(!pane)return;
   const items=Array.from(pane.querySelectorAll("button")).filter(b=>b.getAttribute("aria-label")!=="Fechar");
   let first=false;
   for(const b of items){
     const label=b.getAttribute("aria-label");
     const text=name133(b);
     const isUsage=label==="Consumo"||label==="Financeiro"||label==="Plano e consumo";
     const offer=label==="Assinatura"||label===purchase;
     const hist=label==="Histórico"&&(text.includes("Financeiro")||text.includes("Consumo e planos"));
     if(hist||(isUsage&&first)){
       b.dataset.skip133="yes";continue
     }
     delete b.dataset.skip133;
     if(isUsage){first=true;b.setAttribute("aria-label","Consumo")}
     if(offer){b.dataset.pick134="yes";b.setAttribute("aria-haspopup","dialog");b.setAttribute("aria-label",purchase)}
     else if(b.dataset.pick134){delete b.dataset.pick134;b.removeAttribute("aria-haspopup")}
     if(!isUsage&&!offer&&label!=="Cobrança da Meta")continue;
     const walker=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);
     let index=0;
     while(walker.nextNode()){
       const node=walker.currentNode, old=node.nodeValue.trim();
       if(!old)continue;
       const label=index++===0;
       if(old==="Financeiro")node.nodeValue=label?"Consumo":"Consumo e planos";
       if(label&&old==="Plano e consumo")node.nodeValue="Consumo";
       if(label&&old==="Assinatura")node.nodeValue=purchase
     }
   }
 }
 function central133(hx){""")
    start=ui.index('   const items=app.querySelectorAll(".hx-root .hx-navbtn')
    end=ui.index('   for(const b of app.querySelectorAll(".shell button',start)
    ui=ui[:start]+r"""
   for(const b of app.querySelectorAll(".hx-root .hx-navbtn,.hx-groups button")){
     if(b.closest(".hx-fin-nav"))continue;
     label133(b,"Financeiro","Consumo");
     label133(b,"Plano e consumo","Consumo")
   }
   finder134();
"""+ui[end:]
    sub('button[data-offer128],button[data-offer133]', 'button[data-offer128],button[data-offer133],button[data-pick134],button[data-skip133]')
    sub('   if(!hit||!hit.isConnected||hit.disabled||name133(hit)!==purchase)return;',r"""   if(!hit||!hit.isConnected||hit.disabled)return;
   if(hit.dataset.skip133){ev.stopImmediatePropagation();ev.preventDefault();return}
   const find=hit.dataset.pick134&&hit.closest("dialog,[role=dialog]")&&hit.getAttribute("aria-label")===purchase;
   if(!find&&name133(hit)!==purchase)return;""")
    sub('if(!hit.closest(menu)&&!(hit.closest(".hx-fin-nav")','if(!find&&!hit.closest(menu)&&!(hit.closest(".hx-fin-nav")')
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
    oldfile=private(Path.cwd()/'r133.py')
    assert hashlib.sha256(oldfile.read_bytes()).hexdigest()=='c94b51474021a70a8f8987dc9f4a1fa42b0a42e846dc4c00fb0a687a89a0cf68'
    standard=runpy.run_path(str(oldfile))['menu133'](standard)
    configure.__globals__['fragment']=standard
    old,ui=configure(base,domain)
    configure.__globals__['fragment']=menu134(standard)
    new,after=configure(base,domain)
    assert after==menu134(ui) and old!=new and new.count('function finder134')==2
    before=old.encode();next_version=new.encode()
    path=paths[1]
    snapshot=Path.cwd()/'wa.before134'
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
    try:main(sys.argv[1]);print('R134',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        sys.exit(1)
