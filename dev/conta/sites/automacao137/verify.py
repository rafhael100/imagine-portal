"""Testes com a versão montada em um processo descartável de homologação."""
def exercise(g):
    import sqlite3, secrets, json, sys, io
    from types import SimpleNamespace
    from urllib.parse import urlsplit,parse_qs
    from cryptography.fernet import Fernet
    from contextlib import closing
    assert __debug__ and g['ENV56']=='dev' and not g['PROD56']
    uri='file:exemplo'+secrets.token_hex(10)+'?mode=memory&cache=shared'
    def guard(event,args):
        if event=='sqlite3.connect' and args[0]!=uri:raise RuntimeError('Base externa bloqueada')
        if event in ('socket.connect','socket.sendto','subprocess.Popen','os.system'):raise RuntimeError('Saída bloqueada')
        if event=='open' and len(args)>=3 and isinstance(args[2],int) and args[2]&3:raise RuntimeError('Escrita externa bloqueada')
    sys.addaudithook(guard)
    def conn():
        db=sqlite3.connect(uri,uri=True)
        db.row_factory=sqlite3.Row
        return db
    anchor=conn()
    anchor.execute('create table central75(k text primary key,v integer,data text)')
    key=Fernet(Fernet.generate_key())
    jobs=[]
    def gateway(data):
        number=data['id']
        return dict(ok=True,id=number,ref='imagine80-pix-'+number,due=data['due'],value=data['value'],
                    payment='pay_'+number,status='RECEIVED' if data['op']=='confirm' else 'PENDING')
    g.update(con74=conn,secret48=lambda:key,schedule80=lambda *v:jobs.append(v),gateway80=gateway,
             activePortal74=lambda *x:None,day74=lambda:'2026-12-22')
    g['init80']()
    req=SimpleNamespace(headers={'User-Agent':'Exemplo','X-Real-IP':'127.0.0.1'},server=SimpleNamespace(grants=None))
    def buy(login):
        pw=secrets.token_hex(15)
        ticket=g['auth80'](dict(op='signup',login=login,company='Loja Fictícia',demo=True,password=pw),'teste')
        who=g['buyer80'](ticket)
        def send(op,**kw):return g['client82'](req,who,dict(op=op,**kw))
        cart=dict(site=3,landing=3,onepage=3)
        quote=g['cart80'](cart,10,g['day74']())
        pack=send('prepare82',document='00000000000000',role='Diretora',rep='Ana Exemplo',day=10,
                  version=quote['version'],cart=cart,nonce=secrets.token_hex(16))
        seed=send('enroll82',password=pw)['seed']
        opts=dict(id=pack['id'],authorized=True,checked=[v['num'] for v in pack['docs']],challenge=pack['challenge'],
                  otp=g['otp48'](seed,g['now80']()//30))
        for _ in range(2):assert send('accept82',**opts)['order']==pack['id']
        def rows():return g['client83'](who,{'action':'list'})['rows']
        assert not rows()
        g['reconcile80'](*jobs.pop())
        assert not rows()
        for _ in range(2):g['reconcile80'](who['k'],pack['id'],'confirm')
        assert len(rows())==3
        return who,rows()
    def deny(fn,*args,**kw):
        try:fn(*args,**kw)
        except g['Invalid80']:return
        raise AssertionError('Esperava recusa')
    def visit(who,url):
        with closing(conn()) as db:
            db.execute('begin')
            return g['sites137'].page(db,who['k'],parse_qs(urlsplit(url).query))
    first,second=buy('pessoaum'),buy('pessoadois')
    assert not jobs
    for (user,rows),other in ((first,second[0]),(second,first[0])):
        for item in rows:
            n=item['num']
            def detail():return g['client83'](user,dict(action='detail',num=n))
            def step(op,d,**kw):
                info=d['site137']
                return g['client83'](user,dict(action=op,num=n,rev=d['rev'],ver137=info['ver'],hash137=info['hash'],**kw))
            d=detail()
            assert d['stage']=='brief'
            brand='Loja Ipê' if user==first[0] else 'Loja Cedro'
            ans=[brand,'','Criamos móveis para a sua casa.','Estantes e armários\nMesas sob medida','',
                 'loja@example.test',brand,'dados@example.test','Orçamentos por trinta dias sem repasse.','#ef9120']
            deny(step,'brief',d,values=ans[:-1])
            deny(step,'brief',d,values=['<script>']+ans[1:])
            before=g['sites137'].review
            try:
                def fail(*args):raise RuntimeError('simulado')
                g['sites137'].review=fail
                try:step('brief',d,values=ans)
                except RuntimeError as e:assert str(e)=='simulado'
                else:raise AssertionError()
            finally:g['sites137'].review=before
            assert detail()['stage']=='brief' and detail()['rev']==d['rev']
            v=step('brief',d,values=ans)
            assert v['stage']=='review'
            pages=v['site137']['pages']
            assert len(pages)==(3 if item['offer']=='site' else 1)
            for url in pages.values():
                assert brand in visit(user,url)
                deny(visit,other,url)
            deny(step,'brief',d,values=ans)
            deny(step,'approve',v,confirmed=False)
            ans[1]='Conheça nossos móveis'
            v2=step('revise',v,values=ans)
            deny(step,'approve',v,confirmed=True)
            deny(visit,user,pages['inicio'])
            closed=step('approve',v2,confirmed=True)
            assert closed['stage']=='done'
            deny(step,'approve',v2,confirmed=True)
            final=closed['site137']['pages']['inicio']
            assert ans[1] in visit(user,final)
            with anchor:anchor.execute("update sales80 set state='review' where k=?",(user['k'],))
            deny(visit,user,final)
            with anchor:anchor.execute("update sales80 set state='paid' where k=?",(user['k'],))
            with anchor:anchor.execute("update versoes137 set body=replace(body,'preferencias','ausente') where pid=? and ver=2",(v['site137']['pid'],))
            deny(visit,user,final)
    assert anchor.execute('select count(*) from entregas137').fetchone()[0]==6
    assert anchor.execute('select count(*) from projetos137').fetchone()[0]==6
    anchor.close()
    print('QA137 OK 6/6 sites, 12 versoes, 2 empresas, falha, retomada e isolamento',flush=True)
