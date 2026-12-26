"""Atualização incremental da entrada compartilhada do Imagine Admin Dev."""
from pathlib import Path

ROOT=Path(__file__).resolve().parent
FILES=('etapas.js','etapas.css','fatores.py','identidade.php')


def once(raw,old,new):
    if raw.count(old)!=1:raise ValueError('Referência divergente '+old[:44])
    return raw.replace(old,new,1)


def formulario(page,js,css):
    if 'data-im-ui="admin-2612"' not in page or 'adminFormDev' in page:
        raise ValueError('Confira a versão do Admin')
    if '</script' in js.lower() or '</style' in css.lower():raise ValueError('Recurso inválido')
    page=once(page,'</head>','<style>'+css+'</style></head>')
    start=page.index('<section class="signin">',page.index('function login(){'))
    end=page.index('</section></div>`',start)+len('</section>')
    # Manter a marca, a ilustração e a navegação existentes, inclusive convite e recuperação.
    page=page[:start]+"${mode==='access'&&!data.first?adminFormDev():`"+page[start:end]+"`}"+page[end:]
    page=once(page,'function login(){',js+'\nfunction login(){')
    page=once(page,'async function submitLogin(x){',"""async function submitLogin(x){
 if(mode==='access'&&!data.first)return submitAdminDev(x);""")
    page=once(page,'async function action(a,id){',"""async function action(a,id){
 if(a==='adminReturnDev')return returnAdminDev();""")
    return page


def adaptar(bridge):
    text=bridge.decode()
    anchor="  if($op==='admin48.binding')done($binding);"
    if 'admin48.passwordDev' in text or 'admin48.finishDev' in text:raise ValueError('Adaptador já alterado')
    if text.index('$binding=[$u->user_id,$u->version];')>=text.index(anchor):
        raise ValueError('Revisar a identidade da Direção')
    block=(ROOT/'identidade.php').read_text()
    if not block.startswith('<?php\n'):raise ValueError('Trecho PHP inesperado')
    return once(text,anchor,anchor+'\n'+block[6:]).encode()


def integrar(raw):
    s=raw.decode()
    if 'adminFactorsDev' in s:raise ValueError('Entrada já alterada')
    factors=(ROOT/'fatores.py').read_text()
    compile(factors,'fatores.py','exec')
    anchor='def api48(db,ctx,b,service):\n'
    pre="""    if not PROD56 and ENV56=='dev' and ctx.app==CENT48:
        if b.get('act') in ('adminPasswordDev','adminCodeDev','adminCancelDev'):
            return adminFactorsDev(db,ctx,b)
        if b.get('act')=='access' and pick48(db,'id',ROOT48):
            raise Deny48('Atualize a tela para entrar em duas etapas.')
"""
    s=once(s,anchor,factors+'\n'+anchor+pre)
    # Apenas a página comum de login. A página do cliente e o acesso técnico não passam aqui.
    js=(ROOT/'etapas.js').read_text()
    css=(ROOT/'etapas.css').read_text()
    self_code=Path(__file__).read_text()
    render=self_code[self_code.index('def once('):self_code.index('def adaptar(')]
    patch="""
if not PROD56 and ENV56=='dev':
    accessUiDev={}
    exec(%r,accessUiDev)
    ADMIN79=accessUiDev['formulario'](ADMIN79,%r,%r)
"""%(render,js,css)
    anchor='class Endpoint(BaseHTTPRequestHandler):'
    s=once(s,anchor,patch+'\n'+anchor)
    compile(s,'api-dev.py','exec')
    return s.encode()
