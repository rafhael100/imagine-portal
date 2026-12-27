"""Correções de homologação. Instalação a partir das cópias privadas conferidas no Dev."""
import ast,hashlib,os,sys,re,json,time,subprocess,fcntl,tempfile,traceback
from pathlib import Path
from textwrap import indent,dedent
def check(x,label):
    if not x:raise RuntimeError(label)
def once(s,a,b):
    check(s.count(a)==1,'ponto '+hashlib.sha256(a.encode()).hexdigest()[:10]+' n='+str(s.count(a)))
    return s.replace(a,b,1)
def change(s,name,fix):
    match=list(re.finditer(r'(?m)^([ ]*)def '+name+r'\(',s))
    check(len(match)==1,'funcao '+name+' '+str(len(match)))
    m=match[0];i=m.start();pad=m.group(1)
    end=re.search('(?m)^ {0,'+str(len(pad))+r'}[^ \n]',s[s.index("\n",m.end()):])
    j=s.index("\n",m.end())+end.start() if end else len(s)
    return s[:i]+indent(fix(dedent(s[i:j])),pad)+s[j:]
def commerce(s):
    s=once(s,'max(17000,(budget+2)//5)','max(19000,(budget+2)//5)')
    s=s.replace('max(17000,(base+2)//5)','max(19000,(base+2)//5)')
    check(s.count('Math.max(17000,Math.round(val[c]/5))') in (1,2),'calculadoras')
    s=s.replace('Math.max(17000,Math.round(val[c]/5))','Math.max(19000,Math.round(val[c]/5))')
    for suffix in (' por canal',' mensais por canal','. Para R$ 1.500',',00 por canal',' por mês'):
        s=s.replace('R$ 170'+suffix,'R$ 190'+suffix)
    s=change(s,'catalog80',lambda x:once(x,'in PLANS74.items()',"""in {'Essencial':[49900,8,8,0],'Profissional':[99900,12,16,4],'Escala':[149000,20,30,8]}.items()"""))
    s=change(s,'cart80',lambda x:once(x,'            add(k,name,c[1],detail)',"""            add(k,name,c[1],detail)
            if k=='social':add(k,'Implantação do Social',79000,'Pagamento único','setup')"""))
    s=change(s,'textItems82',lambda x:once(x,"        elif x['kind']=='setup':", """        elif x['kind']=='setup' and x['p']=='social':text+='Implantação de '+value82(x['amount'])+' sem recorrência.'
        elif x['kind']=='setup':"""))
    s=change(s,'extras81',lambda x:once(x,'def extras81(k,cat):',"""def extras81(k,cat):
    if k=='social':return 'Implantação de R$ 790 em pagamento único. Primeira mensalidade proporcional ao vencimento.'"""))
    s=change(s,'form81',lambda x:once(x,"if k=='social':","if k=='social':\n            more+='<small>Implantação única de R$ 790</small>'"))
    # JS81 pode estar serializado como string Python com apóstrofos escapados.
    for q in ["'","\\'"]:
        key="['Ativação','Sem custo']".replace("'",q)
        if key in s:
            s=once(s,key,"k==='social'?['Implantação única',fmt(79000)]:['Ativação','Sem custo']".replace("'",q))
            break
    else:raise RuntimeError('calculadora')
    # O banco pode guardar uma versão anterior do texto do modelo. Ajuste apenas o novo documento.
    s=change(s,'draft82',lambda x:once(x,'        body=body82(n,m,profile,',"""        if z['offer']=='performance':
            m=dict(m,text=m['text'].replace('mínimo de R$ '+'170,00 por canal.','mínimo de R$ 190,00 por canal.'))
            require82('R$ '+'170' not in m['text'] and '190' in m['text'],'Confira o modelo vigente da gestão por canal.',409)
        body=body82(n,m,profile,"""))
    return s
def idea(s):
 # Contexto apenas no objeto da tela atual. Limpar continua chamando list.
 s=once(s,'registry82=a;const rows=a.rows;',"""registry82=a;registry82.origin116={tab,search};const rows=a.rows;""")
 s=once(s,"ab82('list','← Central de Contratos')","ab82('back116','← Central de Contratos')")
 s=once(s,"if(op==='open')return adminOpen82(id);","""if(op==='open'){
  registry82.origin116.state=el('filter82').value;
  return adminOpen82(id)
 }
 if(op==='back116'){
  const from=registry82.origin116;
  return adminPanel82(from.tab,from.search,from.state)
 }""")
 return s
