"""R122 · retorno comum para as duas áreas do Dev. Sem redirecionamentos fornecidos pelo navegador."""
from pathlib import Path
import os,sys,hashlib,subprocess,inspect,fcntl,traceback,time,re
def navigation122(g):
    import re,json
    from html import escape
    assert g['ENV56']=='dev' and not g['PROD56']
    admin=g['HOME48']+'#grid'
    client=g['ORIGIN']['portal']+'/contratar/#aplicativos'
    assert re.fullmatch('https://admin-dev[.][a-z0-9.]+/imagine-admin/#grid',admin)
    assert re.fullmatch('https://portal-dev[.][a-z0-9.]+/contratar/#aplicativos',client)
    def link(target):
        return ('<a data-return122="portal" href="'+escape(target,quote=True)+'">'
            '<svg aria-hidden="true" focusable="false" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">'
            '<path d="M20 12H4m7-7-7 7 7 7"/></svg>Voltar ao Portal</a>')
    staff,user=map(link,(admin,client))
    def js(flag):
        return '('+flag+'?'+json.dumps(staff)+':'+json.dumps(user)+')'
    def one(s,a,b,k):
        if s.count(a)!=1:raise ValueError(k)
        return s.replace(a,b,1)
    css="""
body a[data-return122]{display:inline-flex;align-items:center;justify-content:center;gap:7px;min-height:44px;box-sizing:border-box;padding:8px 12px;border:1px solid #d9dce1;border-radius:10px;background:#fff;text-decoration:none;white-space:nowrap;flex:0 0 auto;color:#202327;font:650 14px/1.3 system-ui,sans-serif;letter-spacing:normal;text-transform:none;cursor:pointer}
body a[data-return122] svg{display:block;flex:none;width:18px;height:18px;color:#a94e04;fill:none;stroke:currentColor;stroke-width:2px}
body a[data-return122]:hover{background:#fff5e7;border-color:#eea449;color:#2b2118;text-decoration:none}
body a[data-return122]:focus-visible{outline:3px solid #a94e04;outline-offset:2px}
body a[data-return122]:active{background:#ffe6c6}
header:has(a[data-return122]) .row,header:has(a[data-return122]) .actions{flex-wrap:wrap;min-width:0}
header:has(a[data-return122]) .row:has(>a[data-return122]),header:has(a[data-return122]) .actions:has(>a[data-return122]){justify-content:flex-start;gap:10px}
.layout header>.row:has(>a[data-return122])>a[data-return122]{margin-right:auto}
.shell header:has(a[data-return122]){height:auto;flex-wrap:wrap;row-gap:8px}
.shell header:has(a[data-return122]) :is(b,select,label){min-width:0;max-width:100%;overflow-wrap:anywhere}
.shell header:has(a[data-return122]) .row{max-width:100%}
#workspace352 header .top:has(a[data-return122]){min-height:65px;height:auto;flex-wrap:wrap;gap:8px 14px;padding:8px 0}
#workspace352 header .top:has(a[data-return122]) #crumb40{min-width:90px}
body .bar90:has(a[data-return122]){flex-wrap:wrap;height:auto;min-height:66px;padding-block:8px;gap:9px}
body .bar90:has(a[data-return122]) .crumb90{min-width:0}
@media(max-width:780px){
 .layout:has(>div>header a[data-return122]){display:flex;flex-direction:column}
 .layout>div:has(>header a[data-return122]){display:contents}
 .layout>div>header:has(a[data-return122]){order:-1}
 .layout header:has(a[data-return122]) .row,.layout header:has(a[data-return122]) .actions{gap:7px}
 .layout header:has(a[data-return122]) .actions:has(>a[data-return122]){display:contents}
 .layout header:has(a[data-return122]) .row{justify-content:flex-start}
 .layout header:has(a[data-return122]) .row>.actions:last-child{margin-left:auto}
 body .bar90:has(a[data-return122]) span.mobile90{display:none!important}
 #workspace352 header .top:has(a[data-return122]) #crumb40{display:none}
}
@media(max-width:470px){
 body a[data-return122]{padding:7px 9px;font-size:13px;gap:5px}
 .shell header:has(a[data-return122]){padding:9px 14px}
 #workspace352 header .top:has(a[data-return122]){gap:6px}
}
/* A primeira ação fica alinhada mesmo quando as barras laterais têm larguras diferentes. */
body{--left122:calc(236px + clamp(16px,3vw,52px));--rail122:236px}
.layout>div>header:has(a[data-return122]),.shell>header:has(a[data-return122]){padding:12px calc(var(--left122) - var(--rail122));min-height:68px;align-items:flex-start}
.shell>header:has(a[data-return122]){--rail122:228px}
.shell>header:has(a[data-return122])>.row:has(a[data-return122]){align-self:flex-start;align-items:center}
#workspace352 header .top:has(a[data-return122]){margin:0 auto 0 calc(var(--left122) - 237px);width:calc(100% - var(--left122) + 221px);min-height:68px;padding:12px 0;align-items:flex-start}
body header>nav:has(>a[data-return122]){width:min(1100px,calc(100% - 32px));padding:12px 0;gap:10px}
body #frame90 .bar90:has(a[data-return122]){padding:12px var(--pad,16px);min-height:68px}
@media(max-width:1110px){
 body{--left122:252px;--rail122:206px}
}
@media(max-width:1020px){
 #workspace352 header .top:has(a[data-return122]){width:calc(100% - 32px);margin:0 16px;padding:10px 0;min-height:64px}
}
@media(max-width:810px){
 .shell>header:has(a[data-return122]){padding:10px 16px;min-height:64px}
 body header>nav:has(>a[data-return122]){padding:10px 0}
 body #frame90 .bar90:has(a[data-return122]){padding:10px 16px;min-height:64px}
}
@media(max-width:780px){
 .layout>div>header:has(a[data-return122]){padding:10px 16px;min-height:64px}
}
@media print{a[data-return122]{display:none!important}}
"""
    def style(h,k):
        idx=h.rfind('</style>',0,h.index('<body') if '<body' in h else h.index('<script'))
        if idx<0:raise ValueError(k+' style')
        return h[:idx]+css+h[idx:]
    for key in ('ADMIN79','HTML48'):
        h=g[key]
        switch="${btn('switch',ico('grid')+'Trocar projeto')}"
        h=one(h,switch,"${project||active!=='grid'?"+json.dumps(staff)+":''}"+switch,key+' switch')
        marker='<header><div class="row">${tag(\'Homologação\',\'orange\')}${btn(\'out49\''
        h=one(h,marker,marker.replace('>${tag','>'+user+'${tag'),key+' sites')
        g[key]=style(h,key)
    # Só o cabeçalho autenticado do Social, nunca a vitrine.
    h=g['PAGE74']
    old="${link(admin?'/imagine-admin/':'/via-conta/painel',icon('grid')+(admin?'Trocar projeto':'Meus aplicativos'),'desktop')}"
    h=one(h,old,'','social link')
    head='<div class="shell"><header><div class="row">'
    h=one(h,head,head+'${'+js('admin')+'}','social header')
    h=re.sub(r""",\['[^']+','(?:Meus aplicativos|Aplicativos)','grid'\]""",'',h)
    g['PAGE74']=style(h,'social')
    for k in ('PAGE75','PAGE76'):
        h=g[k]
        # Um dos painéis compõe a barra por concatenação e o outro por interpolação.
        i=h.index("staff?'Trocar projeto':native?'Voltar ao produto':'Meus aplicativos'")
        left=h.rfind('<a href=',i-230,i)
        right=h.index('</a>',i)+4
        if left<0:raise ValueError(k+' lateral')
        part=h[left:right]
        if '${staff?' in part:
            rep="${native?link(start,'Voltar ao produto'):''}"
        else:rep="'+(native?link(start,'Voltar ao produto'):'')+'"
        h=one(h,part,rep,k+' sidebar')
        i=h.index(head)+len(head)
        if h[i:].startswith('${btn('):fragment='${'+js('staff')+'}'
        elif h[i:].startswith("'+btn("):fragment="'+"+js('staff')+"+'"
        else:raise ValueError(k+' buttons')
        h=h[:i]+fragment+h[i:]
        h=h.replace("staff||native?link(start,staff?'Imagine Admin':'Minha conta'):","staff?'':native?link(start,'Minha conta'):")
        old="root.innerHTML='<main>'+panel('Central Financeira'"
        if old in h:
            h=h.replace(old,"root.innerHTML='<header>'+"+js('staff')+"+'</header><main>'+panel('Central Financeira'",1)
            h=h.replace("+link(start,'Voltar ao produto'))+'</main>'","+(native?link(start,'Voltar ao produto'):''))+'</main>'",1)
        g[k]=style(h,k)
    for k in ('TEMPLATE25','agentView2612'):
        h=g[k]
        h,n=re.subn(r'<a [^<>]{1,280}>Meus aplicativos[^<]*</a>', '',h)
        if n!=1:raise ValueError(k+' menu')
        h=re.sub(r'<a [^<>]{0,175}href="/imagine-admin/">▦ Projetos</a>','',h)
        # staff26 e BOOT já são conhecidos quando a barra é montada.
        marker='function nav40(){'
        h=one(h,marker,marker+"""
 const toolbar122=document.querySelector('#workspace352 header .top');
 if(toolbar122&&!BOOT.offline&&!toolbar122.querySelector('a[data-return122]'))toolbar122.insertAdjacentHTML('afterbegin',"""+js('staff26')+");",k+' nav')
        g[k]=style(h,k)
    original=g['box24']
    def box122(a,content,warning=''):
        html,nonce,extra=original(a,content,warning)
        if a!='portal':
            html,n=re.subn(r'<a [^<>]{1,288}>Meus aplicativos</a>','',html)
            if n!=1:raise ValueError('box24 menu')
            html=one(html,'<header><nav>','<header><nav>'+user,'box24')
            html=style(html,'box24')
        return html,nonce,extra
    g['box24']=box122
    # As seções do próprio Portal conservam o nome da lista. Só muda o retorno dos detalhes.
    h=g['PAGE80']
    marker="""'<div class="bar90">'+btn('menu'"""
    h=one(h,marker,"""'<div class="bar90">'+(['servico','memoria','notas','vencimento'].includes(first)?'"""+user+"""':'')+btn('menu'""",'bar90')
    h=one(h,"back83=()=>link('#aplicativos','← Meus aplicativos','bare')","back83=()=>''",'back83')
    h=one(h,"""const back='<a href="#inicio">← Voltar ao Portal</a>'""","""const back=''""",'security')
    h=one(h,"""'<div class="bar90">'+(['servico'""","""'<div class="bar90">'+(first==='seguranca'?'"""+link('#inicio')+"""':['servico'""",'security header')
    g['PAGE80']=style(h,'portal')
