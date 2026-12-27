"""Rotinas funcionais com dados sintéticos em SQLite temporário. Sem serviços externos."""
def ensaio111(g):
    from contextlib import closing
    from pathlib import Path
    from types import SimpleNamespace
    from tempfile import TemporaryDirectory
    import json
    assert g['ENV56']=='dev' and not g['PROD56']
    h=g['ADMIN79']
    assert 'data-forms="111"' in h and h.count('const formKey111=')==3
    assert "adminPanel82('list',el('query82').value,el('filter82').value)" in h
    assert "filter.value=state111;filter.onchange()" in h
    with TemporaryDirectory() as td:
        g.update(DB=Path(td)/'qa',O='empresa-teste',P='pessoa-teste')
        confirm=[]
        # Prova de segundo fator substituída apenas dentro do processo descartável.
        g['extra48']=lambda *a:confirm.append(True)
        g['init48']()
        u=dict(id=g['ROOT48'],email='qa@example.test')
        ctx=SimpleNamespace(app='whatsapp',actor='QA',log=lambda *a,**kw:None)
        def rejected(fn):
            try:fn()
            except (g['Deny48'],ValueError,PermissionError):return
            raise AssertionError('A operação deveria ser recusada')
        with closing(g['db48']()) as db,db:
            assert Path(db.execute('pragma database_list').fetchone()[2]).parent==Path(td)
            def task(op,**b):
                return g['command48'](db,ctx,u,None,dict(act=op,**b),'whatsapp')
            def row():return db.execute('select * from tasks').fetchone()
            task('criar',title='Atendimento fictício',note='Teste local')
            i=row()['id']
            task('editar',id=i,rev=1,title='Acompanhamento',note='Teste atualizado')
            assert row()['rev']==2 and row()['title']=='Acompanhamento'
            rejected(lambda:task('editar',id=i,rev=1,title='Atrasado',note='X'))
            task('aprovar',id=i,rev=2)
            assert row()['state']=='Aprovado'
            print('QA111 WhatsApp | registro, edição, conflito e aprovação local OK')
            def call(p,op,**b):
                ctx.app=p
                return g['admin49'](db,ctx,u,None,dict(op=op,**b))
            sale=dict(title='Empresa fictícia',service='Simulação',price='99,90',terms='Sem validade')
            def move(stage,id='',v=0,amount='99,90'):
                return call('comercial','sale',state=stage,id=id,v=v,**dict(sale,price=amount))['id']
            rejected(lambda:move('Contrato'))
            i=move('Novo')
            for rev,s in enumerate(['Proposta','Aceita','Contrato','Concluído'],1):
                if rev==3:rejected(lambda:move(s,i,rev,'149,90'))
                assert move(s,i,rev)==i
            assert len(call('comercial','history',id=i)['history'])==5
            print('QA111 Comercial | proposta, aprovação, bloqueio de preço e histórico OK')
            course=dict(title='Trilha fictícia',number='',v='0',id='')
            for j in '012':
                course.update({k+j:v for k,v in dict(topic='Aula '+j,material='Roteiro de teste',
                      quiz='Teste?',a='Sim',b='Não',correct='0').items()})
            key=call('universidade','course',**course)['id']
            idx=g['list49'](db,'universidade')[key]['number']
            assert len(g['teach49'](db)[idx][1])==3 and len(confirm)>=2
            db.commit()
            lab=g.get('openPanel24') or g['store24']
            with closing(lab()) as x:
                assert Path(x.execute('pragma database_list').fetchone()[2]).parent==Path(td)
                scope=(g['O'],g['P'],'universidade')
                def attempt(op,v,k,**data):
                    return g['change24'](x,scope,dict(i=idx,op=op,v=str(v),lesson=str(k),**data))
                attempt('quiz',0,0,answer='1')
                assert not g['all24'](x,scope)[idx][2].get('passed')
                for j in range(3):attempt('quiz',j+1,j,answer='0')
                attempt('note',4,1,note='Lembrete fictício')
                d=g['all24'](x,scope)[idx][2]
                assert len(d['passed'])==3 and d['notes']['1']=='Lembrete fictício'
                assert not g['all24'](x,('outra',scope[1],scope[2]))
            print('QA111 Universidade | criação, resposta incorreta, 3 aulas, nota e isolamento OK')
            day=g['now24']().date().isoformat()
            for product in ['seo','performance']:
                rec=dict(name='Laboratório',url='https://example.test/guia',copy='Texto de teste')
                if product=='seo':
                    rec.update(key='guia',headline='Guia de teste',description='Página fictícia',h1='Guia de teste')
                    metrics=dict(rank='2,15')
                else:
                    rec.update(kind='Google Ads',budget='500',start=day,end=day,goal='Leads',audience='Público fictício')
                    metrics=dict(cost='30',leads='3',sales='100')
                i=call(product,'edit',**rec)['id']
                def step(op,v,**values):return call(product,op,v=v,id=i,**values)
                step('review',1)
                step('fix',2,reason='Ajustar o texto')
                step('edit',3,**dict(rec,copy='Conteúdo atualizado'))
                step('review',4)
                step('ok',5)
                assert step('open',6)['d']['state']=='Aprovado'
                rejected(lambda:step('stats',6,day=day,views='2',hits='3',**metrics))
                step('stats',6,day=day,views='50',hits='5',**metrics)
                assert step('open',7)['d']['series'][day]['hits']==5
                step('archive',7)
                assert step('open',8)['liveArch']
                step('archive',8)
                result=step('open',9)
                assert not result['liveArch'] and len(result['history'])==9
                print('QA111',product,'| revisão, ajustes, aprovação, métricas, arquivo e reativação OK')
