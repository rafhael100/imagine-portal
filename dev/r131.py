"""Dev | Manter a janela de opções do WhatsApp aberta quando o menu recolhe."""
from pathlib import Path
import os,sys,hashlib,runpy,fcntl,time,traceback

def menu131(ui):
    marker='if(dialog&&(!owner?.isConnected||company!==bar.querySelector("#tenant")?.value))close128();'
    assert ui.count(marker)==1
    ui=ui.replace(marker,'if(dialog&&(!owner?.isConnected||company!==bar.querySelector("#tenant")?.value))close128();\n   if(dialog&&nav.querySelector("#module-directory")&&!nav.querySelector("[data-offer128]"))close128();')
    # O Vue recolhe o painel de módulos assim que o diálogo recebe foco.
    # O botão fixo permanece na central e é o destino de foco no fechamento.
    ui=ui.replace('owner=hit;','owner=hit.closest(menu).querySelector("button.directory")||hit;')
    ui=ui.replace('if(hit.isConnected)hit.focus()','if(owner?.isConnected)owner.focus()')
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
    old,ui=configure(base,domain)
    configure.__globals__['fragment']=menu131(prev['fragment'])
    new,after=configure(base,domain)
    assert after==menu131(ui) and old!=new and new.count('button.directory')==2
    before=old.encode();next_version=new.encode()
    path=paths[1]
    snapshot=Path.cwd()/'wa.before131'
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
    try:main(sys.argv[1]);print('R131',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        sys.exit(1)