SCHOOL=r'''
import secrets as seal118
session118=seal118.token_bytes(32)
def stamp118(lesson):
    return hashlib.sha256(json.dumps(list(lesson[2:]),ensure_ascii=True).encode()).hexdigest()
def ticket118(i,k,lesson):
    return hmac.new(session118,(str(i)+'/'+k+'/'+stamp118(lesson)).encode(),hashlib.sha256).hexdigest()
def history118():
    refs={}
    def collect(i,lessons):
        for j,l in enumerate(lessons):refs.setdefault((str(i),str(j)),set()).add(stamp118(l))
    for i,(_,ls) in courses24.items():collect(i,ls)
    with closing(db48()) as d:
        if d.execute("select 1 from sqlite_master where name='office49'").fetchone():
            for (body,) in d.execute("select body from office49 where app='universidade'"):
                a=json.loads(body)
                if 'number' in a and 'lessons' in a:collect(a['number'],a['lessons'])
    return refs
def current118(i,d,ls,history):
    stamps=d.get('question118',{})
    current={str(j):stamp118(l) for j,l in enumerate(ls)}
    valid={k for k,h in current.items() if (stamps[k]==h if k in stamps else history.get((str(i),k))=={h})}
    recheck=(set(d.get('passed',{}))|set(d.get('attempt',{})))-valid
    return dict(d,recheck118=recheck,**{name:{k:v for k,v in d.get(name,{}).items() if k in valid} for name in ('passed','attempt')})
'''
def school(s):
    def study(x):
        x=once(x,'    courses24=',"""    library=teach49()
    history=history118()
    rows={key:(v,t,current118(key,b,library[key][1],history)) for key,(v,t,b) in rows.items() if key in library}
    if i in library:d=current118(i,d,library[i][1],history)
    courses24=""")
        x=once(x,' in teach49().items()', ' in library.items()')
        return once(x,"    s+=post('quiz','Conferir resposta',hidden+", """    if k in d.get('recheck118',()):s+='<p role=status>Esta questão mudou. Responda novamente para atualizar seu progresso.</p>'
    proof=f'<input type=hidden name=version118 value="{ticket118(i,k,library[i][1][int(k)])}">'
    s+=post('quiz','Conferir resposta',hidden+proof+""")
    def answer(x):
        return once(x,"            good=b['answer']", """            check24(hmac.compare_digest(ticket118(i,k,lessons[j]).encode(),str(b.get('version118','')).encode()),'A pergunta ou a sessão mudou. Atualize a aula.')
            code=stamp118(lessons[j])
            stamps=d.setdefault('question118',{})
            if not (stamps[k]==code if k in stamps else history118().get((str(i),k))=={code}):
                for fld in ('passed','attempt'):d.setdefault(fld,{}).pop(k,None)
            stamps[k]=code
            good=b['answer']""")
    return change(change(s,'study24',study),'change24',answer)
def sites(s):
    s=once(s,'<button id=html>Baixar HTML</button>','')
    s=once(s,'Aprove uma versão e baixe o HTML.','Aprove a versão para a equipe continuar a implantação. O código é proprietário da Imagine.')
    return s
def tick(s):
    return change(s,'tick74',lambda x:once(x,"if access78(k,'social',stamp75('social78',k),d):continue","""if access78(k,'social',stamp75('social78',k),d):
                    z.update(status='Pausado',approved=0,error='Reagende após regularizar a conta.')
                    changed.append(z['id'])
                    continue"""))
def graph(s,app,relay):
    s=once(s,"    if message[0]=='social74':","    if message[0]=='renew118':return exchange118(*message[1:])\n    if message[0]=='social74':")
    s=once(s,"    if message==['profile56']:","    if message==['version118'] and not PROD56:return {'dev':118}\n    if message==['profile56']:")
    return once(s,'def answer531(message):','APP118='+repr(app)+'\n'+relay+'\ndef answer531(message):')
def meta(s):
    def grant(x):
        return once(x,'    limit=min(7*86400,',"""    if cfg.get('system118'):
        business118(cfg,1)
        ttl=int(value.get('expires_in') or 60*86400)
        need53(300<ttl<=60*86400)
        return dict(raw=raw,until=now48()+ttl,rev=cfg['rev'],system118=True)
    limit=min(7*86400,""")
    def audit(x):
        x=once(x,"o.get('type')=='USER'","o.get('type')==('SYSTEM_USER' if auth.get('system118') else 'USER')")
        x=once(x,"    limit=min([auth['until']]", """    if auth.get('system118'):
        business118(cfg,1)
        need53(auth['rev']==cfg['rev'] and now48()+300<exp[0]<=now48()+60*86400+120 and min(exp)>=0,'Confira a validade empresarial.')
        scope118=sorted(scopes)
        need53(auth.get('allowed118',scope118)==scope118,'As permissões mudaram. Revise a conexão.')
        auth['allowed118']=scope118
    limit=min([auth['until']]""")
        return x.replace('Use uma configuração da Meta com token de usuário do app Imagine Marketing.','Confira se o tipo de acesso da Meta corresponde à opção escolhida.')
    for n in ('53','74'):
        s=change(change(s,'grant'+n,grant),'audit'+n,audit)
    def perf(x):
        x=once(x,'            nonce=token()',"""            system118=b.get('mode118')=='business'
            nonce=token()""")
        x=once(x,'M53_WAIT[digest(nonce)]=dict(key=key,','M53_WAIT[digest(nonce)]=dict(system118=system118,key=key,')
        x=once(x,"config_id=cfg['config']","config_id=business118(cfg,1) if system118 else cfg['config']")
        x=once(x,"if op=='metaCallback53':code=b['code53']","if op=='metaCallback53':code=b['code53'];cfg=dict(cfg,system118=old.get('system118',False))")
        return x
    s=change(s,'request53op',perf)
    s=change(s,'finish53',lambda x:once(x,'            link=protect53(i,',"""            if auth.get('system118'):same118(db,i,res)
            link=protect53(i,"""))
    def social(x):
        x=once(x,"    if op=='begin':\n        if w['meta']:", """    if op=='begin':
        enterprise=b.get('mode118')=='business'
        if enterprise:must74(not a['admin'] and b.get('consent118') is True,'Confirme a autorização.')
        if w['meta'] and not enterprise:""")
        x=once(x,"        state=token()","        state=('biz118-' if enterprise else '')+token()")
        x=once(x,"config_id=LOGIN74","config_id=business118(cfg,2) if enterprise else LOGIN74")
        x=once(x,"        auth=grant74(cfg,","        cfg=dict(cfg,system118=b['state'].startswith('biz118-'))\n        auth=grant74(cfg,")
        x=once(x,"        if w['meta']:\n            primary=", """        if auth.get('system118'):
            must74(not a['admin'] and cfg74()['rev']==cfg['rev'],'Confira o acesso.')
            social118(d,w,k,cfg,auth,pages)
            return {}
        if w['meta']:
            must74(not w['meta'].get('system118'),'Use a conexão empresarial.')
            primary=""")
        return x
    s=change(s,'meta74',social)
    return change(s,'loop74',lambda x:once(x,'try:tick74()','try:tick74();schedule118()'))