def qa122(g):
    import re,shutil,subprocess
    assert len(g['PROJECT48'])==10
    a=g['HOME48']+'#grid'
    b=g['ORIGIN']['portal']+'/contratar/#aplicativos'
    assert g['ENV56']=='dev' and not g['PROD56']
    node=shutil.which('node')
    for key in ['ADMIN79','HTML48','PAGE74','PAGE75','PAGE76','TEMPLATE25','agentView2612','PAGE80']:
        h=g[key]
        assert 'body a[data-return122]' in h and 'Voltar ao Portal' in h and b in h
        if key!='PAGE80':
            assert a in h and 'Meus aplicativos' not in h
        if key in ('ADMIN79','HTML48'):
            assert "project||active!=='grid'" in h and "btn('switch'," in h and "btn('out49'," in h
        elif key in ('PAGE75','PAGE76','PAGE74'):
            assert 'class="shell"><header><div class="row">' in h
            assert ",'Aplicativos','grid'" not in h
        if node:
            for tr in re.findall(r'<script[^>]*>(.*?)</script>',h,re.S):
                if 'Voltar ao Portal' not in tr:continue
                raw=re.sub(r'@@[A-Z0-9_]+@@|__DATA25__','{}',tr)
                p=subprocess.run([node,'--check'],input=raw.encode(),capture_output=True,timeout=10)
                if p.returncode:
                    print('CHECK js',key,re.findall(rb'\[stdin\]:([0-9]+)',p.stderr)[:1])
                    raise AssertionError('js')
        print('CHECK retorno',key,'OK')
    for app in g['A24']:
        h=g['box24'](app,'')[0]
        assert '<header><nav><a data-return122="portal"' in h and h.count('Voltar ao Portal')==1 and b in h and 'Meus aplicativos</a>' not in h
    print('CHECK retorno',len(g['PROJECT48']),'projetos',len(g['A24']),'areas',bool(node),'js')
