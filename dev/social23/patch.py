def render23(page,js,css):
    def once(a,b):
        nonlocal page
        if page.count(a)!=1:
            raise ValueError('Social 2.2 inesperado em '+a[:28])
        page=page.replace(a,b,1)
    once('data-social-release="2.2"','data-social-release="2.3"')
    once('Social 2.2 · Dev','Social 2.3 · Dev')
    once('Homologação · Social 2.2','Homologação · Social 2.3')
    before,start,rest=page.partition('function brand(){')
    _,end,after=rest.partition('const file=id=>w.media.find(')
    if not start or not end or start in rest or 'Identidade da marca' not in rest:
        raise ValueError('Falta o componente original da marca')
    page=before+js+'\n'+end+after
    page=page.replace('</style>',css+'\n</style>',1)
    imports=[line for line in page.splitlines() if line.startswith(" if(t.id==='import'&&t.files.length)")]
    if len(imports)!=1:
        raise ValueError('Importador não reconhecido')
    once(imports[0],'')
    once("w.brand.name?'Preenchido':'Pendente'", "state23(w.brand).label")
    once("w.brand.name?'Marca cadastrada. Revise os objetivos e os materiais.':'Preencha o perfil da marca para orientar a equipe.'", "state23(w.brand).label+' · Confira a estratégia e o tom de voz.'")
    once("case 'close':dlg.close();return;", "case 'close':if(dlg.querySelector('#edit23'))return close23();dlg.close();return;")
    once(" if(op==='addNetwork'){const d=await api('begin');", " if(op==='brand')return save23(f);\n if(op==='addNetwork'){const d=await api('begin');")
    once("clearMedia();reset22();data={k:t.value}", "clearMedia();reset22();section23=0;data={k:t.value}")
    once("nav,post?'Publicação':current[1],(w.brand.name||'Imagine Social')+' · '+w.plan", "nav,post?'Publicação':current[1],tab==='brand'?'As informações que orientam a criação de cada post.':(w.brand.name||'Imagine Social')+' · '+w.plan")
    once("window.addEventListener('hashchange',()=>{if(!sales){toast.hidden=true;", "window.addEventListener('hashchange',()=>{if(!sales){if(keepBrand23())return;toast.hidden=true;")
    return page

def assemble23(raw):
    from pathlib import Path
    folder=Path(__file__).resolve().parent
    read=lambda name:(folder/name).read_text()
    source=raw.decode()
    marker='class Endpoint(BaseHTTPRequestHandler):'
    if source.count(marker)!=1 or 'def render23(' in source or 'PAGE74=render22(PAGE74,' not in source:
        raise ValueError('Requer Social 2.2')
    code=read('patch.py').split('def assemble23(')[0]
    code+='\nPAGE74=render23(PAGE74,'+repr(read('brand.js'))+','+repr(read('brand.css'))+')'
    source=source.replace(marker,"if not PROD56 and ENV56=='dev':\n"+'\n'.join('    '+line for line in code.splitlines())+'\n'+marker)
    compile(source,'api.py','exec')
    return source.encode()
