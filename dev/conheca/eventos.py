# Eventos do tour. Nenhum texto do cliente é aceito ou retornado.
def pendencias_faisca(contratos):
    return [dict(offer=c['offer'],review=c['state']=='pending') for c in contratos
            if not c['delegated'] and (c['state']=='pending' or c['payment'] in ('queued','pending','checking','review'))]

def evento_faisca(a,b):
    need80(not PROD56 and ENV56=='dev' and a and a.get('csrf') and b.get('csrf')==a['csrf'],'Sessão inválida.',403)
    need80(a['demo'] or a['k']==owner74(),'Sessão inválida.',403)
    k=a['k']
    src=b.get('product')
    event=b.get('event')
    pos=b.get('step')
    visit=b.get('visit')
    fields={'op','product','visit','event','step','csrf'}
    need80(type(src)==str and src in TOURS_FC and type(visit)==str and re.fullmatch('[0-9a-f]{32}',visit))
    need80(type(event)==str and event in ('open','start','step','interact','explore','complete','plans','cart'))
    need80(type(pos)==int and (0<=pos<len(TOURS_FC[src][1]) if event in ('step','interact') else pos==-1))
    ref=''
    if event=='cart':
        fields.add('orderRef')
        need80(src in catalog80() and type(b.get('orderRef'))==str and re.fullmatch('[a-f0-9]{32}',b['orderRef']))
        ref=code89('fc-cart',k,b['orderRef'])
    need80(set(b)==fields)
    client=code89('fc-company',k)
    visit=code89('fc-visit',k,visit)
    now=now80()
    with transaction80() as d:
        principal82(d,a)
        d.execute("""CREATE TABLE IF NOT EXISTS fc_tours(
          company text,visit text,product text,event text,step integer,at integer,cart text,complement integer,
          PRIMARY KEY(company,visit,product,event,step))""")
        d.execute("CREATE INDEX IF NOT EXISTS fc_tours_time ON fc_tours(at)")
        d.execute('DELETE FROM fc_tours WHERE at<?',(now-30*86400,))
        need80(d.execute('SELECT count(*) FROM fc_tours WHERE company=? AND at>?',(client,now-60)).fetchone()[0]<160,'Aguarde um instante.',429)
        comp=0
        if event=='open':
            offers={x[0] for x in d.execute("SELECT DISTINCT w.offer FROM work83 w JOIN sales80 s ON w.oid=s.id AND w.k=s.k LEFT JOIN life82 l ON l.num=w.number WHERE w.k=? AND s.state='paid' AND coalesce(l.state,'') not in ('closed','paused')",(k,))}
            comp=int(bool(offers) and src not in offers)
        if event=='complete':
            total=d.execute("SELECT count(*) FROM fc_tours WHERE company=? AND visit=? AND product=? AND event='step'",(client,visit,src)).fetchone()[0]
            need80(total==len(TOURS_FC[src][1]),'Tour incompleto.',409)
        d.execute('INSERT OR IGNORE INTO fc_tours VALUES (?,?,?,?,?,?,?,?)',(client,visit,src,event,pos,now,ref,comp))
    return dict(ok=True)

def relatorio_faisca(ctx,u):
    must48(not PROD56 and ENV56=='dev' and ctx.app=='portal' and all(permits48(u,'portal',p) for p in ('consultar','aprovar')))
    now=now80()
    since=now-30*86400
    buckets={k:{} for k in TOURS_FC}
    paid={}
    with closing(con74()) as d:
        d.execute('pragma query_only=on')
        d.execute('begin')
        if d.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='fc_tours'").fetchone():
            for who,visit,product,act,n,at,order,comp in d.execute("SELECT * FROM fc_tours WHERE at>=?",(since,)):
                if product not in buckets:continue
                v=buckets[product].setdefault((who,visit),dict(events=set(),actions=set(),comp=0))
                v['events'].add(act)
                if act=='open':v['comp']=comp
                if act=='interact':v['actions'].add(n)
                if act=='cart':v.update(order=order,at=at)
            for k,nonce,created,raw in d.execute("SELECT k,nonce,created,data FROM sales80 WHERE state='paid' AND created>=?",(since,)):
                for r in json.loads(raw)['q']['items']:
                    paid[code89('fc-cart',k,nonce),r['offer']]=created
    result=[]
    for product,visits in buckets.items():
        name,steps=TOURS_FC[product]
        valid={key:v for key,v in visits.items() if 'open' in v['events']}
        row={t:sum(t in v['events'] for v in valid.values()) for t in ('open','start','explore','complete','plans','cart')}
        acts=[sum(n in v['actions'] for v in valid.values()) for n in range(len(steps))]
        orders={v['order'] for v in valid.values() if v.get('order') and paid.get((v['order'],product),0)>=v['at']}
        gap={v['order'] for v in valid.values() if v.get('order') and v['at']<=now-86400 and v['order'] not in orders}
        row.update(name=name,clients=len({w for w,_ in valid}),interest=steps[acts.index(max(acts))] if any(acts) else '—',
                   complementary=len({w for (w,_),v in valid.items() if v['comp'] and 'plans' in v['events']}),
                   paid=len(orders),abandoned=len(gap))
        result.append(row)
    return dict(rows=result)