def source118(s,ids,rotation,surfaces,helpers):
    check(len(set(ids))==len(ids)==3 and all(re.fullmatch('[1-9][0-9]{3,24}',i) for i in ids),'perfil')
    for step in (commerce,school,sites,tick,meta,direct118):
        print('preparando',step.__name__,flush=True)
        s=step(s)
    anchor='    ADMIN79=ajustar111(ADMIN79)'
    hook='\nif ENV56=="dev" and not PROD56:\n'+indent('PROFILE118='+repr(tuple(ids))+'\n'+helpers+'\n'+SCHOOL+'\n'+rotation+'\n'+surfaces+'\nui118()\npanels118()\n','    ')
    return once(s,anchor,anchor+hook)
def direct118(s):
    def fix(x):
        x=once(x,"        must74(plan in PLANS74", """        offers=catalog80()['social']['choices']
        must74(b.get('price118')==118 and plan in offers,'Atualize a página e confira a mensalidade e a implantação.',409)
        must74(plan in offers""")
        x=once(x,"        w.update(plan=plan,enabled=True,since='',end='')","""        w.update(plan=plan,enabled=True,since='',end='',price118=offers[plan][1])
        w['items'].append(dict(item74('Social · Implantação única',79000,'social'),setup118=True))""")
        x=x.replace("PLANS74[plan][0]","w['price118']").replace("version='R74 Dev',price=w['price118']","version='R118 Dev',setup118=79000,price=w['price118']")
        x=once(x,"PLANS74[w['plan']][0]","socialPrice118(w)")
        x=once(x,"        total=sum(i['amount'] for i in picks)","""        if any(i['source']=='social' for i in picks):
            must74(all(i['id'] in ids for i in w['items'] if i['source']=='social' and i['state']=='open'),'Selecione a implantação e a mensalidade do Social juntas.',409)
        total=sum(i['amount'] for i in picks)""")
        return once(x,"            if i['source']=='social':\n                base=", "            if i['source']=='social' and not i.get('setup118'):\n                base=")
    s=change(s,'finance74',fix)
    s=s.replace("amount=PLANS74[sw['plan']][0]","amount=socialPrice118(sw)")
    return s

def testDirect118(g):
    if not 'catalog80' in g:return
    g['billing74']=lambda *a:[]
    for plan,fee in [('Essencial',49900),('Profissional',99900),('Escala',149000)]:
        w=g['empty74']()
        change=lambda op,**b:g['finance74'](None,w,'test',b,op)
        try:change('contract',terms=True,plan=plan)
        except g['Err74']:pass
        else:raise AssertionError('aceite antigo')
        change('contract',terms=True,plan=plan,price118=118)
        assert [z['amount'] for z in w['items']]==[79000,fee]
        both=[x['id'] for x in w['items']]
        try:change('pay',ids=both[1:],total=fee,confirm=True)
        except g['Err74']:pass
        else:raise AssertionError('implantacao pendente')
        change('pay',ids=both,total=fee+79000,confirm=True)
        assert w['end']==g['due36'](g['day74'](),1)
        change('renew')
        assert [z['amount'] for z in w['items']]==[79000,fee,fee]
    w=g['empty74']()
    w.update(plan='Essencial',enabled=True,end=g['day74']())
    change('renew')
    assert w['items'][-1]['amount']==49000
    print('CHECK social 3 planos, pagamento inicial e renovacao anterior OK')
    x=g['PAGE74']
    print('CHECK tela plano',x.count('price118:118'),x.count('plans=@@PLANS@@'),x.count('legacy118'),x.count('Implantação única de R$ 790'),x.count('contract'))

