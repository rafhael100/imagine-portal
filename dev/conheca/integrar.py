"""Acoplamento incremental à tela do cliente e aos indicadores do Portal Dev."""
import json
from pathlib import Path

FILES=('roteiros.json','tour.js','tour.css','eventos.py','admin.js')
def files():
    return {f:(Path(__file__).resolve().parent/f).read_text() for f in FILES}

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('Referência divergente '+a[:40]+' '+str(s.count(a)))
    return s.replace(a,b,1)

def scripts(parts):
    guides=json.loads(parts['roteiros.json'])
    if len(guides)!=11 or not all(len(x[2])>=3 and all(len(y)==6 for y in x[2]) for x in guides.values()):
        raise ValueError('Roteiros incompletos')
    return once(parts['tour.js'],'/* ROTEIROS */','const guias = '+json.dumps(guides,ensure_ascii=False).replace('<','\\u003c')+';')

def page_fc(page,css,js):
    if '</script' in js.lower() or '</style' in css.lower():raise ValueError('Recurso inválido')
    page=once(page,'</style>','\n'+css+'\n</style>')
    a=page.index(' function drawApps(m,all){')
    z=page.index(' function render(){',a)
    page=page[:a]+js+'\n function drawApps(m,all){return conhecer.catalogo(m,all)}\n'+page[z:]
    page=once(page,' function mount(t){',' function mount(t){\n   conhecer.end();')
    page=once(page,"return {mount,load}","return {mount,load,added:conhecer.added,estimate:conhecer.estimate}")
    page=once(page,"if(modal?.open&&ev.key==='Escape')","if(conhecer.open())return;\n    if(modal?.open&&ev.key==='Escape')")
    page=once(page,"+opts.map(row).join('')+","+opts.map(row).join('')+(model?conhecer.search(model):'')+")
    page=once(page,'Acesse suas ferramentas e acompanhe os serviços contratados.','Acesse seus serviços ou experimente uma solução com o Faísca.')
    return page

def admin_fc(page,js):
    if '</script' in js.lower():raise ValueError('Script inválido')
    anchor="const pane=document.createElement('article');pane.id='intel89';"
    css='#fcStats .fcReport{max-width:100%;overflow:auto}#fcStats{min-width:0;max-width:100%;display:block}#fcStats table{font-size:13px;border-collapse:collapse;width:100%}#fcStats th,#fcStats td{white-space:nowrap;padding:10px;border-bottom:1px solid #eee;text-align:right}#fcStats :is(th,td):first-child{position:sticky;left:0;background:white;text-align:left}#fcStats p{font-size:13px}'
    return once(once(page,anchor,js+'\n'+anchor),'</style></head>',css+'</style></head>')

def integrate(raw,parts,fixture=False):
    src=raw.decode()
    if 'def evento_faisca(' in src:raise ValueError('Tour já aplicado')
    if not fixture and not all(ref in src for ref in ('def adminTela110(','meusAplicativos108','URL107','def overview90(')):
        raise ValueError('Versão do Dev incompatível')
    guides=json.loads(parts['roteiros.json'])
    labels={k:(v[0],[s[0] for s in v[2]]) for k,v in guides.items()}
    js=scripts(parts)
    src=once(src,"'memory89','overview90')","'memory89','overview90','tourFaisca')")
    src=once(src,"    if op=='overview90':return overview90(a,b),None","    if op=='tourFaisca':return evento_faisca(a,b),None\n    if op=='overview90':return overview90(a,b),None")
    src=once(src,"return dict(rows=rows,links=tools90()","return dict(tourPending=pendencias_faisca(contracts),rows=rows,links=tools90()")
    src=once(src,"body=PAGE80.replace('@@N@@',n).encode()","body=(PORTAL_FC if app=='portal' else PAGE80).replace('@@N@@',n).encode()")
    if not fixture:
        anchor="    if b.get('op')=='intelligence89':return admin89(db,ctx,u,s,b)"
        src=once(src,anchor,"    if b.get('op')=='indicadoresFaisca':return relatorio_faisca(ctx,u)\n"+anchor)
    # Aplicar ao HTML final, respeitando os ajustes posteriores ao template original.
    import inspect
    block=parts['eventos.py']+'\nTOURS_FC='+repr(labels)+'\n'
    for fn in (once,page_fc,admin_fc):
        block+=inspect.getsource(fn).replace('once(', 'once_fc(')+'\n'
    block+=r"""PORTAL_FC=PAGE80
if ENV56=='dev' and not PROD56:
    PORTAL_FC=page_fc(PAGE80,%r,%r)
    PORTAL_FC=once_fc(PORTAL_FC," (z.monthly?'<div class=\"line\"><span>Mensalidades integrais", " portal90.estimate(z)+(z.monthly?'<div class=\"line\"><span>Mensalidades integrais")
    PORTAL_FC=once_fc(PORTAL_FC,"edited();dlg.close();if(location.hash==='#revisao')return route();catalog()","edited();const fromTour=portal90.added(k);dlg.close();if(fromTour)return goto('revisao');if(location.hash==='#revisao')return route();catalog()")
"""%(parts['tour.css'],js)
    if not fixture:block+='    ADMIN79=admin_fc(ADMIN79,'+repr(parts['admin.js'])+')\n'
    src=once(src,'class Endpoint(BaseHTTPRequestHandler):',block+'\nclass Endpoint(BaseHTTPRequestHandler):')
    compile(src,'portal-tour','exec')
    return src.encode()
