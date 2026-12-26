def render24(page,js,css):
    def edit(a,b):
        nonlocal page
        if page.count(a)!=1:raise ValueError('Base Social 2.3 incompatível '+a[:40])
        page=page.replace(a,b,1)
    edit('data-social-release="2.3"','data-social-release="2.4"')
    edit('Social 2.3 · Dev','Social 2.4 · Dev')
    edit('Homologação · Social 2.3','Homologação · Social 2.4')
    page=page.replace('</style>',css+'\n</style>',1)
    before,start,rest=page.partition('function network(){')
    old,end,tail=rest.partition('const get=id=>w.posts.find(')
    if not start or not end or 'Imagine Marketing' not in old or start in rest:raise ValueError('Base de redes')
    page=before+js+'\n'+end+tail
    edit("begin:'Login iniciado na Meta'", "request24:'Ativação solicitada',withdraw24:'Pedido retirado',triage24:'Avaliação do pedido',begin24:'Conexão iniciada',callback24:'Acesso recebido',choose24:'Destino selecionado',check24:'Verificação de acesso',unlink24:'Canal desconectado',begin:'Login iniciado na Meta'")
    edit(" case 'expand':", " case 'results24':case 'seeReport24':case 'pages24':case 'help24':case 'triage24':case 'connectMeta24':case 'request24':case 'withdraw24':case 'begin24':case 'choose24':case 'unlink24':return manage24(op,id);\n case 'check24':await api(op,{id});return finish(w.channels24[id].linked?'Acesso conferido.':'Acesso não confirmado. Confira a conexão.');\n case 'expand':")
    edit(" if(op==='svLink')x.amount=", " if(['request24','triage24','withdraw24','unlink24','choose24'].includes(op)){\n  const messages={request24:'Pedido registrado. Acompanhe a análise no cartão do canal.',triage24:'Orientação registrada para o cliente.',withdraw24:'Pedido retirado. Seu plano continua igual.',unlink24:'Acesso removido do Social.',choose24:'Destino verificado e vinculado. Nenhum conteúdo foi publicado.'};\n  await api(op,{...x,id});return finish(messages[op]);\n }\n if(op==='svLink')x.amount=")
    edit(" if(op==='addNetwork'){", " if(op==='begin24'){const d=await api(op,{id,confirm:x.confirm});location.assign(d.go);return}\n if(op==='addNetwork'){")
    edit(" if(callback&&a){", " if(callback&&a){\n if(q.has('canal24')||q.get('state')?.startsWith('s24-'))return await return24(q);")
    edit("O Social preserva a conexão e o destino atuais.", "A página atual continuará selecionada.")
    edit("Remove o token do Social e interrompe as leituras. Revogue o acesso do aplicativo no Facebook se desejar remover também as autorizações na Meta.", "Remove o acesso local ao Facebook e ao Instagram. Limpa os dados de leitura e pode pausar peças em aprovação ou agendadas no Portal. Para revogar as permissões externas, revise o aplicativo no Facebook.")
    edit(" case 'sync':case 'demo':", " case 'sync':await api(op);return finish('Leitura concluída. Confira os resultados e os avisos da Meta.');\n case 'demo':")
    return page

def assemble24(raw):
    from pathlib import Path
    root=Path(__file__).resolve().parent
    read=lambda f:(root/f).read_text()
    src=raw.decode()
    marker='class Endpoint(BaseHTTPRequestHandler):'
    if src.count(marker)!=1 or 'def render24(' in src or 'PAGE74=render23(PAGE74,' not in src:raise ValueError('Requer 2.3')
    code=read('patch.py').split('def assemble24(')[0]+'\n'+read('providers.py')+'\n'+read('service.py')
    code+='\nPAGE74=render24(PAGE74,'+repr(read('channels.js'))+','+repr(read('channels.css'))+')'
    src=src.replace(marker,"if not PROD56 and ENV56=='dev':\n"+'\n'.join('    '+line for line in code.splitlines())+'\n'+marker)
    compile(src,'api.py','exec')
    return src.encode()
