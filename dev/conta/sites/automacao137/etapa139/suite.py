"""Exercício para processo temporário Dev com servidor e pagamentos isolados."""
def budget139():
    import sqlite3,json
    db=sqlite3.connect(':memory:')
    one,two='a'*32,'b'*32
    calls=[]
    def stub(role,text):
        calls.append([role,text])
        return ('OK',120,20,30)
    def ask(site,version,fn=stub,content='dados'):
        return quota139(db,site,version,'autor','papel',content,fn,sandbox=False)
    assert ask(one,1)==ask(one,1)==('ok','OK') and len(calls)==1
    assert ask(one,1,content='diferente')[0]=='conflito'
    with db:db.execute('update uso_sites138 set custo=?',(USD139-1000,))
    assert ask(one,2)[0]=='limite' and len(calls)==1 and ask(two,1)[0]=='ok'
    def timeout(*args):raise TimeoutError()
    assert ask(two,2,timeout)==ask(two,2)==('reserva',None)
    assert len(calls)==2
    assert json.loads(dev139(db,two,'livre.1',stub))['status']=='bloqueado'
    assert editor139(db,two,4,['Exemplo','Usuário a@b.com','agenda'],stub,sandbox=False)['status']=='dados'
    assert editor139(db,two,4,FICHAS139['site'],stub)['status']=='limite'
    assert len(calls)==2
    db.close()
    print('QA139 custo por site, cota compartilhada Dev, reserva e repetição OK',flush=True)

def scenario139(g,verify,live=False,save=None):
    import json,sqlite3
    budget139()
    if 'http' in g:assert hasattr(g['http'],'HTTPConnection'), 'Conector HTTP do Portal indisponível'
    engine=g['sites137']
    assert engine.dev() and engine.edge is None
    for invalid in ('http://demo.test','admin@exemplo.test','../demo.test','demo.test:123','*.*','a.test.','127.0.0.1','[::1]'):
        assert not g['hostname139'](invalid)
    db=sqlite3.connect(':memory:')
    counter=[]
    def stub(role,text):
        counter.append(role)
        assert 'example.test' not in text and 'privacidade' not in text
        obj={'titulo':'Conheça nosso trabalho','texto':'Criamos produtos para o seu dia a dia. Conheça nossos projetos e nossa proposta.','botao':'Fale conosco','convite':'Tire suas dúvidas por e-mail.'}
        return (json.dumps(obj) if 'redator' in role else 'OK',220,20,60)
    def demo(pid,v,kind,source):
        assert source==FICHAS139[kind]
        return editor139(db,pid,v,source,stub)
    if not live:engine.author=demo
    def tests(buy,deny,anchor,other,visit,serve):
        user,rows=buy('atelier')
        def call(act,z,**otherargs):
            p=z['site137']
            body=dict(action=act,num=z['num'],rev=z['rev'],ver137=p['ver'],hash137=p['hash'],
                 host139=p.get('host',''),publish139=bool(p.get('host')),manifest139=p.get('manifest'))
            return g['client83'](user,dict(body,**otherargs))
        examples={}
        for item in rows:
            n,kind=item['num'],item['offer']
            def detail():return g['client83'](user,dict(action='detail',num=n))
            start=detail()
            fixture=start['site137']['fixture']
            brand,about,menu=fixture
            host=start['site137']['testDomain']
            ans=[brand,'',about,menu,'','contato@example.test',brand,'dados@example.test',
                 'Pedidos de contato por e-mail por trinta dias, sem repasse para publicidade.','#B35924']
            deny(call,'brief',start,values=ans,host139='empresa.com')
            deny(call,'brief',start,values=['Outra Marca']+ans[1:],ai139=True,host139=host)
            z=call('brief',start,values=ans,ai139=True,host139=host)
            assert z['site137']['flow']=='fila' and z['stage']=='ready'
            deny(call,'approve',z,confirmed=True)
            deny(call,'brief',start,values=ans,ai139=True,host139=host)
            assert engine.tick()
            v=detail()
            print('QA139',kind,v['stage'],v['site137']['ai'],flush=True)
            assert v['stage']=='review' and v['site137']['ai']=='aprovado'
            assert not engine.tick()
            deny(call,'approve',v,confirmed=True,publish139=False)
            deny(call,'approve',v,confirmed=True,host139='outro.test')
            deny(call,'approve',v,confirmed=True,manifest139='1'*64)
            deny(g['client83'],other,dict(action='approve',num=n,confirmed=True))
            assert anchor.execute('select count(*) from entregas137 where pid=?',(v['site137']['pid'],)).fetchone()[0]==0
            assert len(v['site137']['manifest'])==64
            for url in v['site137']['pages'].values():
                assert 'sessão do Portal' not in visit(user,url)
                assert serve(other,url)[0] in (403,404)
            if live and kind!='landing':
                u=v
            else:
                u=call('revise',v,values=ans,host139='nova-'+host,ai139=False)
                deny(call,'approve',v,confirmed=True)
                deny(call,'approve',u,confirmed=True,manifest139=v['site137']['manifest'])
                assert u['site137']['manifest']!=v['site137']['manifest']
            approved=call('approve',u,confirmed=True)
            assert approved['site137']['flow']=='publicar'
            deny(call,'approve',u,confirmed=True)
            pid=v['site137']['pid']
            with anchor:anchor.execute("update sales80 set state='review' where k=?",(user['k'],))
            assert engine.tick()
            assert anchor.execute('select estado from pedidos139 where pid=? order by ver desc limit 1',(pid,)).fetchone()[0]=='publicar'
            with anchor:
                anchor.execute("update sales80 set state='paid' where k=?",(user['k'],))
                anchor.execute('update pedidos139 set until139=0 where pid=? and estado="publicar"',(pid,))
            assert engine.tick() and not engine.tick()
            last=detail()
            assert last['site137']['flow']=='simulado'
            assert anchor.execute('select count(*) from entregas137 where pid=?',(pid,)).fetchone()[0]==1
            r=engine.get(anchor,n,user['k'])
            stamp,docs=engine.artifact(anchor,r,engine.task(anchor,r))
            assert stamp==u['site137']['manifest']
            for path,body in docs.items():
                assert 'site137' not in body and '<script' not in body and 'Portal' not in body
                assert 'preferencias' in body and 'privacidade' in body
            examples[kind]=dict(start=start,queued=z,review=v,changed=u,accepted=approved,last=last,docs=docs)
        if save:save(examples)
        print('QA139 3/3 projetos, aprovacao vinculada, pagamento revogado e entrega isolada OK',flush=True)
    env={'run139':tests}
    if live:verify=swap139(verify,"if event in ('socket.connect'", """if event=='socket.connect' and args[0].family==1 and type(args[1])==str:return
        if event in ('socket.connect'""")
    exec(swap139(verify,'    anchor.close()','    run139(buy,deny,anchor,second[0],visit,serve)\n    anchor.close()'),env)
    env['exercise'](g)
    if not live:assert len(counter)==6
