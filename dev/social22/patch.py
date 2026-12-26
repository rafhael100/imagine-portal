def render22(page, js, css):
    def edit(old,new):
        nonlocal page
        if page.count(old)!=1:
            raise ValueError('Base 2.1 incompatível com '+old[:45])
        page=page.replace(old,new,1)
    edit('data-valor="2.1" data-social-panel','data-valor="2.1" data-social-release="2.2" data-social-panel')
    edit('Social 2.1 · Dev','Social 2.2 · Dev')
    page=page.replace('</style>',css+'\n</style>',1)
    edit("function login(){","function login(){\n if(!fin)return login22();")
    old='<form method="post" action="/via-conta/sair"><button>Sair</button></form>'
    edit(':'+chr(96)+old+chr(96),':fin?' +chr(96)+old+chr(96)+":btn('exit22','Sair')")
    edit("['cal','Calendário'],['review','Aprovações']", "['cal','Calendário'],['trail','Trilha do serviço','studio'],['review','Aprovações']")
    edit("cal:calendar,review:", "cal:calendar,trail:trail22,review:")
    edit("</div>'+menu+","</div>'+next22()+menu+")
    before, start, rest = page.partition('function calendar(){')
    _, end, after = rest.partition('function detail(p){')
    if not start or not end or start in rest:
        raise ValueError('Calendário não identificado')
    page=before+js+'\n'+end+after
    edit(" case 'reload':", " case 'exit22':return exit22();\n case 'plan22':return plan22(id);\n case 'shown22':return shown22(id);\n case 'reload':")
    edit(" if(op==='new'||op==='edit')x.media=selected;", " if(op==='new'||op==='edit')x.media=selected;\n if(op==='plan22'||op==='shown22'){x.revision=Number(x.revision);if(op==='plan22')x.posts=fd.getAll('posts22')}")
    edit("clearMedia();data={k:t.value}","clearMedia();reset22();data={k:t.value}")
    return page

def assemble22(base):
    from pathlib import Path
    folder=Path(__file__).resolve().parent
    read=lambda name:(folder/name).read_text()
    s=base.decode()
    anchor='class Endpoint(BaseHTTPRequestHandler):'
    if s.count(anchor)!=1 or 'def render22(' in s or 'PAGE74=render2(PAGE74,' not in s:
        raise ValueError('Esperado Social 2.1')
    helpers=read('patch.py').split('def assemble22(')[0]
    src=helpers+'\n'+read('service.py')+'\nPAGE74=render22(PAGE74,'+repr(read('app.js'))+','+repr(read('calendar.css'))+')\n'
    s=s.replace(anchor,"if not PROD56 and ENV56=='dev':\n"+'\n'.join('    '+line for line in src.splitlines())+'\n'+anchor,1)
    compile(s,'api.py','exec')
    return s.encode()
