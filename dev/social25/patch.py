"""Atendimento no cliente e estúdio, mantendo o caminho autenticado de thread."""
def render25(page,js,css):
    def edit(key,value):
        nonlocal page
        if page.count(key)!=1:raise ValueError("Social 2.4 incompatível "+key[:32])
        page=page.replace(key,value,1)
    for key in ('data-social-release="2.4"','Social 2.4 · Dev','Homologação · Social 2.4'):
        edit(key,key.replace('2.4','2.5'))
    edit('</style>',css+'\n</style>')
    edit("chat:()=>panel('Conversa com a equipe',messages(w.threads)+(!admin||can('editar')?form('thread',field('text','Mensagem','','area',1800),'Enviar na conta'):''))","chat:chat25")
    edit('function render(){',js+'\nfunction render(){\n if(!a||!w.active)reset25();')
    edit(" hydrate();\n if(admin&&w.ai"," hydrate();\n if(tab==='chat')mount25();\n if(admin&&w.ai")
    edit(" if(op==='brand')return save23(f);"," if(op==='thread')return sendThread25(f,x);\n if(op==='brand')return save23(f);")
    edit('clearMedia();reset22();section23=0;','clearMedia();reset22();reset25();section23=0;')
    return page

def assemble25(raw):
    from pathlib import Path
    root=Path(__file__).resolve().parent
    read=lambda f:(root/f).read_text()
    src=raw.decode()
    marker='class Endpoint(BaseHTTPRequestHandler):'
    if src.count(marker)!=1 or 'def render25(' in src or 'PAGE74=render24(PAGE74,' not in src:raise ValueError('Requer 2.4')
    code=read('patch.py').split('def assemble25(')[0]
    code+='\nPAGE74=render25(PAGE74,'+repr(read('chat.js'))+','+repr(read('chat.css'))+')'
    src=src.replace(marker,"if not PROD56 and ENV56=='dev':\n"+'\n'.join('    '+line for line in code.splitlines())+'\n'+marker)
    compile(src,'api.py','exec')
    return src.encode()
