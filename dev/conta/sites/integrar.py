"""Montagem limitada ao serviço Imagine Conta Dev na R108."""
import ast

def integrate109(raw,parts):
    s=raw.decode()
    def once(a,b):
        nonlocal s
        if s.count(a)!=1:raise RuntimeError('Conferir referência R108 '+a[:32])
        s=s.replace(a,b,1)
    if 'class EquipeSites109' in s:raise RuntimeError('Atualização já incorporada')
    nodes=ast.parse(s).body
    if not any(isinstance(x,ast.ClassDef) and x.name=='SitesPrivacy' for x in nodes):
        raise RuntimeError('Requer painel de Sites com privacidade versionada. Atualize a base de integração.')
    cl,=[x for x in nodes if getattr(x,'name',None)=='SitesTrilhaDev']
    body=ast.get_source_segment(s,cl)
    anchor='        save24(db,self.scope,self.pid,self.version,event,d)'
    if body.count(anchor)!=1:raise RuntimeError('Rever salvamento Sites')
    once(body,body.replace(anchor,'        gatilho109(db,self,op,d)\n'+anchor))
    once("E(x['detail'])+'</p></div>'","E(x['detail'])+'</p>'+''.join('<p><b>'+('Faísca' if a.get('auto') else 'Equipe')+' · '+E(date82(a['at']))+'</b> '+E(a['text'])+'</p>' for a in x.get('responses109',[]))+'</div>'")
    key='def admin49(db,ctx,u,s,b):\n'
    once(key,key+"""    if ctx.app=='sites' and ENV56=='dev' and not PROD56:
        if b.get('op')=='sites109':return sitesAdmin109(db,ctx,u,s,b)
        must48(b.get('op') not in ('edit','restore','archive','ok','fix','review','stats'),'Abra o projeto na nova área de Sites.')
""")
    anchor='class Endpoint(BaseHTTPRequestHandler):'
    block='\n'.join(parts[k] for k in ('automacao.py','treino.py','operacao.py'))
    block+="""
def interface109(h,js,css):
    def put(a,b):
        nonlocal h
        if h.count(a)!=1:raise ValueError('Rever Admin '+a[:26])
        h=h.replace(a,b,1)
    put('</head>','<style>'+css+'</style></head>')
    for a,line in [
       ('function openDesk83(){',"if(project==='sites'&&root.querySelector('#s109'))return;"),
       ('async function reload49(){',"if(project==='sites'&&!client49&&can('consultar')&&(!admin79()||location.hash==='#administracao/4')){review50=false;++serial49;return S109.open()}"),
       ('async function action49(a,id){',"if(project==='sites'&&!client49&&['new49','open49'].includes(a)){location.hash=a==='new49'?S109.url('novo'):S109.editor(id);return}")]:
        put(a,a+line)
    put('function frame(active,html){',js.replace('__FACE109__',face105)+'\\nfunction frame(active,html){')
    return h
if ENV56=='dev' and not PROD56:
    ADMIN79=interface109(ADMIN79,%r,%r)
"""%(parts['painel.js'],parts['painel.css'])
    once(anchor,'\n'+block+'\n'+anchor)
    start='    server.serve_forever()'
    once(start,"    if __name__=='__main__' and ENV56=='dev' and not PROD56:\n        _thread109.Thread(name='sites109',target=fila109,daemon=True).start()\n"+start)
    compile(s,'sites109','exec')
    return s.encode()
