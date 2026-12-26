"""Monta exclusivamente a apresentação Dev, com os ativos da Conta."""
from pathlib import Path
import ast

ROOT=Path(__file__).resolve().parent
PARTS=('interface.py','central.css','brand.css','agents.css','queue.js')


def read():
    return {key:(ROOT/key).read_text(encoding='utf-8') for key in PARTS}


def integrate(raw):
    source=raw.decode()
    if 'adminUi2612' in source or 'WA837_PAGE =' not in source:
        raise ValueError('Exige a vitrine de WhatsApp homologada no Dev')
    pkg=read()
    compile(pkg['interface.py'],'interface.py','exec')
    if '</script' in pkg['queue.js'] or '</style' in pkg['brand.css']:
        raise ValueError('Componente inválido')
    values={key:value for key,value in pkg.items() if key!='interface.py'}
    # As três páginas mantêm os scripts, nonces, eventos e endpoints de origem.
    # O cliente não carrega a marcação e os estilos administrativos dos Agentes.
    module="""
if not PROD56 and ENV56=='dev':
    adminUi2612={}
    exec(%r, adminUi2612)
    adminUiParts2612=%r
    adminTheme2612=adminUiParts2612['brand.css']
    ADMIN79=adminUi2612['admin'](ADMIN79,adminTheme2612+adminUiParts2612['central.css'],LOGO81,face105)
    agentView2612=adminUi2612['agents'](TEMPLATE25,adminUiParts2612['agents.css']+adminTheme2612,
                                    LOGO81,face105,adminUiParts2612['queue.js'])
    def entryUi2612(h):
        return adminUi2612['entry'](h,adminTheme2612,LOGO81,face105)
"""%(pkg['interface.py'],values)
    def swap(old,new):
        nonlocal source
        if source.count(old)!=1:
            raise ValueError('Origem divergente em '+old[:54])
        source=source.replace(old,new,1)
    anchor='class Endpoint(BaseHTTPRequestHandler):'
    swap(anchor,module+'\n'+anchor)
    anchor="""    return h+'<footer><a href="/via-conta/entrar">Acessar a área do cliente</a>"""
    swap(anchor,"    if not PROD56 and ENV56=='dev':h=entryUi2612(h)\n"+anchor)
    # Escolher o template só na renderização do painel, após a autorização existente.
    tree=ast.parse(source)
    uses=[f for f in tree.body if isinstance(f,ast.FunctionDef) and
          f.name in ('html25','render25') and any(isinstance(n,ast.Name) and n.id=='TEMPLATE25' for n in ast.walk(f))]
    if len(uses)!=1:
        raise ValueError('Conferir renderização dos Agentes')
    render=uses[0]
    args=[a.arg for a in render.args.args+render.args.kwonlyargs]
    segment=ast.get_source_segment(source,render)
    if segment.count('TEMPLATE25')!=1:
        raise ValueError('Conferir template de '+render.name)
    if 'config' in args: guard="config.get('staff')"
    elif 'staff' in args: guard='staff'
    else: raise ValueError('Conferir perfil de '+render.name+' '+str(args))
    swap(segment,segment.replace('TEMPLATE25',"(agentView2612 if not PROD56 and ENV56=='dev' and "+guard+" else TEMPLATE25)"))
    compile(source,'conta-dev.py','exec')
    return source.encode()
