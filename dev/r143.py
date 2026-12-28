"""Dev | Coleta por contrato em D-15. Somente leitura. Conferência independente da emissão.
No leitor privado, canais sem seleção nativa requerem billing143=<vínculo opaco>
e since143=AAAA-MM-DD, validados na implantação do conector. Não são valores de mídia.
"""
from pathlib import Path
import hashlib,inspect,os,runpy,sys,textwrap,traceback,json,re,datetime

def peer143(sock,expected):
    import socket,struct,pwd
    pid,uid,gid=struct.unpack('3i',sock.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
    if pid<1 or uid<=0 or uid!=pwd.getpwnam(expected).pw_uid:raise PermissionError()

def account143(provider,account):
    import hashlib
    return hashlib.sha256(('account143:'+provider+':'+account).encode()).hexdigest()

def spend143(j,a,now,call):
    """One unsegmented total. Never infer zero from absent rows, rollups or budgets."""
    import datetime as dt, json, re
    from decimal import Decimal,ROUND_HALF_UP
    from zoneinfo import ZoneInfo
    from urllib.parse import urlencode
    import hmac,hashlib
    first,last=j['start'],j['cut']
    start,end=map(dt.date.fromisoformat,(first,last))
    require(str(start)==first and str(end)==last and 0<=(end-start).days<62,'periodo')
    provider=j['p'];aid=a['account']
    require(provider==a['provider'] and provider in ('google','meta') and a['access']=='read' and a['expires']>now,'permissao')
    require(a['campaigns']=='*','escopo')
    def check(tz,currency,customer):
        require(currency=='BRL','moeda')
        require(str(customer)==aid,'conta')
        require(dt.datetime.fromtimestamp(now,ZoneInfo(tz)).date()>end,'periodo')
    def one(resp,key):
        require('error' not in resp and not resp.get('nextPageToken') and not resp.get('paging',{}).get('next'),'incompleto')
        require(isinstance(resp.get(key),list) and len(resp[key])==1,'incompleto')
        return resp[key][0]
    if provider=='meta':
        auth=a['credential'];h={'Authorization':'Bearer '+auth['token']}
        def request(edge,**payload):
            if auth.get('app_secret'):
                payload['appsecret_proof']=hmac.new(auth['app_secret'].encode(),auth['token'].encode(),hashlib.sha256).hexdigest()
            return call(META,'/v27.0/act_'+aid+edge+'?'+urlencode(payload),h)
        meta=request('',fields='account_id,currency,timezone_name')
        tz=meta['timezone_name']
        check(tz,meta['currency'],meta['account_id'])
        row=one(request('/insights',level='account',fields='account_id,account_currency,date_start,date_stop,spend',
                        time_range=json.dumps(dict(since=first,until=last))),'data')
        check(tz,row['account_currency'],row['account_id'])
        require(row['date_start']==first and row['date_stop']==last,'periodo')
        raw=str(row['spend'])
        require(re.fullmatch('[0-9]{1,9}([.][0-9]{1,6})?',raw),'valor')
        micros=int(Decimal(raw)*1000000)
    else:
        headers={'Authorization':'Bearer '+oauth(a['credential'],call),'Content-Type':'application/json'}
        if a.get('manager'):headers['login-customer-id']=a['manager']
        def query(sql):
            return one(call(GOOGLE,'/v26/customers/'+aid+'/googleAds:search',headers,encode(dict(query=sql))),'results')
        c=query('SELECT customer.id, customer.currency_code, customer.time_zone, customer.manager, customer.test_account FROM customer LIMIT 1')['customer']
        tz=c['timeZone'];check(tz,c['currencyCode'],c['id'])
        require(not c.get('manager') and not c.get('testAccount'),'conta')
        row=query("SELECT customer.id, metrics.cost_micros FROM customer WHERE segments.date BETWEEN '"+first+"' AND '"+last+"'")
        require(str(row['customer']['id'])==aid and 'segments' not in row,'conta')
        raw=str(row['metrics']['costMicros'])
        require(re.fullmatch('[0-9]{1,16}',raw),'valor')
        micros=int(raw)
    require(micros<=10**12,'valor')
    value=int((Decimal(micros)/10000).quantize(1,rounding=ROUND_HALF_UP))
    return dict(**j,value=value,micros=micros,tz=tz,at=now,source=account143(provider,aid))

def select143(j,accounts,clock,call):
    p=j['p']
    if p not in ('google','meta'):return dict(**j,error='canal')
    def matches(a):
        if a['provider']!=p:return False
        ref=a.get('billing143')
        if j['native']:
            return bool(j['account'] and account143(p,a['account'])==j['account'] and (not ref or ref==j['link']))
        return (ref==j['link'] and re.fullmatch('[a-f0-9]{32}',j['link']) and
                str(dt.date.fromisoformat(a.get('since143','')))==a['since143']<=j['start'])
    try:
        selected=[a for a in accounts if matches(a)]
        if len(selected)!=1:return dict(**j,error='vinculo')
        a=selected[0]
        result=spend143(j,a,int(clock()),call)
        require(int(clock())<a['expires'],'permissao')
        return result
    except Stop as exc:
        reason=str(exc)
        if reason in ('permissao','moeda','periodo','conta','escopo','valor','incompleto','limite'):return dict(**j,error=reason)
    except Exception:pass
    return dict(**j,error='consulta')

def billing143(accounts):
    import socket
    try:
        validate(accounts)
        with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as sock:
            sock.settimeout(8)
            sock.connect('\0imagine.ads.dev.cuts143')
            peer143(sock,'imagine-conta21')
            jobs=json.loads(sock.recv(100000))
            require(type(jobs)==list and len(jobs)<=32)
            for group in jobs:
                require(1<=len(group)<=8)
                report=[select143(j,accounts,time.time,fetch) for j in group]
                sock.sendall(encode(report))
                require(sock.recv(20)==b'ok')
            print('CHECK leitor de cortes',len(jobs),'janelas',flush=True)
    except Exception:
        print('CHECK coleta de cortes pendente',flush=True)

def reader143(s):
    anchor="if __name__=='__main__':"
    point='        sys.exit(2 if run(options,dest) else 0)'
    assert s.count(anchor)==s.count(point)==1
    add='\n'.join(inspect.getsource(f) for f in [peer143,account143,spend143,select143,billing143])
    return s.replace(anchor,add+'\n'+anchor).replace(point,'        billing143(options)\n'+point)

def engine143(g):
    import datetime as dt, json, re, socket, threading, time
    from zoneinfo import ZoneInfo
    from contextlib import closing
    assert g['ENV56']=='dev' and not g['PROD56']
    stamp,need=g['stamp75'],g['insist75']
    def native(k,w):
        if k!=g['owner74']():return ''
        try:
            oid=g['ownerOrder75']()[0]
            if not oid or w['source142']['key']!=stamp('performance142',k,oid):return ''
            with closing(g['db48']()) as d:
                a=g['view53'](d,oid,True)
                if a['state']!='linked' or a['until']<=int(time.time()):return ''
                c=a['selected']['account']
                if c['currency']=='BRL' and re.fullmatch('[0-9]{4,24}',c['id']):return account143('meta',c['id'])
        except Exception:pass
        return ''
    def provider(c):
        if c['key'] in ('google_ads','meta_ads'):return c['key'][:-4]
        return {'Instagram e Facebook':'meta','Meta Ads':'meta','Google Ads':'google','Meta':'meta'}.get(c['name'].split(' · ')[0],'other')
    def job(w,k,z,day,ident):
        src=w.get('source142') or {}
        if (w.get('hold142') or not src or src.get('inactive') or g['blocked143'](w,z) or z['cut']>=day
          or z['state'] not in ('waiting','pending','disputed') or not 1<=len(z['channels'])<=8):return []
        if k!=g['owner74']() and src['key']!=stamp('performance142',k):return []
        if k==g['owner74']() and any(c['key'] not in ('meta_ads','google_ads') for c in z['channels']):return []
        if z['id']!=stamp('corte142',src['key'],z['begin'],z['cut']):return []
        if [dict(c,begin=max(z['begin'],c['start'])) for c in src['channels'] if c['start']<=z['cut']]!=z['channels']:return []
        if any(a['p']=='performance' and a.get('monthly') and a['state'] in ('active','requested') for a in w['contracts']):return []
        result=[]
        for c in z['channels']:
            p=provider(c);auto=k==g['owner74']() and p=='meta'
            result.append(dict(uid=z['id'],link=stamp('binding143',k,src['key'],c['key']),native=auto,
                         account=ident if auto else '',p=p,start=c['begin'],cut=z['cut']))
        return result
    def proof(z,v):
        rows=v['read143']
        if not rows or len(rows)!=len(z['channels']) or len({i['source'] for i in rows})!=len(rows):return False
        for c,x in zip(z['channels'],rows):
            if (x['p']!=provider(c) or x['p'] not in ('google','meta') or not re.fullmatch('[a-f0-9]{64}',x['source']) or
                x['start']!=c['begin'] or x['cut']!=z['cut'] or x['uid']!=z['id'] or
                (x['native'] and x['account']!=x['source']) or type(x['micros'])!=int or not 0<=x['micros']<=10**12 or
                x['value']!=(x['micros']+5000)//10000 or str(dt.datetime.fromtimestamp(x['at'],ZoneInfo(x['tz'])).date())<=z['cut']):return False
        return v['values']==[i['value'] for i in rows] and v['amount']==g['amount143'](z['channels'],v['values']) and v['digest143']==stamp(z['id'],z['channels'],rows)
    def ingest(w,k,z,jobs,rows,day,now,ident):
        if not jobs or job(w,k,z,day,ident)!=jobs or len(rows)!=len(jobs):return False
        for j,x in zip(jobs,rows):
            if not all(x.get(n)==v for n,v in j.items()):return False
        before=stamp(z)
        errors=[x.get('error','') for x in rows]
        vs=z['versions'];prior=vs[-1] if vs else {}
        if not any(errors):
            try:
                vals=[x['value'] for x in rows]
                amt=g['amount143'](z['channels'],vals)
                rev=dict(values=vals,amount=amt,v=len(vs)+1,evidence='Consulta automática · BRL',sent=day,
                         actor='Sistema',read143=rows,digest143=stamp(z['id'],z['channels'],rows))
                if not proof(z,rev) or any(not 0<=now-x['at']<=600 for x in rows):raise ValueError()
                old=prior.get('read143',[])
                if old and [(x['source'],x['tz']) for x in old]!=[(x['source'],x['tz']) for x in rows]:
                    raise ValueError()
            except Exception:errors=['conferencia']*len(rows)
        state='error' if any(errors) else 'ok'
        if state=='ok':
            if not old or vals!=prior.get('values'):
                vs.append(rev);z['state']='pending'
                g['trace75'](w,'Investimento consultado nas plataformas',z['id'],note=z['begin']+' a '+z['cut']+' · v'+str(rev['v']))
        elif z.get('sync143',{}).get('errors')!=errors:
            g['trace75'](w,'Coleta de mídia pendente',z['id'],note=z['cut']+' · '+', '.join(errors))
        z['sync143']=dict(at=now,status=state,errors=errors)
        return stamp(z)!=before
    def ready(z,now):
        s=z.get('sync143',{})
        return s.get('status')=='ok' and 0<=now-s['at']<86400
    def tasks():
        today=g['day74']();now=int(time.time())
        with closing(g['con74']()) as db:
            db.execute('pragma query_only=on')
            keys={v[0] for v in db.execute("select distinct k from sales80 join buyers80 using(k) where state='paid'")}
            keys.add(g['owner74']());pending=[]
            for k in sorted(keys):
                w=g['load75'](db,k)[1]
                if not w.get('windows142'):continue
                ident=native(k,w)
                for z in w['windows142']:
                    info=z.get('sync143',{})
                    if now-info.get('at',0)<(21600 if info.get('status')=='ok' else 1500):continue
                    js=job(w,k,z,today,ident)
                    if js:pending.append((info.get('at',0),k,z['id'],js))
        return sorted(pending,key=lambda x:x[0])[:32]
    def serve(conn):
        peer143(conn,'imagine-ads-dev')
        conn.settimeout(200)
        jobs=tasks()
        payload=json.dumps([js for _,k,uid,js in jobs]).encode()
        if len(payload)>99000:return
        conn.sendall(payload)
        for _,k,uid,js in jobs:
            rows=json.loads(conn.recv(32000))
            with g['transaction80']() as db:
                v,w=g['load75'](db,k)
                z=next((x for x in w.get('windows142',[]) if x['id']==uid),None)
                if z and ingest(w,k,z,js,rows,g['day74'](),int(time.time()),native(k,w)):
                    g['store75'](db,k,v,w)
            conn.sendall(b'ok')
    lock=threading.Lock()
    def listen():
        try:
            with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as s:
                s.bind('\0imagine.ads.dev.cuts143');s.listen(2)
                while True:
                    try:
                        with s.accept()[0] as conn:serve(conn)
                    except Exception as exc:print('Coleta Dev · sessão adiada',type(exc).__name__,flush=True)
        except Exception as exc:print('Coleta Dev · conexão adiada',type(exc).__name__,flush=True)
        finally:lock.release()
    def start():
        if lock.acquire(False):threading.Thread(target=listen,daemon=True).start()
    g.update(ready143=ready,proof143=proof,ingest143=ingest,job143=job,start143=start,tasks143=tasks,native143=native,provider143=provider)

def ui143(g):
    import re
    for key in ('PAGE75','PAGE76','PAGE80'):
        h=g[key]
        if key!='PAGE76':
            h=h.replace("esc(br(cut.cut))+' · aguardando apuração.'","esc(br(cut.cut))+' · '+esc(cut.notice143||'consulta automática pendente')+'.'")
        if key!='PAGE80':
            h=re.sub(r"    if\(can&&edit.*?\n",'',h)
            h=re.sub(r" if\(op==='report142'\).*?\n +const v=z.last,", " const v=z.last,",h,flags=re.S)
            h=re.sub(r"function media142\(id,x\)\{.*?\n *\}","",h,flags=re.S)
            h=h.replace("if(f.dataset.op==='media142')return media142(f.dataset.id,x);","").replace("['report142','approve142'","['approve142'")
            h=h.replace("if(!staff&&z.state==='pending')","if(!staff&&z.state==='pending'&&z.ready143)")
            h=h.replace('E(caption)+','E(z.notice143||caption)+').replace("'Mídia informada '+money(v.values[i])","'Investimento de '+money(v.values[i])+' desde '+fmt(c.begin)")
            h=h.replace("const v=z.last,edit=staff&&D.a.manage,can=", "const v=z.last,can=")
            h=h.replace("(v.reason?note(v.reason):''):'')+", """(v.reason?note(v.reason):''):z.channels.map((c,i)=>item(c.name,z.info143[i]||'Aguardando consulta automática')).join(''))+""")
            h=h.replace("item('Gestão do período','Versão '+v.v+' · '+v.evidence", "item('Gestão do período','Versão '+v.v+' · '+v.evidence+' · '+fmt(v.sent)")
            assert 'report142' not in h and 'media142' not in h and 'Informar mídia' not in h
        g[key]=h
    if 'HTML48' in g:
        h=g['HTML48'].replace("next+=move('report','Apuração mensal');","void 0;")
        h=h.replace("if(a==='report49')return reportForm51(o);","if(a==='report49')return;")
        h=re.sub(r"function reportForm51\(o\)\{.*?\n\}",'',h,flags=re.S)
        assert "move('report'" not in h and 'reportForm51(' not in h
        g['HTML48']=h

def patch143(s,pic,fixture=False):
    def sub(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError('Âncora '+a[:38]+' '+str(s.count(a)))
        s=s.replace(a,b)
    if not fixture:
        sub('try:recur75();tick139();sync78()','try:start143();recur75();tick139();sync78()')
        sub("elif op=='report51':","elif op=='report51':\n        must48(False,'A apuração financeira é automática.')")
    sub('project142=project,act142=act,','amount143=amount142,blocked143=blocked,project142=project,act142=act,')
    left=s.index("if op=='report142':")
    right=s.index("else:\n                need(allowed(a,k,mode)",left)
    s=s[:left]+"if op=='report142':\n                need(False,'A apuração financeira é automática.',403)\n            "+s[right:]
    sub("rev=vs[-1]\n                need(rev['amount']==amount142", """rev=vs[-1]
                if op=='approve142':
                    need(g['ready143'](z,int(__import__('time').time())) and rev.get('read143') and g['proof143'](z,rev),'Atualize a apuração automática.',409)
                need(rev['amount']==amount142""")
    sub("end=z['cut'];cuts[z['id']]=z","""end=z['cut'];cuts[z['id']]=z
                if z['state']=='approved' and (not z['versions'] or not z['versions'][-1].get('read143') or not g['proof143'](z,z['versions'][-1])):err('Consulta de mídia divergente')""")
    sub("s['channels']=[{k:c[k] for k in ('name','floor','begin')} for c in z['channels']]", """s['channels']=[{k:c[k] for k in ('name','floor','begin')} for c in z['channels']]
                info=z.get('sync143',{})
                s['ready143']=g['ready143'](z,int(__import__('time').time()))
                reasons={'vinculo':'Conexão da conta pendente','permissao':'Renove o acesso à plataforma','incompleto':'Sem gasto confirmado pela plataforma','moeda':'Moeda incompatível com o contrato','canal':'Canal sem integração','periodo':'Aguardando fechamento do período','escopo':'Conferir escopo autorizado','conta':'Conta divergente','valor':'Investimento em conferência','conferencia':'Verificar conta e período','':'Consulta automática'}
                s['info143']=[reasons.get(t,'Nova tentativa automática') for t in info.get('errors',[])]
                if s['state'] in ('waiting','pending') and not s['ready143']:
                    if len(s['info143'])==1:s['notice143']=s['info143'][0] if info.get('status')=='error' else 'Atualizando consulta'
                    else:s['notice143']='Consulta automática pendente'
                if s['state']=='pending' and s['ready143']:s['notice143']='Investimento consultado · confira a gestão'""")
    sub("if z['versions']:\n                    v=z['versions'][-1];s['last']", "if z['versions'] and (s['state']!='pending' or s['ready143']):\n                    v=z['versions'][-1];s['last']")
    marker='    ui142(globals())\n'
    add='\n'.join(inspect.getsource(f) for f in [peer143,account143,engine143,ui143])
    sub(marker,marker+textwrap.indent(add+'\nengine143(globals())\nui143(globals())\n','    '))
    return s

def check143(g):
    import copy,time,json
    assert g['ENV56']=='dev' and not g['PROD56']
    for p in ('PAGE75','PAGE76'):
        assert 'notice143' in g[p] and 'Informar mídia' not in g[p] and 'media142' not in g[p]
    day='2026-12-27';start='2026-12-21';due='2027-01-10';issue='2026-12-31'
    k=g['owner74']();now=int(time.time());ident='b'*64
    assert now>=1798340400
    owner=dict(admin=False,actor='test');staff=dict(admin=True,manage=True,actor='staff')
    r=g['case139'](g,k,day,due)[1];r['performance_reports']=[]
    roll=g['roll78'];reserve=g['reserve139']
    def wallet():
        w=g['fresh75']()
        for p,n in [('social',31000),('agents',15500)]:
            w['contracts'].append(dict(id=p,p=p,ref=p,name=p,monthly=True,next='2027-01-21',state='active',amount=n,count=1,start=start,migration141='2027-01-21',pixEligible=False))
        g['setup142'](w,k,r,[],start,day)
        roll(w,day)
        return w
    w=wallet()
    def z():return w['windows142'][0]
    def jobs():return g['job143'](w,k,z(),day,ident)
    def put(*values):
        js=jobs()
        rows=[dict(j,error='incompleto') if n is None else dict(j,value=n,micros=n*10000,tz='America/Sao_Paulo',at=now,source=ident if j['native'] else 'a'*64) for j,n in zip(js,values)]
        g['ingest143'](w,k,z(),js,rows,day,now,ident)
    def act(a,op='approve142',date=day,v=1,n=30000):
        return g['act142'](w,k,'main',dict(op=op,id=z()['id'],confirmed=True,version=v,amount=n,values=[150000],evidence='SIM-TEST',note='Revisar'),a,date)
    def deny(*args,**kw):
        try:act(*args,**kw)
        except g['Err74']:return
        raise AssertionError()
    def plan():
        return g['info137'](owner,k,'main',g['rows139']([],w),w,{},day)
    assert not g['job143'](w,k,z(),'2026-12-26',ident)
    assert jobs()[0]['cut']=='2026-12-26' and jobs()[0]['start']==start
    assert not g['job143'](w,'another',z(),day,ident)
    assert plan()['timeline137'][0]['amount']==30000
    deny(staff,'report142')
    put(None);deny(owner)
    assert not z()['versions'] and plan()['cuts142'][0]['info143']
    put(150000);put(150000)
    assert z()['state']=='pending' and len(z()['versions'])==1
    assert 'source' not in json.dumps(plan()['cuts142']) and plan()['cuts142'][0]['ready143']
    deny(staff);deny(dict(owner,buyer80='alien'))
    put(None);deny(owner);put(150000)
    act(owner,'reject142');put(150000)
    assert z()['state']=='disputed'
    put(110000);deny(owner)
    pending=copy.deepcopy(w)
    act(owner,date='2026-12-30',v=2,n=22000)
    assert not jobs() and plan()['timeline137'][0]['amount']==52000
    roll(w,issue)
    req=reserve(k,w,issue,1)
    assert req and req['value']==52000 and req['due']==due and not reserve(k,w,issue,2)
    z()['versions'][-1]['read143'][0]['micros']+=1
    assert g['audit142'](w,issue)['issues']
    w=pending;act(owner,date=issue,v=2,n=22000)
    roll(w,issue)
    assert reserve(k,w,issue,1)['value']==30000 and w['next139'][0]['due142']=='2027-02-10'
    r['offer_snapshot']['media_by_channel_cents']['google_ads']=500000
    w=wallet()
    assert [j['p'] for j in jobs()]==['google','meta']
    put(None,150000)
    assert not z()['versions']
    put(10000,150000)
    assert z()['versions'][-1]['amount']==z()['channels'][0]['floor']+30000
    print('CHECK coleta por canal, recusa de entrada manual, integridade, aceite, contestação, D-10 e atraso OK')

def testReader143(src):
    h=dict(__name__='test')
    exec(compile(src,'reader','exec'),h)
    now=1798462800
    j=dict(uid='d'*32,link='a'*32,native=True,p='meta',account=account143('meta','1234567890'),start='2026-12-21',cut='2026-12-26')
    a=dict(provider='meta',campaigns='*',account='1234567890',access='read',expires=now+1000,viewer='f'*32,credential=dict(token='test'))
    issued=[]
    def run(j=j,a=a,defect=''):
        def fake(host,path,headers,payload=None):
            issued.append(host)
            if host==h['META']:
                assert payload is None and path.startswith('/v27.0/act_1234567890')
                if '/insights?' in path:
                    from urllib.parse import parse_qs
                    assert json.loads(parse_qs(path.split('?')[1])['time_range'][0])==dict(since=j['start'],until=j['cut'])
                    r=dict(account_id=a['account'],account_currency='BRL',date_start=j['start'],date_stop=j['cut'],spend='1250.25')
                    if defect=='zero':r['spend']='0.00'
                    if defect=='negative':r['spend']='-1'
                    if defect=='period':r['date_start']='2026-12-22'
                    if defect=='empty':return dict(data=[])
                    if defect=='partial':return dict(data=[r],paging=dict(next='x'))
                    return dict(data=[r])
                return dict(account_id=a['account'],currency='USD' if defect=='currency' else 'BRL',timezone_name='America/Sao_Paulo')
            if host==h['AUTH']:
                assert path=='/token'
                return dict(access_token='test')
            assert host==h['GOOGLE'] and path=='/v26/customers/1234567890/googleAds:search'
            sql=json.loads(payload)['query']
            assert sql.startswith('SELECT ') and ' FROM customer' in sql
            if 'cost_micros' not in sql:
                return dict(results=[dict(customer=dict(id=a['account'],currencyCode='BRL',timeZone='America/Sao_Paulo',manager=defect=='manager'))])
            assert "BETWEEN '2026-12-21' AND '2026-12-26'" in sql
            row=dict(customer=dict(id=a['account'] if defect!='account' else '0'),metrics=dict(costMicros='710125000'))
            if defect=='missing':row['metrics']={}
            return dict(results=[row],nextPageToken='more' if defect=='page' else '')
        return h['select143'](j,[a],lambda:now,fake)
    assert run()['value']==125025 and run(defect='zero')['value']==0
    for case in ('negative','partial','empty','period','currency'):assert run(defect=case).get('error')
    n=len(issued)
    for change in [dict(account='1234567891'),dict(campaigns=['11']),dict(access='write'),dict(expires=now)]:
        assert run(a=dict(a,**change)).get('error')
    assert len(issued)==n
    google=dict(a,provider='google',billing143=j['link'],since143='2026-12-21',credential=dict(client_id='test',client_secret='test',refresh_token='test'))
    q=dict(j,native=False,p='google',account='')
    assert run(q,google)['value']==71013
    for case in ('manager','account','missing','page'):assert run(q,google,case).get('error')
    assert run(dict(q,link='e'*32),google).get('error') and run(q,dict(google,since143='2026-12-22')).get('error')
    print('CHECK Meta e Google Ads simulados: leitura, precisão, canal, período, moeda, acesso e resposta incompleta OK')

def deploy143(mode,deployer,prior):
    import subprocess,stat,tempfile
    def trusted(p):
        assert p.resolve()==p and p.is_file() and p.stat().st_uid==0 and not p.stat().st_mode&0o022
        return p
    reader=trusted(Path('/usr/local/lib/imagine-ads-dev/reader.py'))
    backup=Path.cwd()/'leitor143.before'
    old=trusted(backup if backup.exists() else reader).read_bytes()
    assert hashlib.sha256(old).hexdigest()=='efb6c167c9504821205989414dbaee42cf6e88386a1f8ddce599faca229ea5ed'
    new=reader143(old.decode()).encode()
    current=reader.read_bytes()
    assert current in (old,new)
    testReader143(new)
    subprocess.run(['systemctl','is-active','--quiet','imagine-ads-dev.timer'],check=True)
    if mode=='verify':assert current==new
    if mode=='apply' and not backup.exists():
        with backup.open('xb') as b:b.write(old);b.flush();os.fsync(b.fileno())
    def write(src,out):
        assert trusted(backup).read_bytes()==old and trusted(reader).read_bytes()==src
        attr=reader.stat()
        with tempfile.NamedTemporaryFile(dir=reader.parent,delete=False) as f:
            f.write(out);f.flush();os.fchown(f.fileno(),attr.st_uid,attr.st_gid)
            os.fchmod(f.fileno(),stat.S_IMODE(attr.st_mode));os.fsync(f.fileno())
        assert reader.read_bytes()==src
        os.replace(f.name,reader)
        assert reader.read_bytes()==out
    target=new if mode=='apply' else old if mode=='back' else current
    try:
        if target!=current:write(current,target)
        deployer(mode,143,prior,patch143,check143)
    except BaseException:
        if current!=target and reader.read_bytes()==target:write(target,current)
        raise
    print('CHECK leitor',hashlib.sha256(target).hexdigest()[:16])

def status143(g):
    from contextlib import closing
    assert not g['PROD56'] and g['ENV56']=='dev'
    k=g['owner74']()
    with closing(g['con74']()) as db:
        db.execute('pragma query_only=on')
        w=g['load75'](db,k)[1]
        print('CHECK cortes',len(w.get('windows142',[])),'pendências financeiras',len(w.get('hold142',[])))
        for z in w.get('windows142',[])[-3:]:
            state=z.get('sync143',{})
            print('CHECK coleta',z['begin'],z['cut'],z['state'],state.get('status'),state.get('errors'),len(z['versions']))
            if z['versions'] and z['versions'][-1].get('read143'):
                r=z['versions'][-1];assert g['proof143'](z,r)
                print('CHECK período e origem confirmados',len(r['values']),'canais')

if __name__=='__main__':
    try:
        assert sys.flags.isolated and __debug__ and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
        p=Path.cwd()/'r130.py'
        assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
        assert hashlib.sha256(p.read_bytes()).hexdigest()=='5ca2067c0595109db489fa2ea6fc28a0b2f9abbf0e7256087089648257dd91e7'
        v=runpy.run_path(str(p))
        def approved(n,digests):
            p=Path.cwd()/('r'+str(n)+'.py')
            assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
            assert hashlib.sha256(p.read_bytes()).hexdigest() in digests
            return runpy.run_path(str(p))
        a=approved(126,{'b9e72736262c3fc40b979fa802f0ea8850111466407ec0efe2bf866c35ac08d4'})
        b=approved(127,{'b1dd9748a7906b3749f2cf0471f345a7a6a407c06b53e6940658cc593aee171e','e5106c91f1138eb8c57e485957b913de3c19bc9787d3db19b9220dcccb0d6228'})
        c=approved(129,{'aa0243d8e8055a36dfcd409432f8322488c583612b0eb7c13daa167ed6d2939c'})
        def prior(s,p):return c['patch129'](b['patch127'](a['patch126'](s,p),p),p)
        def prior130(s,p):return v['patch130'](prior(s,p),p)
        d=approved(132,{'575965a875ecda26a21ed37b9e07685a378399316f83cd21a87f239ea1ffbe03'})
        def prior132(s,p):return d['patch132'](prior130(s,p),p)
        h=approved(135,{'cc5397b52a87b84f10b8f4498371f34ebb41cf3c25f5162297ee7881d334af4c'})
        def prior135(s,p):return h['patch135'](prior132(s,p),p)
        os.umask(0o077)
        proof=Path.cwd()/'dates137.json'
        historic=approved(137,{'d5f112de6efea0cd6a06f333bd2121f73299e62bd9f0e87efc27be987b9972fe'})
        evidence=json.loads(historic['trusted137'](proof).read_bytes())
        assert len(evidence)==2 and all(re.fullmatch('[0-9a-f]{32}',k) and datetime.date.fromisoformat(t).isoformat()==t for k,t in evidence.items())
        historic['patch137'].__globals__['evidence']=evidence
        prev=approved(138,{'d0ff14306445eeb40360924a780cebd5f0dcd28ec7b204f5a2a63121a30b4ef2'})
        prev['patch138'].__globals__['historic']=historic
        def prior138(s,p):return prev['patch138'](prior135(s,p),p)
        current=approved(139,{'b61c505bd8028cd62c5e370ec300bfc00529877cb42e58617430f4af5bcf1ccf'})
        def prior139(s,p):return current['patch139'](prior138(s,p),p)
        r140=approved(140,{'8befcd94c06be89806d4836a3dcd9f135095e2f7f2ebb1633bb04ae2868da171'})
        def prior140(s,p):return r140['patch140'](prior139(s,p),p)
        r141=approved(141,{'789dac955bd0165898feaeae64819237f726c4c7edb58a9c46b759475790f963'})
        def prior141(s,p):return r141['patch141'](prior140(s,p),p)
        r142=approved(142,{'63a01ee51c0e5bb1c4c6fa0b59a06f588699e2f2c0d90537158a54c6d7b5f7cf'})
        def prior142(s,p):return r142['patch142'](prior141(s,p),p)
        mode=sys.argv[1]
        if mode in ('preview','audit','status'):
            path=historic['trusted137'](Path('/opt/imagine-conta21/api.py'))
            if mode=='preview':
                code=patch143(path.read_text(),'')
                g={'__name__':'qa','__file__':str(path)}
                exec(compile(code,'candidate','exec'),g)
            else:g=runpy.run_path(str(path))
            if mode!='status':r142['simulate142'](g)
            status143(g)
        else:deploy143(mode,a['deploy'],prior142)
        print('R143',mode,'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        if isinstance(e,ValueError) and str(e).startswith(('Âncora ','Interface ')):print(str(e)[:80])
        sys.exit(1)