def rehearsal118(g,r):
    import json,sqlite3,time,tempfile,os
    from pathlib import Path
    from contextlib import closing
    from urllib.parse import urlparse,parse_qs
    from types import SimpleNamespace
    def reject(f,*args):
        try:f(*args)
        except Exception:return
        raise AssertionError('recusa esperada')
    assert not g['PROD56'] and g['ENV56']=='dev' and not r['PROD56'] and r['ID56']==g['ID56']
    assert r['answer531'](['version118'])=={'dev':118} and r['answer531'](['profile56'])['profile']==g['ID56']
    reject(r['answer531'],['renew118'])
    reject(r['answer531'],['renew118',{},'',False,'wrong'])
    if 'cart80' in g:
        for n,fee in [(70000,19000),(95000,19000),(95003,19001),(300000,60000)]:
            q=g['cart80']({'performance':{'meta_ads':n}},10,'2026-12-27')
            assert q['fee']==fee
        for x,price,quota in [('Essencial',49900,8),('Profissional',99900,12),('Escala',149000,20)]:
            q=g['cart80']({'social':x},10,'2026-12-27')
            assert q['fixed']==79000 and q['monthly']==price and len(q['items'])==2
            assert g['catalog80']()['social']['choices'][x][2]==quota
            assert 'Mídia prevista' not in g['textItems82'](q['items'])
        assert '190,00 por canal' in g['BASE82']['performance']
        assert '19000' in g['JS81'] and 'fmt(79000)' in g['JS81']
        assert '790' in g['extras81']('social',g['catalog80']())
        if 'SOCIAL838' in g:
            assert [z['fee'] for z in g['SOCIAL838']['plans']]==[49900,99900,149000] and g['SOCIAL838']['setup']==79000
            assert g['PERF839']['plans'][0]['floor']==19000
            print('CHECK vitrine 499 999 1490 790 190 OK')
        print('CHECK precos e implantacao OK')
    assert 'data-dev-patch="118"' in g['ADMIN79'] and 'back116' in g['ADMIN79']
    assert 'pagina.html' not in g['ui24'] and 'resultados.csv' in g['ui24']
    assert all('Baixar HTML' not in str(t) for t in g['preview24'].__code__.co_consts)
    assert g['ticket118']('1','0',['','','X','Y','Z','1'])!=g['ticket118']('1','0',['','','X','Y','Z','0'])
    assert 'mode118:b.mode118' in g['HTML48']+g['ADMIN79'] and 'enterprise118' in g['PAGE74']
    print('CHECK portal sites universidade telas OK')
    with tempfile.TemporaryDirectory() as t:
        g['DB']=Path(t)/'tmp'
        g['DB74']=Path(t)/'social'
        g['db48']=lambda:sqlite3.connect(g['DB'])
        with closing(g['con74']()) as only,only:
            assert Path(only.execute('pragma database_list').fetchone()[2]).resolve()==g['DB74'].resolve()
            only.executescript('''
                create table spaces(k text primary key,v integer,doc text);
                create table journal(k text,t integer,actor text,op text,ref text,v integer);
                create table flows74(state text primary key,k text,proof text,exp integer);
                create table links74(k text primary key,exp integer,data blob);
            ''')
        cfg=dict(app=g['PROFILE118'][0],secret='x'*32,rev='a')
        g['cfg53']=lambda db:dict(cfg)
        g['cfg74']=lambda:dict(cfg)
        now=int(time.time())
        g['now48']=lambda:now
        day=86400
        uid='7777777'
        auth=dict(uid=uid,system118=True,rev='a',raw='a'*60,until=now+10*day)
        pages=[dict(id='12345',ig='67676',name='A'),dict(id='54321',ig='',name='B')]
        selected={k:dict(id=str(i+10000),name=k) for i,k in enumerate(('business','account','page'))}
        def info(raw,product):
            scopes=g['SCOPES74'] if product=='social' else g['M53_PERMS']
            return dict(is_valid=True,type='SYSTEM_USER',user_id=uid,app_id=cfg['app'],expires_at=now+(10 if raw[0]=='a' else 59)*day,scopes=list(scopes))
        product='social'
        g['request53']=lambda path,p,*a,**kw:dict(data=info(p['input_token'],product)) if path=='debug_token' else dict(access_token='b'*60,expires_in=60*day)
        g['rows53']=lambda *a:[dict(p,instagram_business_account=dict(id=p['ig'])) for p in pages]
        g['choices53']=lambda cfg,auth,*a:[selected[('business','account','page')[len(a)]]]
        assert g['grant53'](cfg,'dummycode')['until']==now+7*day
        assert g['grant74'](dict(cfg,system118=True),'dummycode')['until']==now+60*day
        reject(g['audit74'],cfg,dict(auth,uid='99999'))
        reject(g['audit74'],cfg,dict(auth,system118=False))
        reject(g['audit74'],cfg,dict(auth,allowed118=['invalid']))
        reject(g['audit74'],dict(cfg,app='0'),dict(auth))
        response=dict(access_token='b'*60,expires_in=60*day,token_type='bearer')
        calls=[]
        def fake(q):
            calls.append(1)
            return dict(response)
        g['relay531']=fake
        reject(g['renewed118'],cfg,product,dict(auth),pages[:1])
        reject(g['renewed118'],cfg,product,dict(auth,system118=False),pages)
        assert not calls
        response['access_token']='a'*60
        reject(g['renewed118'],cfg,product,dict(auth),pages)
        response['access_token']='b'*60
        r['request53']=lambda path,p,*a,**kw:dict(data=info(p['input_token'],product))
        class Fake:
            def request(self,method,path,**kw):
                assert method=='GET' and path.startswith(r['M53_VERSION']+'oauth/access_token?')
                params=parse_qs(urlparse(path).query)
                assert params['grant_type']==['fb_exchange_token'] and params['set_token_expires_in_60_days']==['true'] and params['fb_exchange_token']==['a'*60]
            def getresponse(self):return SimpleNamespace(status=200,read=lambda n:json.dumps(response).encode())
            def close(self):pass
        r['http']=SimpleNamespace(HTTPSConnection=lambda host,timeout:Fake() if host=='graph.facebook.com' else None)
        args=dict(app=cfg['app'],secret=cfg['secret'],uid=uid,product=product)
        reject(r['exchange118'],dict(args,host='example.invalid'),auth['raw'],False)
        reject(r['exchange118'],dict(args,uid='12345'),auth['raw'],False)
        assert r['answer531'](['renew118',args,auth['raw'],False,r['ID56']])==response
        with closing(g['con74']()) as d,d:
            a=dict(admin=False,csrf='test')
            w=g['empty74']()
            w.update(meta=dict(pages=pages,exp=auth['until'],extraExp=auth['until']),target='12345')
            w['posts']=[dict(id='test',status='Agendado')]
            g['save74'](d,'x',0,w,'test','test')
            reject(g['meta74'],d,w,'x',a,dict(mode118='business'),'begin')
            b=dict(mode118='business',consent118=True)
            link=g['meta74'](d,w,'x',a,b,'begin')['go']
            params=parse_qs(urlparse(link).query)
            assert params['config_id']==[g['PROFILE118'][2]]
            state=params['state'][0]
            assert state.startswith('biz118-')
            reject(g['meta74'],d,w,'x',a,dict(state=state[7:],code='fakecode',v=1),'callback')
            reject(g['social118'],d,w,'x',cfg,auth,pages[:1])
            g['meta74'](d,w,'x',a,dict(state=state,code='fakecode',v=1),'callback')
            reject(g['meta74'],d,w,'x',a,dict(state=state,code='fakecode',v=1),'callback')
            assert w['target']=='12345' and w['posts'][0]['status']=='Agendado' and w['meta']['system118']
            g['social118'](d,w,'x',cfg,auth,pages)
            g['save74'](d,'x',1,w,'test','test')
        g['cycle118']('social','x')
        with closing(g['con74']()) as d:
            v,w=g['read74'](d,'x')
            assert v==3 and w['meta']['exp']==now+59*day and w['posts'][0]['status']=='Agendado'
        product='ads'
        with closing(g['db48']()) as d,d:
            g['schema53'](d)
            for i in ('ok','timeout','legacy','race'):
                data=g['protect53'](i,dict(auth=dict(auth,raw=('a'+i).ljust(50,'a'),system118=i!='legacy'),selected=selected))
                d.execute('insert into meta53 values(?,?,?,?)',(i,'1',auth['until'],data))
            reject(g['same118'],d,'ok',dict(selected,page=dict(id='99999')))
        g['cycle118']('ads','ok')
        n=len(calls)
        g['cycle118']('ads','ok')
        g['cycle118']('ads','legacy')
        assert n==len(calls)
        def ambiguous(q):
            calls.append(1)
            raise TimeoutError()
        g['relay531']=ambiguous
        reject(g['cycle118'],'ads','timeout')
        g['cycle118']('ads','timeout')
        assert len(calls)==n+1
        def race(q):
            with closing(g['db48']()) as c,c:c.execute("update meta53 set rev='2' where oid='race'")
            return dict(response)
        g['relay531']=race
        reject(g['cycle118'],'ads','race')
        with closing(g['db48']()) as d:
            assert d.execute("select until from meta53 where oid='ok'").fetchone()[0]==now+59*day
            assert d.execute("select count(*) from meta53 where until=?",(auth['until'],)).fetchone()[0]==3
        print('CHECK empresarial consentimento ativos renovacao concorrencia e timeout OK')

