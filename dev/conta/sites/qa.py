"""Exercícios locais. Base provisória e respostas programadas. Proibido usar o provedor real aqui."""
def exercise109(g):
    import tempfile,threading,json
    from pathlib import Path
    from types import SimpleNamespace
    from contextlib import closing
    from datetime import timedelta
    with tempfile.TemporaryDirectory() as folder:
        assert g['ENV56']=='dev' and not g['PROD56']
        assert 'const S109=' in g['ADMIN79'] and "c49('sites109'" in g['ADMIN79']
        dbpath=Path(folder)/'stub'
        calls=[]; extra=[]; events=[]
        def check(ok,msg='negado'):
            if not ok:raise PermissionError(msg)
        def mock(rid,role,q):
            assert len(role.encode())<=360 and 'SEGREDO' not in q
            assert 'priv_' not in q and 'dados@' not in q
            if len(calls)==12:assert 'Orientações já verificadas' in q
            calls.append(rid)
            s=json.loads(q.split('\n')[0])['domain'].split('.')[0]
            a=g['prova109'](s)
            return (json.dumps(a) if 'Redator' in role else 'AJUSTAR' if 'garantido' in q else 'OK',210,320000)
        g.update(DB=dbpath,O='org-a',P='user-a',gate36=threading.BoundedSemaphore(1),generate36=mock,
            extra48=lambda *args:extra.append(True),permits48=lambda u,p,a:a in u['acl'].get(p,[]) or 'total' in u['acl'].get(p,[]),
            must48=check,Deny48=PermissionError)
        a=('org-a','user-a')
        api=g['admin49']
        u=dict(id=g['ROOT48'],acl={'sites':['total'],'agents':['total']})
        ctx=SimpleNamespace(app='sites',actor='Fictício',log=lambda *args:events.append(True))
        def act(action='get',pid='',v=0,sv=0,fields={},who=u,**rest):
            return api(None,ctx,who,None,dict(op='sites109',action=action,id=pid,v=v,sv=sv,fields=fields,**rest))
        def refuse(fn):
            try:fn()
            except (PermissionError,ValueError):return
            raise AssertionError('Operação deveria ser negada')
        def view(i):return act(pid=i)
        def new(s,k='Onepage'):return act('novo',fields=dict(scenario=s,kind=k))['id']
        def update(i,op,**fields):
            r=view(i)['row']
            return act(op,i,r['v'],r['sv'],fields)
        def tick():return g['ciclo109'](a)
        with closing(g['openPanel24']()) as db:
            assert db.execute('pragma database_list').fetchone()[2]==str(dbpath.parent/'clientes24.sqlite')
        assert not act()['rows']
        refuse(lambda:act('novo',fields=dict(scenario='moveis',kind='Onepage'),who=dict(id='outro',acl={'sites':['total']})))
        refuse(lambda:act(who=dict(id='x',acl={})))
        refuse(lambda:new('SEGREDO'))
        assert not g['ciclo109'](('outra','conta'))
        g['PROD56']=True
        assert not tick()
        g['PROD56']=False
        for _ in range(12):assert tick()
        assert not tick() and len(set(calls))==12
        school=act()['school']
        assert school['ready'] and all(x['state']=='ok' for x in school['cases'])
        assert not any(key in json.dumps(school) for key in ('headline','candidate','SEGREDO','Resultado garantido para todos'))
        print('QA109 escola | 4 casos x 3 exercícios, dois perfis, persistência e isolamento OK')
        for s,k,n in [('moveis','Onepage',1),('aula','Landing page',1),('oficina','Site completo',3)]:
            i=new(s,k)
            assert tick() and tick() and not tick()
            r=view(i)
            assert r['row']['state']=='Em revisão' and r['row']['pages']==n and all(x['ok'] for x in r['checks'])
            assert not r['row']['ready']
            refuse(lambda:update(i,'ok',confirm='sim'))
        assert len(extra)>=3
        update(i,'nota',note='SEGREDO')
        refuse(lambda:act('nota',i,0,0,dict(note='inválida')))
        update(i,'fix',reason='Mudar descrição')
        update(i,'restore',rev='1',confirm='sim')
        assert view(i)['row']['state']=='Rascunho' and view(i)['prior']==None
        assert act(pid=i,snapshot=2)['prior']['pages']
        update(i,'archive')
        refuse(lambda:update(i,'nota',note='não pode'))
        update(i,'archive')
        update(i,'planejar',due='2027-01-24',priority='Alta',owner='Faísca')
        g['P']='user-b'
        assert not act()['rows']
        refuse(lambda:view(i))
        g['P']=a[1]
        custom=g['briefing109']('servico','Onepage')
        custom.update(name='SEGREDO',domain='')
        i=act('novo',fields=custom)['id']
        assert view(i)['row']['auto']=='waiting'
        update(i,'briefing',**dict(custom,domain='ficticio.example.test'))
        assert not tick() and view(i)['row']['pages']==1
        # Briefings próprios ficam no processamento local. Acionar sem intervenção da equipe.
        seen=len(calls)
        for kind,count in [('Onepage',1),('Landing page',1),('Site completo',3)]:
            private=dict(custom,kind=kind,domain='exemplo.example.test',priv_email='',priv_mode='leitura')
            pid=act('novo',fields=private)['id']
            assert view(pid)['row']['auto']=='waiting' and not view(pid)['row']['pages']
            update(pid,'briefing',**dict(private,priv_email='dados@exemplo.example.test'))
            current=view(pid)
            assert current['row']['auto']=='local' and current['row']['state']=='Em revisão'
            assert current['row']['pages']==count and all(x['ok'] for x in current['checks'])
            assert not current['row']['ready'] and not tick() and len(calls)==seen
            with closing(g['openPanel24']()) as db:
                obj=g['EquipeSites109'](db,'cliente',dict(id=pid),{})
                assert g['SitesPrivacy'].current(obj.scope,pid,obj.data)
                obj.b=dict(id=pid,op='ok',v=str(obj.version),confirm='sim')
                obj.change(db)
                obj.load(db)
                obj.b=dict(id=pid,op='check',v=str(obj.version),domain_ok='sim',content_ok='sim',privacy_ok='sim')
                proof=obj.data.pop('privacy_review')
                refuse(lambda:obj.change(db))
                obj.data['privacy_review']=proof
                obj.change(db)
                assert view(pid)['row']['ready']
                obj.load(db)
                obj.b=dict(private,id=pid,op='briefing',v=str(obj.version),priv_email='novo@exemplo.example.test')
                obj.change(db)
                assert not view(pid)['row']['ready']
        print('QA privacidade | espera, retomada, três formatos, revisão por versão e nenhum envio externo OK')
        with closing(g['openPanel24']()) as db:
            obj=g['EquipeSites109'](db,'cliente',dict(id=i),{})
            obj.b=dict(id=i,op='ticket',v=str(obj.version),topic='Marca',detail='Trocar logo')
            obj.change(db)
        assert view(i)['tickets'][0]['responses109'][0]['auto']
        update(i,'resposta',pos='0',answer='Teste',close='sim',confirm='sim')
        assert view(i)['row']['opened']==0
        update(i,'reabrir',pos='0')
        assert view(i)['row']['opened']==1
        print('QA109 jornada | 3 formatos, prévias, acesso, versões, arquivo e manutenção OK')
        for v in ['<script>','https://x.com','PROMESSA GARANTIDA','email@example.test','segredo','R$ 9']:
            refuse(lambda:g['validar109'](json.dumps(dict(g['prova109']('aula'),headline=v))))
        g['generate36']=lambda *args:('inválido',123,31)
        i=new('aula')
        assert tick() and tick() and not tick() and view(i)['row']['auto']=='blocked'
        g['generate36']=lambda *args:(_ for _ in ()).throw(TimeoutError())
        i=new('aula')
        assert tick() and not tick() and view(i)['row']['auto']=='unknown'
        g['generate36']=mock
        i=new('oficina')
        assert tick()
        update(i,'archive')
        assert not tick() and view(i)['row']['auto']=='stale'
        print('QA109 qualidade | dados inválidos, falha, limite de correções, versão vencida e sem reenvio OK')
        with closing(g['openPanel24']()) as db:
            day=act()['budget']['day']
            for t in range(99-act()['budget']['count']):
                g['save24'](db,(*a,'sites-uso109'),'dummy'+str(t),0,day,{})
            db.commit()
        new('aula')
        new('moveis')
        with closing(g['openPanel24']()) as db:
            unit=g['reservar109'](db,a)
            assert unit and not g['reservar109'](db,a)
        assert act()['budget']['used']==1_000_000_000 and not tick()
        today=g['now24']()
        g['now24']=lambda:today+timedelta(days=1)
        assert act()['budget']['used']==0
        for _ in range(3):assert tick()
        s=act()['school']
        assert s['round']==2 and s['recent'][0]['ok']==12 and s['ready']
        g['now24']=lambda:today+timedelta(days=2)
        g['generate36']=lambda *args:('OK',280,330000)
        for _ in range(3):assert tick()
        assert not act()['school']['ready'] and not tick()
        print('QA109 orçamento | reserva 100, bloqueio 101, virada de dia, falha do auditor impede aplicação OK')
exercise109(g)
