"""Imagine Dev | Emissão em D-10, composição mensal e agenda de pagamentos.
Aplica a agenda R137 junto com a regra nova sobre a R135. Não faz chamadas ao gateway.
"""
from pathlib import Path
import hashlib, inspect, os, runpy, sys, textwrap, traceback, json, re, datetime

def engine138(g):
    assert g['ENV56']=='dev' and not g['PROD56']
    day,shift,stamp,require=g['date76'],g['shift78'],g['stamp75'],g['insist75']
    def cycle138(c,begin,d):
        # begin é o primeiro dia ainda não coberto. Uma transição não cria um segundo boleto.
        q=g['quote78'](c['amount'],begin,d)
        partial=q['days']!=q['span']
        due=q['end'] if partial else begin
        return dict(**q,due=due,issue=shift(due,-10),full138=c['amount'],
                    through=g['month78'](due,1,d),total138=q['amount']+(c['amount'] if partial else 0))
    def monthly138(x,w):
        if x.get('kind','base')!='base' or not x.get('contract'):return False
        return bool(x.get('monthly138') or any(c['id']==x['contract'] and c['monthly'] for c in w.get('contracts',[])))
    def key138(x,w):
        if monthly138(x,w):return 'monthly'
        if x.get('local') and x['p']=='social' and not x.get('contract'):return 'social-legacy'
        return 'single/'+x['id']
    def invoices138(k,rows,w=None):
        buckets={}
        for x in rows:
            if x['state']!='open' or not x.get('due') or x.get('origin'):continue
            if not x.get('eligible') and not monthly138(x,w or {}):continue
            buckets.setdefault((x['due'],key138(x,w or {})),[]).append(x)
        result=[]
        for (dt,key),xs in sorted(buckets.items()):
            ids=[x['id'] for x in xs]
            valid=all(x.get('eligible') and not (x.get('automatic') or x.get('conflict') or g['blocked78'](x,dt)) for x in xs)
            value=sum(x['amount'] for x in xs)
            rev=stamp(k,dt,key,valid,sorted((x['id'],x['amount']) for x in xs))
            result.append(dict(id=stamp('F138',k,dt,key),revision=rev,due=dt,total=value,ids=ids,
                               monthly138=key=='monthly',can138=bool(valid and len(ids)<=60)))
        return result
    def guard138(w,rows,k,b):
        if b['op']=='advance':require(False,'A fatura mensal é emitida dez dias antes do vencimento.',409)
        if b['op']!='pay':return
        ids=b.get('ids')
        require(type(ids)==list and 0<len(ids)<=60 and all(type(i)==str for i in ids))
        picks=[g['pick74'](rows,i) for i in ids]
        require(not any(z.get('automatic') or z.get('conflict') or g['blocked78'](z,g['day74']()) for z in picks),
                'Confira a conciliação e o Pix Automático.',409)
        if any(monthly138(z,w) for z in picks):
            require(any(inv['monthly138'] and inv['can138'] and set(inv['ids'])==set(ids)
                        and len(inv['ids'])==len(ids) for inv in invoices138(k,rows,w)),
                    'Revise a mensalidade completa. Parcelas e avulsos ficam em separado.',409)
    def auto138(w,dt,items):
        # Nunca liquidar só parte da mensalidade nem incluir um item sem autorização.
        due=items[0]['due']
        return {x['id'] for x in items}=={x['id'] for x in w['bills'] if x['state']=='open'
             and x['due']==due and monthly138(x,w)} and all(x.get('eligible') and not x.get('conflict') for x in items)
    def flag138(w):
        # Não debitar parte de uma fatura mista. Só as linhas novas podem receber o sinal de automático.
        batches={}
        for x in w['bills']:
            if x['state']=='open' and monthly138(x,w):batches.setdefault(x['due'],[]).append(x)
        for xs in batches.values():
            if not all(z.get('automatic') for z in xs):
                for z in xs:z.pop('automatic',None)
    old_info=g['info137']
    def agenda138(a,k,mode,rows,w,sw,today):
        # A mesma autorização usada no Financeiro. As previsões nunca entram em ids a pagar.
        info=old_info(a,k,mode,rows,dict(w,contracts=[]),sw,today)
        if not info:return {}
        extras=[x for x in info['timeline137'] if x['kind']!='bill']
        bills=[];seen=set()
        found={x['id']:x for x in rows}
        def item(z):
            return dict(p=z['p'],name=z['name'],amount=z['amount'])
        for inv in invoices138(k,rows,w):
            xs=[found[i] for i in inv['ids']]
            seen.update(inv['ids'])
            first=xs[0]
            can=inv['can138']
            if any(x['p']=='social' and not x.get('contract') for x in xs):
                can=can and not any(x['p']=='social' and not x.get('contract') and x['state']=='open' and x not in xs for x in rows)
            bills.append(dict(kind='bill',due=inv['due'],amount=inv['total'],name='Mensalidade única' if inv['monthly138'] else
                    first['name'] if len(xs)==1 else 'Renovação do Social',p=first['p'],can=can,
                    auto=all(x.get('automatic') for x in xs),items138=list(map(item,xs)),invoice138=inv['id'],
                    rev138=inv['revision'],monthly138=inv['monthly138']))
        for x in rows:
            if x['state']=='open' and x['id'] not in seen and g['price75'](x['amount']):
                bills.append(dict(item(x),kind='bill',due=day(x.get('due')),can=False,auto=False))
        groups={}
        for c in w['contracts']:
            begin=day(c.get('next'))
            if not begin or c.get('state')!='active' or not g['price75'](c.get('amount')):continue
            if c['monthly']:
                q=cycle138(c,begin,w['day'])
                due=q['due'];n=q['total138']
            else:
                parts=c.get('parts',1)
                if not 0<=c.get('count',0)<parts:continue
                n=c['amount']//parts+int(c.get('count',0)<c['amount']%parts)
                due=begin
            if due<=today or any(z.get('contract')==c['id'] and z.get('due')==due and z.get('kind','base')=='base' for z in rows):continue
            if c['monthly']:
                v=groups.setdefault(due,dict(kind='auto',amount=0,p='',name='Mensalidade única',items138=[],
                    issue=shift(due,-10),due=due,monthly138=True,auto=bool(w.get('r78',{}).get('pix'))))
                v['amount']+=n
                v['auto']=v['auto'] and bool(c.get('pixEligible',True))
                v['items138'].append(dict(p=c['p'],name=c['name']+(' · inclui proporcional' if begin!=due else ''),amount=n))
            else:
                extras.append(dict(kind='auto',amount=n,p=c['p'],name=c['name']+(' · parcela %d/%d'%(c.get('count',0)+1,parts) if parts>1 else ''),
                                   issue=shift(due,-10),due=due,auto=False))
        bydate=lambda z:(z['due'] or 'z',not z.get('monthly138',False))
        return dict(timeline137=sorted(bills,key=bydate)+sorted(extras+list(groups.values()),key=bydate))
    g.update(cycle138=cycle138,key138=key138,guard138=guard138,invoices78=invoices138,
             flag138=flag138,auto138=auto138,info137=agenda138)