ROTATION=r'''
# Uma tentativa por credencial. Em caso de resposta ambígua, a entrada continua bloqueada.
# Nenhum dado da autorização sai no log. Os dados só trafegam no conector privado.
D118=86400
def business118(cfg,idx):
    need53(ENV56=='dev' and not PROD56 and cfg['app']==PROFILE118[0])
    return PROFILE118[idx]
def assets118(pages):
    pairs={(p['id'],p.get('ig','')) for p in pages}
    need53(pairs and len(pairs)==len(pages)==len({p[0] for p in pairs}))
    return pairs
def same118(db,i,res):
    old=db.execute('select link from meta53 where oid=? and link is not null and until>?',(i,now48())).fetchone()
    if old:
        sel=reveal53(i,old[0])['selected']
        must48(all(sel[k]['id']==res[k]['id'] for k in ('account','business','page')),'Mantenha os três ativos do pedido atual.')
def social118(d,w,k,cfg,auth,pages):
    business118(cfg,2)
    must74(auth.get('system118') and auth.get('rev')==cfg['rev'] and auth['until']>now48()+300,'Confira a autorização empresarial.')
    fresh=assets118(pages)
    if w['meta']:
        must74(assets118(w['meta']['pages'])==fresh,'Autorize exatamente as Páginas e os perfis atuais. O acesso anterior foi preservado.')
    must74(not w['target'] or w['target'] in {i for i,_ in fresh},'Confira o destino.')
    blob=protect53('social:'+k,auth)
    must74(reveal53('social:'+k,blob)==auth,'Confira a proteção local.')
    d.execute('insert or replace into links74 values(?,?,?)',(k,auth['until'],blob))
    d.execute('delete from links74 where k=?',(k+':aux',))
    w['meta']=dict(pages=pages,exp=auth['until'],system118=True)
def valid118(cfg,kind,auth,sel):
    business118(cfg,1 if kind=='ads' else 2)
    need53(auth.get('system118') is True and auth.get('rev')==cfg['rev'] and auth.get('uid'))
    if kind=='ads':
        need53(validate53(cfg,auth,sel)==sel)
    else:
        need53(kind=='social' and assets118(list74(cfg,auth))==assets118(sel))
    need53(auth['until']>now48()+300)
def renewed118(cfg,kind,auth,sel):
    old=dict(auth)
    valid118(cfg,kind,old,sel)
    need53(old['until']==auth['until'] and old['until']<=now48()+15*D118)
    start=now48()
    raw=relay531(['renew118',dict(app=cfg['app'],secret=cfg['secret'],uid=old['uid'],product=kind),old['raw'],False,ID56])
    ttl=raw['expires_in'];v=raw['access_token']
    need53(type(ttl)==int and 15*D118<ttl<=60*D118 and raw['token_type'].lower()=='bearer')
    need53(type(v)==str and re.fullmatch('[A-Za-z0-9_.~+/=-]{30,3800}',v) and v!=old['raw'])
    candidate=dict(old,raw=v,until=start+ttl)
    valid118(cfg,kind,candidate,sel)
    need53(old['until']>now48()+300 and candidate['until']>max(old['until'],now48()+15*D118))
    return candidate
def reserve118(db,identity,expiry):
    with db:
        db.execute('create table if not exists rotation118(ref text primary key,exp integer,status text)')
        db.execute('delete from rotation118 where exp<?',(now48()-D118,))
        return db.execute("insert or ignore into rotation118 values(?,?,'verificar')",(identity,expiry)).rowcount==1
def cycle118(kind,key):
    ads=kind=='ads'
    with closing(db48()) as db:
        cfg=cfg53(db)
        if not cfg:return
    with closing(db48() if ads else con74()) as db:
        if ads:
            row=db.execute('select rev,until,link from meta53 where oid=?',(key,)).fetchone()
            if not row or not row[2]:return
            rev,exp,blob=row
            info=reveal53(key,blob);auth=info['auth'];sel=info['selected']
        else:
            row=db.execute('select exp,data from links74 where k=?',(key,)).fetchone()
            if not row:return
            exp,blob=row
            auth=reveal53('social:'+key,blob)
            if not auth.get('system118'):return
            rev,w=read74(db,key)
            if not w['meta'].get('system118') or w['meta'].get('extraExp') or w['meta']['exp']!=exp:return
            sel=w['meta']['pages']
        if not auth.get('system118') or auth['until']!=exp or not now48()+300<exp<=now48()+15*D118:return
        ref=hashlib.sha256((cfg['app']+'|'+auth['raw']).encode()).hexdigest()
        if not reserve118(db,ref,exp):return
        newer=renewed118(cfg,kind,auth,sel)
        with closing(db48()) as control:
            need53(cfg53(control).get('rev')==cfg['rev'])
        with db:
            db.execute('begin immediate')
            need53(exp>now48()+300)
            if ads:
                need53(cfg53(db).get('rev')==cfg['rev'])
                fresh=protect53(key,dict(info,auth=newer,checked=now48()))
                need53(reveal53(key,fresh)['auth']==newer)
                changed=db.execute('update meta53 set rev=?,until=?,link=? where oid=? and rev=? and link=?',(token(),newer['until'],fresh,key,rev,blob))
            else:
                v,current=read74(db,key)
                need53(v==rev and current==w)
                data=protect53('social:'+key,newer)
                need53(reveal53('social:'+key,data)==newer)
                changed=db.execute('update links74 set exp=?,data=? where k=? and data=?',(newer['until'],data,key,blob))
                w['meta']['exp']=newer['until']
                save74(db,key,rev,w,'Meta','renovação empresarial')
            need53(changed.rowcount==1)
            db.execute("update rotation118 set status='validado' where ref=?",(ref,))
        print('Meta Dev · renovação validada',kind,flush=True)
def run118():
    if PROD56 or ENV56!='dev':return
    end=now48()+15*D118
    for kind,conn,sql in [('ads',db48,'select oid from meta53 where link is not null and until between ? and ?'),('social',con74,'select k from links74 where exp between ? and ?')]:
        try:
            with closing(conn()) as d:keys=[r[0] for r in d.execute(sql,(now48()+301,end))]
            for k in keys:
                if k.endswith(':aux'):continue
                try:cycle118(kind,k)
                except Exception:print('Meta Dev · revisar acesso empresarial',kind,flush=True)
        except Exception:print('Meta Dev · conferir agenda',kind,flush=True)
def schedule118():
    global NEXT118
    if time.monotonic()>=NEXT118:
        NEXT118=time.monotonic()+3600
        M53_POOL.submit(run118)
NEXT118=time.monotonic()+180
'''
RELAY=r'''
def exchange118(p,bearer,post):
    need53(not PROD56 and ENV56=='dev' and post is False and type(p)==dict and set(p)=={'app','secret','uid','product'})
    need53(p['app']==APP118 and p['product'] in ('ads','social') and re.fullmatch('[1-9][0-9]{3,24}',p['uid']))
    auth=p['app']+'|'+p['secret']
    req=('debug_token',dict(input_token=bearer),auth,False)
    filter531(*req)
    known=request53(*req)['data']
    need53(known.get('is_valid') is True and known.get('type')=='SYSTEM_USER' and str(known['app_id'])==APP118 and str(known['user_id'])==p['uid'])
    scopes='ads_management ads_read business_management pages_show_list pages_read_engagement' if p['product']=='ads' else 'instagram_basic instagram_manage_comments instagram_manage_insights pages_read_engagement pages_read_user_content pages_show_list read_insights'
    need53(set(scopes.split())<=set(known['scopes']))
    import time
    now=int(time.time())
    need53(now+300<int(known['expires_at'])<=now+15*86400+120 and (not known.get('data_access_expires_at') or int(known['data_access_expires_at'])>now+15*86400))
    c=http.HTTPSConnection('graph.facebook.com',timeout=8)
    try:
        q=encode53(dict(grant_type='fb_exchange_token',client_id=APP118,client_secret=p['secret'],fb_exchange_token=bearer,set_token_expires_in_60_days='true'))
        c.request('GET',M53_VERSION+'oauth/access_token?'+q,headers={'Accept':'application/json'})
        r=c.getresponse()
        need53(r.status==200)
        value=json.loads(r.read(20000))
        need53('error' not in value)
        return {k:value[k] for k in ('access_token','expires_in','token_type')}
    finally:c.close()
'''
SURFACES=r'''
def ui118():
    global ADMIN79,ui24
    ADMIN79=idea(ADMIN79).replace('data-forms="111"','data-forms="111" data-dev-patch="118"',1)
    if 'data-dev-patch="118"' not in ADMIN79:raise ValueError('admin')
    start=ui24.index("one('#html')")
    end=ui24.index('\n});',start)+4
    ui24=ui24[:start]+ui24[end:]
    if 'pagina.html' in ui24 or 'Baixar HTML' in ui24:raise ValueError('export')
def panels118():
    global HTML48,ADMIN79,PAGE74
    def perf(h):
        if "metaCall53('metaStart53'" not in h:return h
        h=once(h,"form('beginMeta49',check49('consent',","""form('beginMeta49','<label>Tipo de acesso<select name="mode118"><option value="personal">Pessoal · até 7 dias</option><option value="business">Empresarial · até 60 dias, com renovação automática</option></select></label><p>A opção empresarial renova o acesso antes de vencer, enquanto os ativos e as permissões continuarem válidos. A troca exige seu consentimento na Meta e a confirmação dos mesmos ativos neste pedido.</p>'+check49('consent',""")
        h=h.replace('O token ficará criptografado por até sete dias ou até vencer.','A credencial ficará protegida enquanto o acesso estiver válido.')
        return once(h,"metaCall53('metaStart53',{consent:b.consent})","metaCall53('metaStart53',{consent:b.consent,mode118:b.mode118})")
    HTML48,ADMIN79=map(perf,(HTML48,ADMIN79))
    if 'mode118:b.mode118' not in HTML48+ADMIN79:raise ValueError('performance')
    x=PAGE74
    x=once(x,"${next}${btn('help24'", """${next}${admin?'':btn('enterprise118','Conexão empresarial da Meta','','main')}${btn('help24'""")
    x=once(x,"case 'begin':","""case 'enterprise118':{
  if(admin||!window.confirm('Autoriza a conexão empresarial do Social e a renovação automática a cada ciclo de até 60 dias? Confirme na Meta as mesmas Páginas e contas do Instagram. Os acessos atuais só serão substituídos após a validação. Nenhuma publicação será enviada.'))return;
  const d=await api('begin',{mode118:'business',consent118:true});
  if(new URL(d.go).origin!=='https://www.facebook.com')throw Error('Confira o destino.');
  location.assign(d.go);return}
 case 'begin':""")
    x=x.replace('O acesso fica protegido por até sete dias.','O acesso pessoal vale até sete dias. O empresarial permite renovação automática, sujeita à validação pela Meta.')
    x=x.replace('O token fica protegido por até sete dias','O acesso pessoal vale até sete dias')
    PAGE74=x

if 'SOCIAL838' in globals() and ENV56=='dev' and not PROD56:
    SOCIAL838.update(setup=79000,version='social-dev-118')
    assert len(SOCIAL838['plans'])==3
    for option118,entry118 in zip(SOCIAL838['plans'],catalog80()['social']['choices'].values()):
        title118,fee118,posts118,stories118,reels118=entry118
        option118.update(name=title118,fee=fee118,original=posts118,stories=stories118,reels=reels118,static_posts=posts118-option118['carousels']-reels118)

def socialPrice118(w):
    return w.get('price118') or PLANS74[w['plan']][0]
def directUI118():
    global PAGE74
    choices=catalog80()['social']['choices']
    PLANS74['Escala']=choices['Escala'][1:]
    # Mantém a tabela anterior na área de acompanhamento. Só os novos pedidos usam a oferta atual.
    x=PAGE74
    if 'plans=@@PLANS@@' in x:
        encoded=json.dumps({k:v[1:] for k,v in choices.items()},ensure_ascii=True)
        x=x.replace('plans=@@PLANS@@','legacy118=@@PLANS@@,plans='+encoded)
        x=x.replace('plans[w.plan]',"(w.price118?plans:legacy118)[w.plan]")
        x=x.replace("api(op,{plan:id,terms:true})","api(op,{plan:id,terms:true,price118:118})")
        x=x.replace('Plano mensal de teste por','Implantação única de R$ 790. Plano mensal de teste por')
        x=x.replace('por mês</small></div><p>\x24{f} posts','por mês</small></div><p>Implantação única de R$ 790</p><p>\x24{f} posts')
    PAGE74=x
if 'catalog80' in globals():directUI118()
'''
def digest118(b):return hashlib.sha256(b).hexdigest()
def trusted118(p):
    st=p.stat()
    check(p.resolve()==p and st.st_uid==0 and not st.st_mode&0o022 and (p.is_dir() or (p.is_file() and st.st_nlink==1)),'origem')
    return p