def apply122(s,m):
    import textwrap
    hook="    MSGS78.update(pausado="
    assert s.count(hook)==1
    i=s.index('\n',s.index(hook))+1
    return s[:i]+textwrap.indent(inspect.getsource(navigation122)+'\nnavigation122(globals())\n','    ')+s[i:]
def execute122(mode):
    import runpy
    assert sys.flags.isolated and __debug__ and os.geteuid()==0 and mode in ('plan','apply','back','verify')
    os.umask(0o077)
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    path=cwd/'r118.py'
    assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='b3ee5cd79982f10d31382fdb11368c88924543a862d125455a6f5805a2090dca'
    m=runpy.run_path(str(path))
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    locks=[]
    for p in [cwd/'lock118',Path('/var/lib/imagine-ops/conta107/lock'),Path('/var/lib/imagine-ops/cliente52/qa/lock')]:
        fd=private(p).open('a')
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        locks.append(fd)
    code=private(Path('/opt/imagine-conta21/api.py'))
    ids=private(cwd/'perfil.txt').read_text().split()
    helper='\n'.join(inspect.getsource(m[k]) for k in ('check','once','idea'))
    source=m['source118'](private(cwd/'conta118.before').read_text(),ids,m['ROTATION'],m['SURFACES'],helper)
    graph=m['graph'](private(cwd/'graph118.before').read_text(),ids[0],m['RELAY'])
    assert graph.encode()==private(Path('/usr/local/lib/imagine-graph531.py')).read_bytes()
    previous=private(cwd/'r119.py')
    assert hashlib.sha256(previous.read_bytes()).hexdigest()=='8afc1051eb425f3db45c6e60343f32cfa896bf1cee492c3e3b771f439fba93ab'
    bundle=runpy.run_path(str(previous))
    source=bundle['build119'](source,m)
    last=private(cwd/'r120.py')
    assert hashlib.sha256(last.read_bytes()).hexdigest()=='a75dd6101e5ea0ade47f82817801e7af8b1d37d4add4314280d8dca62bf0150f'
    prior=runpy.run_path(str(last))
    qa120=prior['qa120']
    source=prior['build120'](source,m)
    old=private(cwd/'r121.py')
    assert hashlib.sha256(old.read_bytes()).hexdigest()=='4904d90590377ef35bfebd95ad1cf6aeb974d7783e852fe261b0616ab00f6602'
    actual=runpy.run_path(str(old))
    qa121=actual['qa121']
    source=actual['notices121'](source,m)
    candidate=apply122(source,m)
    qa119,synthetic,checkUnits=(bundle[k] for k in ('qa119','synthetic','checkUnits'))
    compile(candidate,'conta','exec')
    base=source.encode();new=candidate.encode()
    current=code.read_bytes()
    assert current in (base,new)
    print('CHECK base e alvo',*[hashlib.sha256(b).hexdigest()[:16] for b in [base,new]],flush=True)
    domain=private(cwd/'origens.txt').read_text().split()[0]
    assert re.fullmatch('[a-z0-9]+-dev[.][a-z0-9.]+',domain)
    host='admin-dev.'+domain.split('.',1)[1]
    def health(want):
        assert code.read_bytes()==want
        rpc('systemctl','is-active','--quiet','imagine-conta21.service')
        rpc('systemctl','is-active','--quiet','imagine-graph531.socket')
        for n in range(6):
            try:
                html=rpc('curl','-qfsS','--noproxy','*','--resolve',host+':443:127.0.0.1','--max-time','7','https://'+host+'/imagine-admin/')
                assert b'data-dev-patch="118"' in html and (b'data-return122' in html)==(want==new)
                print('CHECK painel e servicos OK',flush=True)
                return
            except (subprocess.CalledProcessError,AssertionError):
                if n==5:raise
                time.sleep(2)
    health(current)
    if mode!='back':
        test="g={'__name__':'qa'}\nexec(compile("+repr(new)+",'conta','exec'),g)\n"+inspect.getsource(qa122)+inspect.getsource(qa121)+inspect.getsource(qa120)+inspect.getsource(qa119)+inspect.getsource(synthetic)+"\nqa122(g)\nqa121(g)\nqa120(g)\nqa119(g)\nsynthetic(g)\n"
        m['run118local'](test)
    checkUnits()
    if mode=='verify':assert current==new
    backup=cwd/'conta122.before'
    if current==new or mode=='apply':
        if not backup.exists() and current==base:
            with backup.open('xb') as b:
                b.write(base);b.flush();os.fsync(b.fileno())
        assert private(backup).read_bytes()==base
        print('CHECK backup OK',flush=True)
    target=base if mode=='back' else new
    if mode in ('apply','back') and target!=current:
        def restart(want):
            rpc('systemctl','restart','imagine-conta21.service')
            time.sleep(3)
            health(want)
        try:
            write(code,current,target)
            restart(target)
        except BaseException:
            if code.read_bytes()==target:
                write(code,target,current)
                restart(current)
                print('CHECK restaurado')
            raise
    print('R122',mode,'OK')
if __name__=='__main__':
    try:execute122(sys.argv[1])
    except BaseException as e:
        print('REVER',type(e).__name__,str(e)[:72] if isinstance(e,(RuntimeError,ValueError)) else '',[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('linha',e.lineno)
        sys.exit(1)