def ui138(g):
    for page in ('PAGE75','PAGE80'):
        h=g[page]
        def sub(a,b):
            nonlocal h
            if h.count(a)!=1:raise ValueError('Interface '+page+' '+a[:40])
            h=h.replace(a,b)
        sub('first=list.find(x=>x.kind==="bill"&&x.can)','first=list.find(x=>x.kind==="bill"&&x.can&&!f.warnings?.length)')
        sub('x.kind==="bill"&&x.can&&!f.warnings?.length?link("pagar","Revisar e pagar",main)', 'x.kind==="bill"&&x.can&&!f.warnings?.length?link("pagar-"+x.invoice138+"-"+x.rev138,"Revisar e pagar",main)')
        sub('const n=x.kind==="renew"?',"""const detail138=x.monthly138?'<div class="composition138">'+x.items138.map(z=>'<div><span>'+esc(z.name)+'</span><span>'+esc(cash(z.amount))+'</span></div>').join('')+'</div>':'';
   const n=x.kind==="renew"?""")
        sub("esc(text(x))+'</p></div>'","esc(text(x))+'</p>'+detail138+'</div>'")
        sub('return "Emissão prevista em "+br(x.issue)', 'return (x.issue<=f.today?"Emissão em conferência":"Emissão prevista em "+br(x.issue))')
        sub('group=first?rows.filter(x=>x.can&&x.due===first.due):[];', 'group=[];')
        i=h.index(' const main=group.length>1?')
        h=h[:i]+""" const main=first||rows[0]||soon;
"""+h[h.index(' const detail=list.filter',i):]
        sub('),group=[];',');')
        h=h.replace('</style>',""" .up137 .composition138{display:grid;gap:6px;margin-top:10px;font-size:14px;border-top:1px solid #edeef0;padding-top:10px}
 .composition138>div{display:flex;gap:12px;justify-content:space-between;align-items:baseline}
 .composition138>div span:last-child{white-space:nowrap;font-weight:600;font-variant-numeric:tabular-nums}
 .up137 .line137>div:nth-child(2){min-width:0}
 </style>""",1)
        if page=='PAGE75':
            i=h.index('function review137(){')
            h=h[:i]+"""function review137(key){
 const match=D.timeline137?.find(x=>x.can&&x.kind==='bill'&&key==='#pagar-'+x.invoice138+'-'+x.rev138);
 const inv=match&&D.invoices?.find(z=>z.id===match.invoice138&&z.revision===match.rev138);
 if(!inv||!inv.can138||match.amount!==inv.total||D.warnings.length)return toast75('A fatura mudou ou está em conferência. Confira o extrato.');
 return show78('invoice78',inv.id)
}
function manual138(z){
 return z.state==='open'&&z.eligible&&!z.automatic&&!over78(z)&&!z.conflict&&!D.invoices?.some(i=>i.monthly138&&i.ids.includes(z.id))
}
"""+h[h.index('const f135=(()=>{',i):]
            sub("const pay137=location.hash==='#pagar';","const pay137=location.hash.startsWith('#pagar-')?location.hash:'';")
            sub('if(pay137)review137();','if(pay137)review137(pay137);')
            sub("const ok=x=>x.state==='open'&&x.eligible&&!over78(x)&&!x.automatic&&!x.conflict;","const ok=manual138;")
            sub("r=>r.eligible&&!over78(r)&&selected.has(r.id)","r=>manual138(r)&&selected.has(r.id)")
            sub("filtered75().filter(z=>z.eligible&&!over78(z)).forEach","filtered75().filter(manual138).forEach")
            sub("can=rows.filter(z=>!over78(z));","can=inv.can138&&!D.warnings.length?rows:[];")
            sub("let inv=find(D.invoices,id),items=inv.ids.map(k=>find(D.rows,k)).filter(x=>!over78(x));",
                """let inv=find(D.invoices,id);
  if(!inv?.can138||D.warnings.length)return toast75('Aguarde a conferência da fatura.');
  const items=inv.ids.map(k=>find(D.rows,k));
  if(items.some(x=>!x||x.state!=='open'||!x.eligible||over78(x)||x.automatic||x.conflict)||total(items)!==inv.total)return toast75('Confira as alterações no extrato.');""")
            sub("+' · '+rows.length+' '+(rows.length===1?", "+(inv.monthly138?' · MENSALIDADE ÚNICA':' · AVULSA')+' · '+rows.length+' '+(rows.length===1?")
            sub("+link('#bills','Escolher itens')","+(inv.monthly138?'':link('#bills','Escolher itens'))")
            sub("D.invoices?.length&&!filterP&&!filterS&&!search&&!from&&!to?'<details class=\"invoicegroup135\"><summary>Faturas agrupadas (", """D.invoices?.length&&!filterP&&(!filterS||filterS==='open')&&!search&&!from&&!to?'<details open class="invoicegroup135"><summary>Faturas por vencimento (""")
            sub('Os itens destas faturas também aparecem no extrato.', 'As mensalidades formam uma fatura por vencimento. Parcelas e avulsos ficam separados.')
            sub("'Consulte a origem da cobrança para conferir as formas de pagamento.'", """D.invoices?.some(i=>i.monthly138&&i.ids.includes(x.id))?'Item da mensalidade única. Confira a fatura completa sem filtros.':'Consulte a origem da cobrança para conferir as formas de pagamento.'""")
            sub("(D.timeline137||sum(r,'forecast')).filter", "(D.timeline137||sum(r,'forecast')).flatMap(x=>x.monthly138&&x.kind!=='bill'?x.items138:[x]).filter")
            sub("(!D.rows.some(x=>x.contract===c.id&&x.state==='open')?btn('advance','Antecipar fatura',c.id):'')+btn('request'", "btn('request'")
            sub('A primeira mensalidade é proporcional ao ciclo após a carência.', 'Emissão 10 dias antes. A transição proporcional entra na mesma fatura da mensalidade. Ativação e parcelas seguem as datas contratadas.')
            sub("'Primeiro vencimento no aceite.'", "c.monthly?'Vencimento comum da empresa.':'Primeiro vencimento no aceite.'")
            sub("item('Primeira cobrança',fmt(q.begin)", "item(q.due?'Primeira fatura em '+fmt(q.due):'Primeira cobrança',fmt(q.begin)")
            sub("money(q.amount))+\n  note((c.trial", "money(q.total138??q.amount))+\n  note((q.due&&q.due!==q.begin?'Inclui o proporcional de '+money(q.amount)+' e o próximo mês de '+money(q.full138)+'. ':'')+(c.trial")
            sub("fmt(q.end)+'. ':'')+(c.pixEligible", "fmt(q.through||q.end)+'. ':'')+(c.pixEligible")
            sub("{quoted:q.amount,begin:q.begin}", "{quoted:q.total138??q.amount,begin:q.begin,due138:q.due||''}")
        else:
            sub('A transição começa no primeiro período ainda sem fatura.', 'A emissão ocorre 10 dias antes do vencimento. O período de transição e o mês seguinte entram na mesma fatura.')
            sub("date(y.begin)+' · '+money(y.amount)", "date(y.days===y.span?y.begin:y.end)+' · '+money(y.days===y.span?y.amount:y.amount+y.full)")
            sub("'Proporcional de transição')+' de '","'Inclui '+money(y.amount)+' proporcionais')+' de '")
            sub("date(y.end)+' · '+money(y.full)", """(y.days===y.span?date(y.end)+' · ': 'Incluídos na primeira fatura · ')+money(y.full)""")
            sub("por mês, sempre no dia '+z.day", "por mês, em uma fatura emitida 10 dias antes do vencimento no dia '+z.day")
        g[page]=h