def call118(*cmd,**kw):
    return subprocess.run(cmd,timeout=95,capture_output=True,check=True,**kw).stdout
def run118local(code,isolated=True):
    args=['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21','--','python3','-IBu','-']
    if isolated:args=['unshare','-n','--']+args
    p=subprocess.run(args,input=code.encode(),capture_output=True,timeout=100)
    for line in p.stdout.decode(errors='replace').splitlines():
        if line.startswith('CHECK '):print(line[:135],flush=True)
    if p.returncode:
        print('linhas',re.findall(rb'File "(?:<stdin>|conta|graph)", line ([0-9]+)',p.stderr)[-7:],re.findall(rb'^([A-Za-z]+Error)',p.stderr,re.M)[-1:])
        for msg in ('admin','export','performance','ponto','revisao'):
            if msg.encode() in p.stderr[-160:]:print('ver',msg)
        print('refs',re.findall(rb'ponto [0-9a-f]{10} n=[0-9]+',p.stderr))
        raise RuntimeError('teste isolado')
def test118(current,new):
    import inspect
    code="g={'__name__':'qa'};r={'__name__':'qa'}\n"
    code+="exec(compile("+repr(new[0])+",'conta','exec'),g)\nexec(compile("+repr(new[1])+",'graph','exec'),r)\n"
    code+="""
import sqlite3
from pathlib import Path
assert not g['PROD56'] and g['ENV56']=='dev' and g['PROFILE118'][0]==r['APP118']
if g.get('DB74') and Path(g['DB74']).is_file():
    conn=sqlite3.connect(Path(g['DB74']).resolve().as_uri()+'?mode=ro',uri=True)
    if conn.execute("select 1 from sqlite_master where name='models82'").fetchone():
        m=conn.execute("select text from models82 where offer='performance' order by v desc limit 1").fetchone()
        print('CHECK modelo persistido 170/190',bool(m and '170,00 por canal' in m[0]),bool(m and '190,00 por canal' in m[0]))
        assert not m or '190,00 por canal' in m[0] or 'mínimo de R$ 170,00 por canal.' in m[0]
    conn.close()
print('CHECK superficies',[(n,g.get(n,'').count('mode118'),g.get(n,'').count('enterprise118')) for n in ['ADMIN79','HTML48','PAGE74']])
"""
    code+=inspect.getsource(testDirect118)+inspect.getsource(rehearsal118)+"\nrehearsal118(g,r)\ntestDirect118(g)\n"
    run118local(code)
