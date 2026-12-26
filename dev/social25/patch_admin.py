"""Monta a extensão offline sobre o gerador compatível com R106. Não executa deploy."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def panel():
    return (HERE/'panel.js').read_text().replace('@@CSS@@',json.dumps((HERE/'panel.css').read_text(),ensure_ascii=False))

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("Base incompatível ou instalação duplicada")
    return s.replace(a,b,1)

def render(h,script):
    if 'function imagineInbox(' in h or 'source105_api(' not in h or 'data-avisos="R106"' not in h:
        raise ValueError("Confira a versão do Admin.")
    anchor='function frame(active,html){'
    h=once(h,anchor,script+'\n'+anchor)
    marker=";filter();if(active==='grid')openDesk83()"
    return once(h,marker,marker+""";
 if(!client49&&!review50&&Object.keys(data.projects).some(p=>(owner()||p==='whatsapp')&&can('consultar',p)&&can('aprovar',p))){
  const viewer=user.id;
  imagineInbox(root.querySelector('aside nav'),a=>source105_api('manage49',{...a,op:'centralAvisos'}),
   ()=>user?.id===viewer,()=>root.querySelector('im-avisos106')?.shadowRoot?.querySelector('.entry')?.click());
 }""")

def patch(raw):
    source=raw.decode()
    if 'def centralAdminDev(' in source: raise ValueError("Já instalado")
    code=(HERE/'central.py').read_text()
    compile(code,'central.py','exec')
    anchor="    if b.get('op')=='notices106':return staff106(ctx,u,b)\n"
    source=once(source,anchor,anchor+"    if b.get('op')=='centralAvisos':return centralAdminDev(ctx,u,b)\n")
    build=Path(__file__).read_text()
    funcs=build[build.index('def once('):build.index('def patch(')]
    ext="""
def centralAdminDev(ctx,u,b):
    must48(not PROD56 and ENV56=='dev')
    return centralNamespaceDev['serve'](globals(),ctx,u,b)
if not PROD56 and ENV56=='dev':
    centralNamespaceDev={}
    exec(%r,centralNamespaceDev)
    ADMIN79=centralNamespaceDev['render'](ADMIN79,%r)
"""%(code+'\n'+funcs,panel())
    anchor='class Endpoint(BaseHTTPRequestHandler):'
    source=once(source,anchor,ext+'\n'+anchor)
    compile(source,'admin-central-dev.py','exec')
    return source.encode()