def rules138(s,full=True):
    def sub(a,b,count=1):
        nonlocal s
        if s.count(a)!=count:raise ValueError('Âncora '+a[:48]+' ('+str(s.count(a))+')')
        s=s.replace(a,b)
    sub("if c['monthly']:return quote78(c['amount'],begin,day)","if c['monthly']:return cycle138(c,begin,day)")
    sub("        if not begin or begin>until:break","""        if not begin or begin>until:break
        due=begin""")
    sub("""            info=quote78(c['amount'],begin,w['day'])
            if info['days']!=info['span']:name+=' · proporcional %d/%d'%(info['days'],info['span'])
            n=info.pop('amount')
            nxt=info['end']""","""            q=cycle138(c,begin,w['day'])
            due=q['due']
            if due>until:break
            n=q['total138'];nxt=q['through']
            info=dict(begin=begin,end=nxt,monthly138=True,span=days78(due,nxt),days=days78(begin,nxt))
            if begin!=due:
                info.update(prorata138=q['amount'],fraction138=[q['days'],q['span']])
                name+=' · mês + proporcional %d/%d (%s)'%(q['days'],q['span'],cash78(q['amount']))""")
    sub("line78(w,c,'base',begin,n,name,**info)","line78(w,c,'base',due,n,name,**info)")
    sub("issue78(w,c,shift78(dt,7))","issue78(w,c,shift78(dt,10))\n        for z in w['bills'][size:]:z['issuedAt']=dt")
    sub("    sweep78(w,dt)","    flag138(w)\n    sweep78(w,dt)")
    sub("        for due,items in batches.items():","        for due,items in batches.items():\n            if not auto138(w,dt,items):continue")
    sub("if late < -7:continue","if late < -10:continue")
    sub("event={-7:'emitida'","event={-10:'emitida'")
    sub("buckets.setdefault((event,due,stop),[]).append(z)","""group=key138(z,w)
        buckets.setdefault((event,due,group,'' if late<=0 else stop),[]).append(z)""")
    sub("for (event,due,stop),items in buckets.items():","for (event,due,group,stop),items in buckets.items():")
    sub("notify78(w,event,[due,stop,[z['id'] for z in items]],dt,label", "notify78(w,event,[due,group] if event=='emitida' else [due,stop,[z['id'] for z in items]],dt,label")
    sub("range(-7,max(5,grace+3))","range(-10,max(5,grace+3))")
    sub("i in (-7,0,grace,grace+1)","i in (-10,0,grace,grace+1)")
    sub("-7:'Fatura emitida'","-10:'Fatura emitida'")
    sub("    r=prefs78(w)\n    if op=='pay':","    guard138(w,rows,k,b)\n    r=prefs78(w)\n    if op=='pay':")
    sub("inv=pick74(invoices78(k,rows),b['invoice'])","inv=pick74(invoices78(k,rows,w),b['invoice'])")
    sub("if 'quoted' in b:insist75(b['quoted']==q['amount'] and b.get('begin')==q['begin']", "if 'quoted' in b or c['monthly']:insist75(b.get('quoted')==q.get('total138',q['amount']) and b.get('due138','')==q.get('due','') and b.get('begin')==q['begin']")
    if full:
        sub("invoices=invoices78(k,rows),status=status","invoices=invoices78(k,rows,w),status=status")
        sub("issue78(view,c,shift78(now,7))","issue78(view,c,shift78(now,10))")
        s=s.replace('antecipação de sete dias do motor','antecipação de dez dias do motor')
        sub("q=quote78(c['amount'],c['next'],day)","q=cycle138(c,c['next'],day)")
        sub("value82(z['amount'])+' em '+date82(z['begin'])+'. Mensalidade de '+value82(z['full'])+' em '+date82(z['end'])+'.'",
            """(value82(z['total138'])+' em '+date82(z['due'])+' (inclui '+value82(z['amount'])+' do período acima). Próxima mensalidade de '+value82(z['full'])+' em '+date82(z['through'])+'.' if 'total138' in z else value82(z['amount'])+' em '+date82(z['begin'])+'. Mensalidade de '+value82(z['full'])+' em '+date82(z['end'])+'.')""")
    return s