def atomic118(path,source,dest):
    check(path.read_bytes()==source,'troca concorrente')
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.dev118-')
    try:
        os.close(fd)
        call118('cp','--preserve=all',str(path),tmp)
        with open(tmp,'wb') as handle:
            handle.write(dest);handle.flush();os.fsync(handle.fileno())
        check(Path(tmp).read_bytes()==dest and path.read_bytes()==source,'integridade')
        check(os.stat(tmp).st_mode==path.stat().st_mode and os.stat(tmp).st_uid==path.stat().st_uid and os.stat(tmp).st_gid==path.stat().st_gid,'metadados')
        os.replace(tmp,path)
        fd=os.open(path.parent,os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:Path(tmp).unlink(missing_ok=True)
def main118(mode):
    import inspect
    check(sys.flags.isolated and __debug__ and os.geteuid()==0 and mode in ('plan','apply','verify','back'),'modo')
    os.umask(0o077)
    root=trusted118(Path.cwd())
    check(root==Path('/root/imagine-meta-dev-117'),'pasta')
    files=[trusted118(Path(p)) for p in ('/opt/imagine-conta21/api.py','/usr/local/lib/imagine-graph531.py')]
    locks=[]
    for p in (root/'lock118',Path('/var/lib/imagine-ops/conta107/lock'),Path('/var/lib/imagine-ops/cliente52/qa/lock')):
        trusted118(p.parent)
        fd=os.open(p,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(fd)
    profile=trusted118(root/'perfil.txt').read_text().split()
    domains=trusted118(root/'origens.txt').read_text().split()
    check(len(domains)==2 and all(re.fullmatch('[a-z0-9]+-dev[.][a-z0-9.]+',z) for z in domains),'origens')
    host='admin-dev.'+domains[0].split('.',1)[1]
    prior=[trusted118(root/name).read_bytes() for name in ('conta.py','graph.py')]
    hashes=trusted118(root/'originais.sha').read_text()
    check(all(digest118(b) in hashes for b in prior),'resumos')
    read=lambda:[f.read_bytes() for f in files]
    cur=read()
    if mode=='plan':check(cur==prior,'divergencia')
    base=prior[0].decode()
    print('base',list(map(len,prior)),'PLANS74',base.count('PLANS74'),'catalogo',base.count('def catalog80('),'tick',base.count("stamp75('social78',k),d):continue"))
    for name in ('finance74','api74','create74','tick74','socialEndpoint74','meta74','loop74','request53op'):
        hits=re.findall('(?m)^ *def '+name+r'\(',base)
        print(name,len(hits),end=' ')
    print()
    print('usos planos',[(j,len(l),re.findall(r'\b[A-Za-z_]+[0-9]+\b',l)[:3]) for j,l in enumerate(base.splitlines()) if 'PLANS74' in l and len(l)<1500][:15])
    backup=[root/'conta118.before',root/'graph118.before']
    helpers='\n'.join(inspect.getsource(f) for f in (check,once,idea))
    new=[source118(base,profile,ROTATION,SURFACES,helpers).encode(),graph(prior[1].decode(),profile[0],RELAY).encode()]
    print('sha118',*[digest118(v)[:16] for v in new])
    for blob in new:compile(blob,'qa','exec')
    check(cur==prior or cur==new,'versao')
    svc='imagine-conta21.service'
    sock='imagine-graph531.socket'
    graphsvc='imagine-graph531.service'
    def health(want):
        check(read()==want,'versao em disco')
        for unit in (svc,sock):call118('systemctl','is-active','--quiet',unit)
        h=call118('curl','-qfsS','--noproxy','*','--resolve',host+':443:127.0.0.1','--max-time','12','https://'+host+'/imagine-admin/')
        check(b'data-forms="111"' in h and (b'data-dev-patch="118"' in h)==(want==new),'painel')
        cmd="g={'__name__':'qa'}\nexec(compile("+repr(want[0])+",'conta','exec'),g)\nassert not g['PROD56'] and g['ENV56']=='dev'\n"
        cmd+="assert g['relay531'](['profile56'])['profile']==g['ID56']\n"
        if want==new:cmd+="assert g['relay531'](['version118'])=={'dev':118}\n"
        run118local(cmd)
        print('CHECK disco servico painel conector OK',flush=True)
    def restart():
        call118('systemctl','try-restart',graphsvc)
        call118('systemctl','restart',svc)
        time.sleep(3)
    health(cur)
    if mode!='back':test118(prior,new)
    if mode=='verify':check(cur==new,'ausente')
    if cur==new or mode=='apply':
        for f,buf in zip(backup,prior):
            if not f.exists() and cur==prior:
                with f.open('xb') as t:
                    t.write(buf);t.flush();os.fsync(t.fileno())
            check(trusted118(f).read_bytes()==buf,'backup')
        print('CHECK backup OK')
    target=prior if mode=='back' else new
    if mode in ('apply','back') and target!=cur:
        check(read()==cur,'concorrencia')
        try:
            for i in (1,0):atomic118(files[i],cur[i],target[i])
            restart()
            health(target)
        except BaseException:
            for i,v in enumerate(read()):
                if v==target[i]:atomic118(files[i],target[i],cur[i])
            restart()
            health(cur)
            print('CHECK revertido')
            raise
    print('R118',mode,'OK')
if __name__=='__main__':
    try:main118(sys.argv[1])
    except BaseException as ex:
        print('ERRO',type(ex).__name__,str(ex)[:85] if isinstance(ex,RuntimeError) else '',[f.lineno for f in traceback.extract_tb(ex.__traceback__)][-7:])
        if isinstance(ex,SyntaxError):print('linha',ex.lineno)
        sys.exit(1)
