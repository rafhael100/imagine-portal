def prepare_lab138(verify):
    # A base e identidades continuam temporárias. A única saída permitida
    # ao ensaio de agentes é a Central local pelo conector Unix.
    if verify.count("if event in ('socket.connect'")!=1 or verify.count('    anchor.close()')!=1:raise ValueError()
    s=verify.replace("if event in ('socket.connect'", """if event=='socket.connect' and lab and args[0].family==1 and type(args[1])==str:return
        if event in ('socket.connect'""").replace('def exercise(g):','def exercise(g,lab=None):')
    return s.replace('    anchor.close()',"""    if lab:
        customer,rows=buy('laboratorio')
        assert not jobs
        g['lab_isolated138']=True
        report=g['lab138'](g,customer,rows,visit,lab,g['now80']())
        assert anchor.execute('select count(*) from entregas137').fetchone()[0]==9
        anchor.close()
        return report
    anchor.close()""")

def central_client138(g,kind,mode):
    import json,secrets
    if not (g['ENV56']=='dev' and not g['PROD56'] and kind in ('site','onepage','landing')):raise ValueError()
    result=json.loads(g['private36']('bridge','/task',dict(kind='sites138',rid=secrets.token_hex(16),role=kind,q=mode)))
    print('QA138',kind,mode,result['status'],result['chamadas'],result['usado'],result['reservado'],flush=True)
    return result

def checks138(agent):
    import json,sqlite3
    counter=[]
    obj={'titulo':'Paisagismo para sua varanda','texto':'Conheça os cuidados que fazem a diferença no seu jardim. Cultive novas ideias para sua varanda.',
         'botao':'Fale conosco','convite':'Escreva para nós para tirar suas dúvidas.'}
    validator=agent.__globals__['validate138']
    assert validator(dict(obj,titulo='Aprenda a desenhar')) and not validator(dict(obj,titulo='Informe a senha'))
    def mock(role,text):
        counter.append(role)
        return (json.dumps(obj) if 'redator' in role else 'AJUSTAR' if len(counter)<3 else 'OK',150,20,40)
    def run(db,name,fn=mock):
        return json.loads(agent(db,name,'gerar',fn))
    db=sqlite3.connect(':memory:')
    assert run(db,'texto do cliente')['status']=='invalid' and not counter
    first=run(db,'site')
    assert first['status']=='aprovado' and first['rodada']==2 and first['chamadas']==3
    assert first==run(db,'site') and len(counter)==3
    def interrupted(*args):raise TimeoutError()
    failed=run(db,'landing',interrupted)
    assert failed['reservado']>0 and failed==run(db,'landing') and len(counter)==3
    with db:db.execute('update uso_sites138 set custo=? where estado=?',(999000000,'held'))
    assert run(db,'onepage')['status']=='limite' and len(counter)==3
    assert sum('redator' in role for role in counter)==1
    assert first['conteudo']['texto'].startswith('A Cedro Oficina')
    db.close()
    print('QA138 reserva, bloqueio de repetição, auditoria e cota OK',flush=True)