def patch138(base,pic):
    s=historic['patch137'](base,pic)
    s=rules138(s)
    marker='    ui137(globals())\n'
    assert s.count(marker)==1
    add=inspect.getsource(engine138)+'\n'+inspect.getsource(ui138)+'\nengine138(globals())\nui138(globals())\n'
    return s.replace(marker,marker+textwrap.indent(add,'    '))

def check138(g):
    from copy import deepcopy
    assert g['ENV56']=='dev' and not g['PROD56']
    assert 'function review137' in g['PAGE75'] and 'composition138' in g['PAGE80'] and 'composition138' not in g['PAGE76']
    roll=g['roll78'];invs=g['invoices78'];info=g['info137'];guard=g['guard138']
    a=dict(admin=False,buyer80='demo');k='demo'
    def new():
        w=g['fresh75']();w['day']=15
        for p,n in [('crm',10000),('whatsapp',20000),('social',49900),('performance',19000),('sites',10001)]:
            w['contracts'].append(dict(id=p,p=p,name=p,ref=p,next='2027-01-15',count=0,state='active',amount=n,monthly=p!='sites',parts=3))
        return w
    w=new()
    roll(w,'2027-01-04')
    assert not w['bills']
    assert not info(a,'other','shop',[],w,{},'2027-01-04')
    assert not info(dict(a,admin=True),k,'shop',[],w,{},'2027-01-04')
    plan=info(a,k,'shop',[],w,{},'2027-01-04')['timeline137']
    assert len(plan)==2 and plan[0]['amount']==98900 and plan[0]['issue']=='2027-01-05'
    assert not any(z.get('can') for z in plan)
    roll(w,'2027-01-05');assert not roll(w,'2027-01-05')
    rows=w['bills'];inv,other=invs(k,rows,w)
    assert inv['total']==98900 and inv['monthly138'] and len(inv['ids'])==4 and other['total']==3334 and not other['monthly138']
    assert inv['id']!=invs('other',rows,w)[0]['id'] and inv['revision']==invs(k,rows[::-1],w)[0]['revision']
    assert len([n for n in w['r78']['notices'] if n['kind']=='emitida' and n['amount']==98900])==1
    guard(w,rows,k,dict(op='pay',ids=inv['ids']))
    for b in [dict(op='advance'),dict(op='pay',ids=inv['ids'][:1]),dict(op='pay',ids=inv['ids']+other['ids'])]:
        try:guard(w,rows,k,b)
        except g['Err74']:continue
        raise AssertionError('seleção')
    rows[0]['processing']=True
    assert not invs(k,rows,w)[0]['can138']
    assert not info(a,k,'shop',rows,w,{},'2027-01-05')['timeline137'][0]['can']
    rows[0].pop('processing')
    w['day']=20;roll(w,'2027-02-10')
    assert rows[0]['due']=='2027-01-15' and w['contracts'][0]['next']=='2027-03-20'
    assert rows[5]['due']=='2027-02-20' and rows[5]['amount']==10000+g['quote78'](10000,'2027-02-15',20)['amount']
    assert [z['due'] for z in rows if z['p']=='sites']==['2027-01-15','2027-02-15']
    for due,cut in [('2028-03-01','2028-02-20'),('2027-01-01','2026-12-22'),('2027-03-01','2027-02-19')]:
        w=new();w['day']=1
        for c in w['contracts']:c['next']=due
        roll(w,g['shift78'](cut,-1));assert not w['bills']
        roll(w,cut);assert len(w['bills'])==5 and all(z['issuedAt']==cut for z in w['bills'])
    w=new();g['prefs78'](w)['pix']=True;roll(w,'2027-01-05')
    assert not w['receipts'] and not invs(k,w['bills'],w)[0]['can138']
    other=deepcopy(w);other['bills'][0]['dispute']=True
    roll(other,'2027-01-15');assert not other['receipts']
    roll(w,'2027-01-15');roll(w,'2027-01-15')
    assert len(w['receipts'])==1 and len(w['receipts'][0]['items'])==4 and w['receipts'][0]['total']==93955
    assert w['bills'][4]['state']=='open'
    w=new();w['contracts'][0]['state']='cancelled';w['contracts'][1]['pixEligible']=False
    g['prefs78'](w)['pix']=True;roll(w,'2027-01-15')
    assert not w['receipts'] and invs(k,w['bills'],w)[0]['total']==88900
    assert not any(z.get('automatic') for z in w['bills'])
    print('CHECK D-10, quatro produtos, avulsos, troca de dia, Pix, idempotencia e isolamento OK')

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
        mode=sys.argv[1]
        if mode=='audit':
            historic['audit137']()
        elif mode=='inventory':
            from contextlib import closing
            g=runpy.run_path(str(historic['trusted137'](Path('/opt/imagine-conta21/api.py'))))
            assert not g['PROD56'] and g['ENV56']=='dev'
            with closing(g['con74']()) as db:
                db.execute('pragma query_only=on')
                db.execute('begin')
                for k, in db.execute('select k from central75'):
                    w=g['load75'](db,k)[1]
                    who='main' if k==g['owner74']() else 'lab' if k==g['LAB75'] else 'shop'
                    dt=g['day74']()
                    count=len(w['bills'])
                    if 'cycle138' in g:g['roll78'](w,dt)
                    print('DEV',who,w['day'],[c['p'] for c in w['contracts'] if c['state']=='active' and c['monthly']],
                          'new',len(w['bills'])-count,'open',sum(z['state']=='open' for z in w['bills']))
        else:a['deploy'](mode,138,prior135,patch138,check138)
        print('R138',mode,'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        if isinstance(e,ValueError) and str(e).startswith(('Âncora ','Interface ')):print(str(e)[:75])
        sys.exit(1)

