"""Verificação isolada do serviço montado, sem tráfego real ou contas de clientes."""
def qa110(g):
    import tempfile, sqlite3, json, re, html, time
    from contextlib import closing
    from pathlib import Path
    from urllib.parse import urlsplit,urlencode
    from types import SimpleNamespace
    service=SimpleNamespace(active={})
    assert g['ENV56']=='dev' and not g['PROD56']
    origins=g['URL48']
    main=g['ADMIN110']
    home=g['HOME48']
    agents=origins['agents']
    path=g['PATH48']
    assert home==main+path and main not in origins.values() and g['CENT48']=='agents'
    assert 'adminFormDev' in g['ADMIN79'] and 'data-admin-origin="110"' in g['ADMIN79']
    assert 'const S109=' in g['ADMIN79'] and 'vincular110' in g['ADMIN79']
    device='Teste Admin Dev'
    def req(host,suffix='',obj=None,cookie='',origin=None,form=False,device=device):
        head={'Host':host[8:],'Cookie':cookie,'User-Agent':device,'X-Real-IP':'192.0.2.109'}
        if obj is None:method,body='GET',''
        else:
            method='POST'
            head.update({'Content-Type':'application/x-www-form-urlencoded' if form else 'application/json','Origin':host if origin is None else origin})
            body=urlencode(obj) if form else json.dumps(obj)
        return g['request48'](service,method,head,urlsplit(path+suffix),body)
    def intro(host,cookie=''):
        r=req(host,'api',{'act':'init'},cookie)
        assert r[0]==200
        return json.loads(r[1])
    def fields(r,dest):
        assert r[0]==200 and dest in html.unescape(r[1])
        pairs=re.findall(r'<input[^>]*name=["\']?(app|key)["\']?\s+value=["\']([^"\']+)',r[1])
        d=dict(pairs)
        assert 'key' in d
        return d
    def sid(r):
        c=r[3]
        assert 'Secure' in c and 'HttpOnly' in c and 'Domain=' not in c and 'Path=/' in c
        return c.split(';')[0]
    with tempfile.TemporaryDirectory() as td:
        g['DB']=Path(td)/'temp'
        g['IAM']=g['IAM48']()
        g['init48']()
        with closing(g['db48']()) as db:
            assert db.execute('pragma database_list').fetchone()[2]==td+'/admin48.sqlite'
            db.execute("insert into people(id,email,name,department,role,acl,status,version,bind) values(?,?,?,?,?,?,?,?,?)",
                ('teste110','qa@example.test','Exemplo','TI','Gestão',json.dumps({p:['consultar'] for p in g['PROJECT48']}),'Ativo',1,'[]'))
            db.commit()
            who=g['pick48'](db,'id','teste110')
            ctx=g['Context48']({'Host':main[8:],'User-Agent':device},'agents')
            primary=g['IAM'].session(who,ctx).split(';')[0]
        assert req(agents)[:2]==(303,home)
        assert req(agents,'?abrir=seo')[:2]==(303,home+'?abrir=seo')
        assert req(agents,'?abrir=https://example.test/')[:2]==(303,home)
        assert req(main)[0]==200 and not intro(main)['user']
        assert req(main,'api',{'act':'init'},primary,agents)[0]==403
        assert req(agents,'api',{'act':'adminPasswordDev'})[0]==403
        assert not intro(agents,primary)['user']
        info=intro(main,primary)
        assert info['user'] and info['home']==home and info['vincular110']
        first=req(agents,'?vincular110=inicio')
        start=fields(first,home+'vinculo110')
        assert req(main,'vinculo110',start,primary,main,True)[0]==403
        reply=req(main,'vinculo110',start,primary,agents,True)
        back=fields(reply,agents+path+'retorno110')
        assert req(main,'vinculo110',start,primary,agents,True)[0]==403
        assert req(agents,'retorno110',back,sid(first),agents,True)[0]==403
        end=req(agents,'retorno110',back,sid(first),main,True)
        assert end[:2]==(303,home)
        native=sid(end)
        assert primary!=native and not intro(main,native)['user'] and intro(agents,native)['user']
        assert not intro(main,primary)['vincular110']
        assert req(agents,'retorno110',back,sid(first),main,True)[0]==403
        assert req(agents,'?projeto=agents',cookie=native)[0]==200
        missing=req(agents,'?projeto=agents')
        again=fields(missing,home+'vinculo110')
        trip=fields(req(main,'vinculo110',again,primary,agents,True),agents+path+'retorno110')
        final=req(agents,'retorno110',trip,sid(missing),main,True)
        assert final[:2]==(303,home+'?abrir=agents') and not intro(agents,native)['user']
        native=sid(final)
        assert req(agents,'?projeto=agents',cookie=native)[0]==200
        print('QA110 Admin e Agentes | acesso, isolamento, troca única e origem OK')
        returns=[]
        for p,origin in origins.items():
            if p=='agents':continue
            first=req(origin)
            start=fields(first,home+'autorizar')
            assert req(main,'autorizar',start,primary,main,True)[0]==403
            second=req(main,'autorizar',start,primary,origin,True)
            back=fields(second,origin+path+'retorno')
            assert req(origin,'retorno',back,sid(first),agents,True)[0]==403
            final=req(origin,'retorno',back,sid(first),main,True)
            assert final[0]==303 and req(origin,'retorno',back,sid(first),main,True)[0]==403
            c=sid(final)
            assert intro(origin,c)['user'] and req(origin,cookie=c)[0]==200
            returns.append((origin,c))
            print('QA110 retorno e sessão OK',p)
        assert req(main,'api',{'act':'logout','csrf':info['csrf']},primary)[0]==200
        assert not any(intro(o,c)['user'] for o,c in [(main,primary),(agents,native)]+returns)
        print('QA110 encerramento unificado OK')
qa110(g)
