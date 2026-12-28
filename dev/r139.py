"""Imagine Dev. Fatura mensal via Pix Sandbox e extrato por serviço.
Apenas para a versão de homologação R138. Nenhuma credencial no Portal.
"""
from pathlib import Path
import hashlib,inspect,os,runpy,sys,textwrap,traceback,json,re,datetime

def engine139(g):
    import re,threading,time,copy,json
    from contextlib import closing
    assert g['ENV56']=='dev' and not g['PROD56']
    day,shift,stamp,need=g['date76'],g['shift78'],g['stamp75'],g['insist75']
    plans,original,oldguard=g['info137'],g['invoices78'],g['guard138']
    def terms139(r):
        q=r['offer_snapshot']
        floor=q['minimum_management_fee_per_channel_cents']
        channels=q['media_by_channel_cents']
        if not (r['product']==q['product']=='performance' and r['payment']=='approved' and
                r['payment_source']=='asaas_sandbox' and r.get('payment_hold') in (False,0,'f') and
                q['currency']=='BRL' and q['media_paid_directly_to_platforms'] is True and
                q['management_fee_basis_points']==2000 and type(floor)==int and floor in (17000,19000)
                and q['pricing_policy'].startswith('performance-postpaid-') and
                type(channels)==dict and 1<=len(channels)<=20 and type(r['charges'])==list):
            raise ValueError('contrato')
        first,=[x for x in r['charges'] if x['charge_key']=='initial']
        if first['provider_status'] not in ('RECEIVED','CONFIRMED') or first['amount_cents']!=q['activation_total_cents']:
            raise ValueError('entrada')
        return dict(floor=floor,count=len(channels))
    def fees139(r,today):
        meter=terms139(r)
        q=r['offer_snapshot']
        latest={};accepted=[]
        for item in r['performance_reports']:
            calc=item.get('report') or item.get('calculation')
            period=calc['period'];v=item['version']
            if not re.fullmatch('[0-9]{4}-(0[1-9]|1[0-2])',period) or type(v)!=int or v<1:raise ValueError('competência')
            if period in latest and latest[period]['version']==v:raise ValueError('revisão')
            if period not in latest or latest[period]['version']<v:latest[period]=item
        for period,item in sorted(latest.items()):
            if item.get('decision')!='acknowledged' or period>=today[:7]:continue
            when=day(item.get('decided_at'))
            if not when or when>today or when[:7]<=period:continue
            if any(x['charge_key']=='performance-'+period for x in r['charges']):continue
            z=item.get('report') or item.get('calculation')
            if not (z.get('policy_version')==q['pricing_policy'] and z['currency']=='BRL' and z.get('evidence_ref')
                    and z['status']=='postpaid_requires_review' and z['activation_paid_cents']==q['activation_total_cents']
                    and set(z['channels'])==set(q['media_by_channel_cents'])):continue
            total=0
            for row in z['channels'].values():
                n=row['actual_cents']
                if type(n)!=int or not 0<=n<=100000000:break
                value=max(meter['floor'],(n+2)//5)
                if row.get('management_fee_cents')!=value:break
                total+=value
            else:
                if total==z['actual_management_fee_cents']:
                    accepted.append(dict(id=stamp(r['id'],'gestao',period),amount=total,period=period,when=when,version=item['version']))
        return meter,accepted
    def rows139(remote,w):
        variable=w.get('perf139',[])
        keys={z['id'] for z in variable}
        return [z for z in remote if not (z['id'] in keys and z['state']=='review')]+w['bills']+variable
    def import139(w,r,today):
        meter,fees=fees139(r,today)
        w['meter139']=meter
        if any(c['p']=='performance' and c.get('monthly') and c['state'] in ('active','requested') for c in w['contracts']):fees=[]
        old={x['id']:x for x in w.get('perf139',[])}
        active={f['id']:f for f in fees}
        for uid,z in old.items():
            if z['state']!='open':continue
            f=active.get(uid,{})
            if f.get('amount')!=z['amount'] or f.get('version')!=z['version139']:
                z.update(conflict=True,eligible=False,reason='Apuração alterada. Confira a origem.')
        for f in fees:
            if f['id'] in old:continue
            due=g['due78'](shift(f['when'],9),w['day'])
            while due<today or due in w.get('asaas139',{}) or any(z['due']==due and z['state']!='open'
                     and g['key138'](z,w)=='monthly' for z in w['bills']):
                due=g['month78'](due,1,w['day'])
            if shift(due,-10)>today:continue
            z=g['line75'](f['id'],'performance','Gestão Performance · '+f['period'][5:]+'/'+f['period'][:4],
                f['amount'],due,'open','Performance',True,contract=stamp('gestao139',r['id']),kind='base',
                monthly138=True,issuedAt=today,period=f['period'],version139=f['version'])
            w.setdefault('perf139',[]).append(z)
            g['trace75'](w,'Fatura emitida',z['id'],note=z['name']+' · '+due)
        w['next139']=[f for f in fees if f['id'] not in {x['id'] for x in w.get('perf139',[])}]
    def managed(k):
        return k!=g['LAB75'] and bool(k==g['owner74']() or re.fullmatch('[a-f0-9]{32}',k or ''))
    def invoice(k,rows,w=None):
        result=original(k,rows,w)
        for inv in result:
            if not inv['monthly138'] or not managed(k):continue
            if any(z.get('automatic') and z['id'] in inv['ids'] for z in rows):continue
            job=(w or {}).get('asaas139',{}).get(inv['due'],{})
            state=job.get('state','queued')
            if job and job['rev']!=inv['revision']:state='review'
            inv['sandbox139']=state
            inv['can138']=bool(inv['can138'] and state=='PENDING' and job.get('url'))
        return result
    def guard(w,rows,k,b):
        oldguard(w,rows,k,b)
        if not managed(k):return
        ids=b.get('ids',[]) if b['op']=='pay' else [b.get('id')]
        if b['op'] in ('pay','event78','deal78','negotiate78','renegotiate78','void','refund','refund78','reverse','discount78'):
            need(not any(x['id'] in ids and g['key138'](x,w)=='monthly' for x in rows),
                 'A mensalidade é conciliada pelo Asaas Sandbox. Confira a fatura.',409)
            need(not any(j.get('receipt') and j['receipt'] in ids for j in w.get('asaas139',{}).values()),'Consulte o Asaas Sandbox.',409)
    def reserve139(k,w,today,now):
        if not managed(k) or w.get('r78',{}).get('outage'):return
        queue=w.get('asaas139',{})
        rows=rows139([],w)
        for inv in original(k,rows,w):
            due=inv['due']
            if not inv['monthly138'] or shift(due,-10)>today:continue
            j=queue.get(due)
            if not j:
                if due<today:continue
                if not inv['can138'] or not 500<=inv['total']<=2000000:continue
                if any(c.get('sync78') and any(z['contract']==c['id'] and z['id'] in inv['ids'] for z in rows) for c in w['contracts']):continue
                if any(z['state']=='paid' and z.get('due')==due and g['key138'](z,w)=='monthly' for z in rows):continue
                j=dict(id=stamp('mensal139',k,due),value=inv['total'],due=due,rev=inv['revision'],state='queued',tries=0)
                w.setdefault('asaas139',{})[due]=j
            if j['rev']!=inv['revision'] or not inv['can138']:
                j.update(state='review',url='');continue
            if j['state'] in ('review','RECEIVED') or j.get('after',0)>now:continue
            j['tries']+=1
            j['after']=now+max(90,min(3600,30*2**min(7,j['tries'])))
            return dict(id=j['id'],value=j['value'],tenant=k,due=due,payment=j.get('payment'),
                        op='sync' if j.get('payment') or due<today else 'issue')
    def reconcile139(w,req,res,today,now):
        due=req['due'];k=req['tenant']
        j=w['asaas139'][due]
        if j['state'] in ('RECEIVED','review') or j['id']!=req['id']:return
        if not res.get('ok'):
            j.update(state='retry',url='');return
        rows=rows139([],w)
        inv=next((x for x in original(k,rows,w) if x['monthly138'] and x['due']==due),{})
        pid=res.get('payment','')
        if not (inv.get('can138') and inv['revision']==j['rev'] and inv['total']==j['value'] and
            res.get('id')==j['id'] and res.get('ref')=='imagine80-pix-'+j['id'] and
            re.fullmatch('pay_[a-zA-Z0-9_]{6,64}',pid or '') and j.get('payment',pid)==pid and
            res.get('value')==j['value'] and res.get('due')==due and res.get('status') in ('PENDING','OVERDUE','RECEIVED')):
            j.update(state='review',url='');return
        url=res.get('url') or ''
        if not re.fullmatch(r'https://(?:www\.)?sandbox\.asaas\.com/i/[A-Za-z0-9_-]+',url):url=''
        j.update(payment=pid,state=res['status'],url=url if res['status']=='PENDING' else '',after=now+180,tries=0)
        if j['state']!='RECEIVED':return
        items=[x for x in rows if x['id'] in inv['ids']]
        rec=dict(id=g['key74'](),at=g['now48'](),items=[g['detail75'](x) for x in items],total=j['value'])
        g['clear78'](w,items,today,'Pix · Asaas Sandbox',rec)
        j['receipt']=rec['id']
        w['receipts'].append(rec)
        g['trace75'](w,'Pix recebido no Sandbox',rec['id'])

    def collect139(k,w,r,today,now):
        if r is not None:import139(w,r,today)
        return reserve139(k,w,today,now)
    def ownerDetail139():
        oid,owner=g['ownerOrder75']()
        if not oid:return
        if not re.fullmatch('TEST-[a-fA-F0-9]{8,64}',oid):raise ValueError('pedido')
        r=g['rpc49']('detail',dict(id=oid,owner=owner))
        if r.get('id')!=oid:raise ValueError('vínculo')
        return r
    def run139(k):
        main=k==g['owner74']()
        r=ownerDetail139() if main else None
        today=g['day74']()
        with g['transaction80']() as db:
            v,w=g['load75'](db,k)
            before=stamp(w)
            if not main:
                orders=[json.loads(z[0])['q'] for z in db.execute("select data from sales80 join buyers80 using(k) where k=? and state='paid'",(k,))]
                if not orders:return
                count=sum(1 for q in orders for x in q['items'] if x['p']=='performance' and x['kind']=='setup')
                if count:w['meter139']=dict(count=count,floor=0)
            if not r and w.get('perf139'):return
            g['roll78'](w,today)
            req=collect139(k,w,r,today,int(time.time()))
            if stamp(w)!=before:g['store75'](db,k,v,w)
        if not req:return
        try:res=g['gateway80'](req)
        except Exception:res={}
        with g['transaction80']() as db:
            v,w=g['load75'](db,k)
            reconcile139(w,req,res,g['day74'](),int(time.time()))
            g['store75'](db,k,v,w)
    lock=threading.Lock()
    def tick139():
        if g['PROD56'] or g['ENV56']!='dev' or not lock.acquire(False):return
        def loop():
            try:
                with closing(g['con74']()) as d:
                    keys={x[0] for x in d.execute("select distinct k from sales80 join buyers80 using(k) where state='paid'")}
                keys.add(g['owner74']())
                for k in sorted(keys):
                    try:run139(k)
                    except Exception as exc:print('Financeiro139 · conferência',type(exc).__name__,flush=True)
            finally:lock.release()
        threading.Thread(target=loop,daemon=True).start()
    def forecast139(w,f,today):
        due=g['due78'](shift(f['when'],9),w['day'])
        while due<today or due in w.get('asaas139',{}):due=g['month78'](due,1,w['day'])
        return due
    def info139(a,k,mode,rows,w,sw,today):
        out=plans(a,k,mode,rows,w,sw,today)
        if not out:return {}
        timeline=out['timeline137']
        invs={v['id']:v for v in invoice(k,rows,w)}
        links={}
        for x in timeline:
            if x['kind']=='bill' and x.get('monthly138') and managed(k) and not x.get('auto'):
                inv=invs[x['invoice138']]
                x.update(can=inv['can138'],state139=inv['sandbox139'])
                if x['can']:links[inv['id']]=w['asaas139'][x['due']]['url']
        for f in w.get('next139',[]):
            due=forecast139(w,f,today)
            group=next((z for z in timeline if z.get('monthly138') and z['kind']=='auto' and z['due']==due),None)
            if group is None:
                group=dict(kind='auto',amount=0,p='',name='Mensalidade única',items138=[],issue=shift(due,-10),due=due,monthly138=True,auto=False)
                timeline.append(group)
            group['amount']+=f['amount']
            group['items138'].append(dict(p='performance',name='Gestão Performance · '+f['period'],amount=f['amount']))
        timeline.sort(key=lambda z:(z['kind']!='bill',z['due'] or 'z',not z.get('monthly138',False)))
        fixed=[];later=[]
        for c in w['contracts']:
            if c.get('state')!='active' or not c.get('monthly') or not g['price75'](c['amount']):continue
            start=day(c.get('start')) or day(c.get('freeUntil'))
            due=day(c.get('next'))
            if due:due=g['cycle138'](c,due,w['day'])['due']
            due=min((x['due'] for x in rows if x['state']=='open' and x.get('contract')==c['id'] and x.get('due') and g['key138'](x,w)=='monthly'),default=due)
            (later if start and start>today and not c.get('count') else fixed).append(
                dict(p=c['p'],name=c['name'],amount=c['amount'],type='fixed',due=due,start=start))
        for x in timeline:
            if x['kind'] in ('renew','cycle'):
                fixed.append(dict(p=x['p'],name=x['name'],amount=x['amount'],type='manual',due=x['due']))
        out.update(summary139=dict(fixed=fixed,later=later,meter=w.get('meter139'),total=sum(x['amount'] for x in fixed),
                 manual=sum(x['amount'] for x in fixed if x['type']=='manual')),links139=links)
        return out
    g.update(rows139=rows139,info137=info139,guard138=guard,invoices78=invoice,
             import139=import139,fees139=fees139,collect139=collect139,reserve139=reserve139,
             reconcile139=reconcile139,tick139=tick139,run139=run139,ownerDetail139=ownerDetail139)

def patch139(base,pic):
    s=base
    def sub(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError('Âncora '+a[:44]+' ('+str(s.count(a))+')')
        s=s.replace(a,b)
    sub("rows=remote+w['bills']","rows=rows139(remote,w)")
    sub("rows+=w['bills']","rows=rows139(rows,w)")
    sub("try:recur75();sync78()","try:recur75();tick139();sync78()")
    # O vínculo financeiro perde os campos específicos ao normalizar os lançamentos.
    start=s.index('def native75(')
    end=s.index('def public75(',start)
    part=s[start:end]
    anchor='rows.append(line75('
    if part.count(anchor)!=1:raise ValueError('Âncora native75')
    line=next(x for x in part.splitlines() if anchor in x)
    sub(line,line+"\n"+line[:line.index(anchor)]+"if z.get('cycle137'):rows[-1]['cycle137']=z['cycle137']")
    # Bloquear a baixa simulada de carteiras que passam pelo PSP, sem tocar no laboratório.
    sub("if not auto138(w,dt,items):continue","if due in w.get('asaas139',{}) or not auto138(w,dt,items):continue")
    sub('best=max(t[:2] for t in items)','best=max((t[:2] for t in items),key=lambda t:(t[1],-t[0]))')
    marker='    ui138(globals())\n'
    add=inspect.getsource(case139)+'\n'+inspect.getsource(engine139)+'\n'+inspect.getsource(ui139)+'\nengine139(globals())\nui139(globals())\n'
    sub(marker,marker+textwrap.indent(add,'    '))
    return s


def ui139(g):
    def sub(h,a,b):
        if h.count(a)!=1:raise ValueError('Interface '+a[:42]+' '+str(h.count(a)))
        return h.replace(a,b)
    css=r"""
#fin135 .cards139{display:grid;grid-template-columns:1.16fr 1fr 1fr;gap:14px}
#fin135 .cards139>div{padding:18px 22px;border:1px solid var(--line);border-radius:16px;background:white;position:relative;min-width:0}
#fin135 .cards139>div:first-child{background:linear-gradient(110deg,#fff8ea,#ffedca);border-color:#f4dcb1}
#fin135 .cards139 small,#fin135 .cost139 small{font-size:13px;line-height:1.45;color:#535962;display:block;font-weight:450}
#fin135 .cards139 span{display:block;font-size:14px;font-weight:670}
#fin135 .cards139 b{display:block;font-size:clamp(22px,2.1vw,32px);font-weight:780;letter-spacing:-.045em;line-height:1.45;font-variant-numeric:tabular-nums}
#fin135 .cards139 .text135{margin-top:5px}
#fin135 .cost139{font-variant-numeric:tabular-nums}
#fin135 .cost139 .top139{display:grid;grid-template-columns:minmax(150px,1.25fr) 1fr 1fr 1fr 72px;align-items:center;gap:12px;border-bottom:1px solid var(--line);padding:15px 0}
#fin135 .cost139 .top139>*:not(:first-child){text-align:right}
#fin135 .cost139 .top139>div{min-width:0;overflow-wrap:anywhere}
#fin135 .cost139 .top139>div b{font-size:15px;line-height:1.45}
#fin135 .cost139 .head139{color:#626772;font-size:13px;font-weight:600;padding:5px 0 10px}
#fin135 .cost139 .tot139{background:#f7f7f8;margin:0 -10px;padding:13px 10px;border:0;border-radius:10px}
#fin135 .cost139 .paid139 b{color:#21664e}
#fin135 .cost139 .caption139{display:none}
#fin135 .hint139{display:flex;gap:13px;align-items:center;font-size:14px;line-height:1.55;margin-top:14px}
#fin135 .hint139 img{width:56px;height:56px;object-fit:contain}
#fin135 .foot139 summary{cursor:pointer;padding:12px 0;color:#753e0b;font-size:14px;font-weight:650}
#fin135 .entry139{display:flex;gap:12px;justify-content:space-between;align-items:center;flex-wrap:wrap;padding:12px 0;border-top:1px solid var(--line);font-size:14px}
#fin135 .entry139 small{display:block;font-size:13px;color:#575d66;line-height:1.5}
#fin135 .entry139>div:first-child{flex:1;min-width:155px;overflow-wrap:anywhere}
#fin135 .entry139 strong{font-size:16px;white-space:nowrap}
#fin135 .matrix139 .group135{margin-bottom:12px}
@media(max-width:1080px){#fin135 .cards139>div{padding:14px}#fin135 .cost139 .top139{gap:7px}}
@media(max-width:850px){
#fin135 .cards139{grid-template-columns:1fr 1fr;gap:9px}
#fin135 .cards139>div:first-child{grid-column:1/-1}
#fin135 .cards139>div:first-child b{font-size:28px}
#fin135 .cards139>div{padding:13px}
#fin135 .cards139 b{font-size:clamp(17px,4.7vw,23px)}
#fin135 .cards139 .text135{font-size:13px;padding:0;min-height:33px}
#fin135 .cost139 .top139{grid-template-columns:repeat(3,minmax(0,1fr));gap:10px 6px;position:relative;align-items:start}
#fin135 .cost139 .top139>div:first-child{grid-column:1/-1;padding-right:63px}
#fin135 .cost139 .top139>div:nth-child(2){text-align:left}
#fin135 .cost139 .top139>div b{font-size:clamp(12px,3.6vw,15px)}
#fin135 .cost139 .top139>div:first-child b{font-size:16px}
#fin135 .cost139 .caption139{display:block;font-size:12px}
#fin135 .cost139 .top139>button{position:absolute;right:0;top:6px}
#fin135 .cost139 .head139{display:none}
#fin135 .matrix139{padding:15px}
#fin135 .hint139{align-items:start;font-size:13px}
#fin135 .hint139 img{width:42px;height:42px}
}
"""
    js=r"""
 function account139(plans,picture=''){
   const m=D.summary139,tl=D.timeline137||[],paid=sum(D.rows,'paid'),open=sum(D.rows,'open'),late=D.rows.filter(isLate),partial=!!D.warnings.length;
   const groups=new Map(),group=p=>{if(!groups.has(p))groups.set(p,{p,f:[],rows:[],later:[]});return groups.get(p)};
   for(const x of m.fixed)group(x.p).f.push(x);
   if(m.meter)group('performance');
   for(const x of m.later)group(x.p).later.push(x);
   for(const x of D.rows)if(['open','paid','review','external','forecast','refunded'].includes(x.state))group(x.p).rows.push(x);
   const variable=m.meter||null,estimate=variable?.floor*variable?.count||0;
   const pending=D.contracts.filter(c=>['pending','requested'].includes(c.state)),other=Object.entries(D.status||{}).filter(([p])=>!groups.has(p));
   const card=(label,value,desc,call)=>`<div><span>${E(label)}</span><b>${money(value)}</b><small>${E(desc)}</small>${call}</div>`;
   const active=m.total-m.manual;
   const foot=m.manual?(active?money(active)+' automáticos e '+money(m.manual)+' manuais':'Se renovar os planos manuais'):'Valor mensal dos planos vigentes';
   const cards='<div class="cards139">'+card(partial?'Mensalidades conhecidas · parcial':'Mensalidades fixas',m.total,foot+(variable?' · Gestão variável à parte':''),plans?jump('/contratar/#contratos','Meus contratos '+ic('arrow'),'text135'):jump('#plans','Planos e contratos '+ic('arrow'),'text135'))+
    card(partial?'Em aberto · parcial':'Em aberto',total(open),late.length?amt(late)+' em atraso, já incluídos':open.length?'Faturas emitidas e ainda não pagas':partial?'Há serviços em atualização':'Nenhuma fatura pendente',open.length?go('filter','Ver em aberto '+ic('arrow'),'open','text135'):jump('#bills','Ver extrato '+ic('arrow'),'text135'))+
    card(partial?'Já pago · parcial':'Já pago',total(paid),plural(paid.length,'lançamento','lançamentos')+' no histórico, sem estornos',jump('#receipts','Pagamentos '+ic('arrow'),'text135'))+'</div>';
   const cell=(caption,amount,detail='',css='')=>`<div class="${css}"><small class="caption139">${caption}</small><b>${typeof amount==='number'?money(amount):E(amount)}</b>${detail?'<small>'+E(detail)+'</small>':''}</div>`;
   const services=[...groups.values()].map(({p,f,rows,later})=>{
     const amounts=sum(rows,'paid'),unpaid=sum(rows,'open'),cost=total(f),meter=p==='performance'&&variable&&!cost;
     const history=amounts.map(x=>dateOnly(x.paidAt)).filter(Boolean).sort().pop();
     const activation=meter&&amounts.length===1&&/entrada|ativaç/i.test(amounts[0].name);
     let name=product75(p),notes=[];
     if(p==='social'&&D.social?.enabled&&f.some(x=>x.type==='manual'))name+=' · '+D.social.plan;
     if(f.length)notes=f.map(x=>(f.length>1?x.name+' · '+money(x.amount)+' · ':'')+(x.type==='manual'?'Renovação manual':'Fatura única')+(x.due?' em '+fmt(x.due):''));
     if(meter)notes.push((variable.count===1?'1 canal':variable.count+' canais')+(variable.floor?' · 20% da mídia, mínimo de '+money(variable.floor)+' por canal':' · Gestão conforme apuração'));
     if(!meter&&!f.length&&!later.length)notes.push(rows.some(z=>z.state==='review')?'Em conferência':rows.some(z=>z.state==='external')?'Aguardando confirmação':unpaid.length?'Cobrança separada':'Histórico de pagamentos');
     for(const x of later)notes.push(x.name+' · '+money(x.amount)+'/mês a partir de '+fmt(x.start));
     const approved=tl.filter(x=>x.monthly138).flatMap(x=>x.items138||[]).filter(x=>x.p==='performance');
     const k=meter?(approved.length?'Apurado':'A apurar'):'—';
     if(meter&&approved.length)notes.push(...approved.map(x=>x.name+' · '+money(x.amount)));
     const first=unpaid.map(x=>x.due).filter(Boolean).sort()[0];
     return '<div class="top139"><div><b>'+E(name)+'</b>'+notes.map(x=>'<small>'+E(x)+'</small>').join('')+'</div>'+cell('Mensal',cost||k)+cell('Já pago',total(amounts),(activation?'Entrada':'')+(activation&&history?' · ':'')+(history?(amounts.length>1?'Último em ':'')+fmt(history):''),'paid139')+cell('Em aberto',total(unpaid),first?fmt(first):'')+go('product','Extrato',p,'text135')+'</div>';
   }).join('');
   const actual=tl.filter(x=>x.monthly138&&x.items138?.some(z=>z.p==='performance')).sort((a,b)=>a.due.localeCompare(b.due))[0];
   const note=partial?'Faltam dados de alguns serviços. As somas são parciais.':actual&&variable?'A fatura de '+fmt(actual.due)+' soma '+money(actual.amount)+', incluindo '+money(total(actual.items138.filter(z=>z.p==='performance')))+' de gestão do Performance. As parcelas e ativações ficam separadas.':variable&&estimate&&m.total?'Com '+money(m.total)+' de planos fixos e o mínimo de '+money(estimate)+' de gestão, a estimativa começa em '+money(m.total+estimate)+(m.manual?' se você renovar os planos manuais.':'.')+' O valor final depende da mídia apurada.':variable?'A gestão do Performance entra após a apuração aceita. A verba de anúncios e a ativação ficam fora da mensalidade.':m.manual?'Os planos manuais só geram fatura após a confirmação.':'O valor mensal exclui parcelas, ativações e serviços com início futuro.';
   const table=services?'<div class="cost139"><div class="top139 head139"><div>Serviço e condição</div><div>Mensalidade</div><div>Já pago</div><div>Em aberto</div><div></div></div>'+services+
    '<div class="top139 tot139"><div><b>'+(partial?'Total parcial':'Total')+'</b></div>'+cell('Fixas',m.total)+cell('Já pago',total(paid),'','paid139')+cell('Em aberto',total(open))+'</div></div>'+
    '<div class="hint139">'+(picture?'<img alt="Faísca" src="'+E(picture)+'">':'')+'<div>'+E(note)+'</div></div>':empty('Nenhum serviço com valor registrado','Quando houver uma contratação, os valores aparecerão aqui.');
   const extra=other.length?'<details class="foot139"><summary>Outros vínculos sem valor confirmado ('+other.length+')</summary>'+other.map(([p,s])=>'<div class="entry139"><div><b>'+E(product75(p))+'</b><small>'+E(clean(s))+'</small></div></div>').join('')+'</details>':'';
   const matrix='<div class="matrix139">'+section('Serviços e valores',table+extra,plans?btn('day','Alterar vencimento'):jump('#products','Por produto '+ic('arrow'),'text135'))+'</div>';
   const scheduled=tl.filter(x=>x.kind!=='cycle'&&x.kind!=='renew');
   const dates=scheduled.map(x=>{
     const bill=x.kind==='bill',state=x.state139;
     const caption=bill?({queued:'Preparando Pix',retry:'Aguardando o Asaas',review:'Em conferência',PENDING:'Pix disponível',OVERDUE:'Vencida'})[state]||'Emitida':x.issue?'Emissão prevista em '+fmt(x.issue):'Previsão';
     const review=bill&&x.can&&!partial?jump('#pagar-'+x.invoice138+'-'+x.rev138,'Revisar e pagar','accent135'):'';
     const lines=x.monthly138&&x.items138?.length?'<details class="foot139"><summary>Ver composição</summary>'+x.items138.map(z=>'<div class="entry139"><div>'+E(z.name)+'</div><b>'+money(z.amount)+'</b></div>').join('')+'</details>':'';
     return '<div class="entry139"><div><b>'+E(x.name)+'</b><small>'+E(caption)+(x.due?' · Vencimento em '+fmt(x.due):'')+'</small></div><strong>'+money(x.amount)+'</strong>'+review+'</div>'+lines;
   }).join('');
   const agenda=dates?section('Faturas e previsões',dates,'','Parcelas e ativações seguem as datas combinadas.'):'';
   const notices=D.collections?.blocked||D.collections?.notices?.length?jump('#collections','Consultar avisos e acesso','text135'):'';
   if(!plans)return cards+notices+(pending.length?jump('#plans','Ver propostas e solicitações ('+pending.length+')','text135'):'')+(open.length?agenda:'')+matrix+(!open.length?agenda:'');
   const common=`<p>As mensalidades automáticas vencem no dia ${E(D.day)}. A emissão ocorre dez dias antes. Entradas, parcelas e renovações manuais seguem as datas de cada contrato.</p>`;
   const wrap=document.createElement('div');wrap.innerHTML=contracts75();
   const social=wrap.querySelector('[data-a=cancel]')?.closest('article'),proposal=[...wrap.querySelectorAll('article')].find(x=>x.querySelector('h2')?.textContent==='Propostas e recorrências');
   if(social){
     const p=social.querySelector('p');if(p)p.textContent='A renovação depende da sua confirmação.';
     const b=social.querySelector('[data-a=renew]');if(b)b.textContent='Revisar renovação do Social';
   }
   if(proposal){proposal.querySelector('p')?.remove();proposal.querySelector('[data-a=day]')?.remove();proposal.querySelector('h2').textContent='Contratos e propostas'}
   return cards+matrix+agenda+section('Como funciona o vencimento',common)+
     '<div class="native135">'+(social?.outerHTML||'')+(D.contracts.length&&proposal?proposal.outerHTML:'')+'</div>';
 }
"""

    h=g['PAGE75']
    h=h.replace('</style>',css+'</style>',1)
    h=sub(h,' function home(){',js+' function home(){')
    h=sub(h,"   let warn='';","""   if(D.summary139)return account139(false,head.match(/<img src="([^"]+)"/)?.[1]||'');
   let warn='';""")
    h=sub(h,"   const plans=tab==='plans';","   const plans=tab==='plans';\n   if(plans&&D.summary139)return account139(true);")
    h=sub(h,'Revise propostas, ciclos de cobrança e documentos de aceite.','Confira os serviços, as condições de renovação e os pagamentos da empresa.')
    h=sub(h,"  return ask75({op:'pay',ids:items.map",r"""  if(inv.sandbox139){
    const url=D.links139?.[inv.id];
    if(!/^https:\/\/(?:www\.)?sandbox\.asaas\.com\/i\/[A-Za-z0-9_-]+$/.test(url||''))return toast75('Aguarde a atualização do Pix.');
    return modal75('Revisar fatura',items.map(x=>item(x.name,fmt(x.due),money(x.amount))).join('')+item('Total','Pix de homologação',money(total(items)))+'<p>Confira o valor e o vencimento no Asaas Sandbox. O Portal atualiza o status após a confirmação do emissor.</p><a class="btn main" target="_blank" rel="noopener noreferrer" href="'+E(url)+'">Abrir Pix de teste</a>');
  }
  return ask75({op:'pay',ids:items.map""")
    g['PAGE75']=h
    h=g['PAGE80']
    h=sub(h,' const main=first||rows[0]||soon;',""" const m=f.summary139;
 if(!rows.length&&m?.manual&&list.every(x=>['renew','cycle'].includes(x.kind))){
   const details=m.fixed.map(x=>esc(x.p==='agents'?'Agentes de IA':x.name)+' · '+esc(cash(x.amount))+(x.due?' em '+esc(br(x.due)):'')).join('<br>');
   return '<section class="up137" aria-label="Próximos pagamentos"><div class="line137"><div><small>Se renovar os planos</small><strong>'+esc(cash(m.total))+'</strong></div><div><b>Renovação manual</b><p>'+details+(m.meter?'<br>Performance · Gestão variável à parte':'')+(f.warnings?.length?'<br>Consulta parcial':'')+'</p></div>'+link('plans','Ver serviços',true)+'</div></section>';
 }
 const main=first||rows[0]||soon;""")
    g['PAGE80']=h


def case139(g,k,today,due):
    """Dados inventados, isolados do cadastro e do razão de clientes."""
    period=g['month78'](today,-1,1)[:7]
    q=dict(product='performance',minimum_management_fee_per_channel_cents=19000,management_fee_basis_points=2000,
        currency='BRL',pricing_policy='performance-postpaid-example',media_paid_directly_to_platforms=True,
        media_by_channel_cents=dict(meta_ads=130000),activation_total_cents=49000)
    report=dict(status='postpaid_requires_review',actual_management_fee_cents=30000,activation_paid_cents=49000,
        evidence_ref='SIM-EXAMPLE',period=period,policy_version=q['pricing_policy'],currency='BRL',
        channels=dict(meta_ads=dict(actual_cents=150000,management_fee_cents=30000)))
    r=dict(id='TEST-00000000',product='performance',payment='approved',payment_source='asaas_sandbox',payment_hold=False,
          offer_snapshot=q,charges=[dict(charge_key='initial',provider_status='RECEIVED',amount_cents=49000)],
          performance_reports=[dict(decision='acknowledged',report=report,version=1,decided_at=today)])
    w=g['fresh75']();w['day']=int(due[-2:])
    for p,n in [('crm',10000),('whatsapp',20000),('social',49900),('sites',10001)]:
        w['contracts'].append(dict(id=p,p=p,name=p,ref=p,next=due,count=0,state='active',amount=n,monthly=p!='sites',parts=3))
    return w,r

def check139(g):
    import copy
    assert not g['PROD56'] and g['ENV56']=='dev' and 'account139' in g['PAGE75']
    k='c'*32;dt='2027-01-05';due='2027-01-15';a=dict(admin=False,buyer80=k)
    w,r=g['case139'](g,k,dt,due)
    fees=g['fees139'];reserve=g['reserve139'];reconcile=g['reconcile139']
    assert not reserve(k,w,'2027-01-04',1)
    assert not fees(dict(r,charges=r['charges']+[dict(charge_key='performance-2026-12')]),dt)[1]
    for status in ('pending','disputed'):
        assert not fees(dict(r,performance_reports=r['performance_reports']+[dict(r['performance_reports'][0],version=2,decision=status)]),dt)[1]
    changed=copy.deepcopy(r);changed['performance_reports'][0]['report']['actual_management_fee_cents']+=1
    assert not fees(changed,dt)[1]
    g['roll78'](w,dt)
    req=g['collect139'](k,w,r,dt,1)
    assert req and req['value']==109900 and req['op']=='issue' and req['due']==due
    assert len(w['perf139'])==1 and not g['collect139'](k,w,r,dt,2)
    rows=g['rows139']([],w)
    inv,other=g['invoices78'](k,rows,w)
    assert inv['monthly138'] and len(inv['ids'])==4 and not inv['can138'] and other['total']==3334
    try:g['guard138'](w,rows,k,dict(op='pay',ids=inv['ids']))
    except g['Err74']:pass
    else:raise AssertionError('baixa manual')
    reconcile(w,req,{},dt,3)
    assert reserve(k,w,dt,200)==req
    res=dict(ok=True,id=req['id'],ref='imagine80-pix-'+req['id'],due=due,payment='pay_'+'z'*12,status='PENDING',value=req['value'],url='https://sandbox.asaas.com/i/test')
    for bad in (dict(value=100),dict(ref='wrong'),dict(due='2027-02-15'),dict(payment='bad')):
        test=copy.deepcopy(w);reconcile(test,req,dict(res,**bad),dt,201)
        assert test['asaas139'][due]['state']=='review' and not test['receipts']
    reconcile(w,req,res,dt,201)
    info=g['info137'](a,k,'shop',rows,w,{},dt)
    assert info['summary139']['total']==79900 and info['links139'][inv['id']]==res['url']
    assert not g['info137'](a,'d'*32,'shop',rows,w,{},dt)
    assert not g['info137'](dict(a,admin=True),k,'shop',rows,w,{},dt)
    req=reserve(k,w,dt,500);assert req['op']=='sync'
    for _ in range(2):reconcile(w,req,dict(res,status='RECEIVED'),dt,501)
    assert len(w['receipts'])==1 and w['receipts'][0]['total']==109900 and len(w['receipts'][0]['items'])==4
    assert not reserve(k,w,dt,1000)
    print('CHECK D-10, composicao, aceite, bloqueios, repeticao e recibo OK')

def audit139(g):
    from contextlib import closing
    k=g['owner74']()
    rows=[]
    with closing(g['con74']()) as d:
        d.execute('attach database ? as agentes',((g['DB'].parent/'agentes25.sqlite').as_uri()+'?mode=ro',))
        d.execute('pragma query_only=on')
        d.execute('begin')
        w=g['load75'](d,k)[1]
        sw=g['read74'](d,k)[1]
        g['native75'](d,sw,rows,{})
        rows=g['rows139'](rows,w)
        other=[g['load75'](d,x[0])[1] for x in d.execute("select distinct k from sales80 join buyers80 using(k) where state='paid'")]
        print('CHECK empresas separadas',len(other),'reservas',[len(z.get('asaas139',{})) for z in other])
    info=g['info137'](dict(admin=False),k,'main',rows,w,sw,g['day74']())['summary139']
    print('CHECK titular',[(x['p'],x['amount'],x['due']) for x in info['fixed']],info['total'],info['meter'])
    print('CHECK apuracao',g['fees139'](g['ownerDetail139'](),g['day74']())[0])
    for url in ('/financeiro/','/contratar/'):
        status,_,html=runpy.run_path('r124.py')['setup124']()[1][3]('portal',url)
        assert status==200 and b'summary139' in html
    print('CHECK rotas do Portal OK')

def proof139(g):
    # Referência fixa e data persistida para que repetir a prova não emita de novo.
    p=Path.cwd()/'proof139.date'
    if not p.exists():
        with p.open('x') as dest:dest.write(g['day74']())
    today=historic['trusted137'](p).read_text()
    assert today==g['day74']()
    due=g['shift78'](today,10)
    assert int(due[-2:])<=28
    k=g['stamp75']('R139','demo-unica-sandbox')
    assert k!=g['owner74']()
    w,r=case139(g,k,today,due)
    g['roll78'](w,today)
    req=g['collect139'](k,w,r,today,1)
    assert req['value']==109900 and req['op']=='issue' and len(w['perf139'])==1
    for i in (1,400):
        if i>1:
            req=g['reserve139'](k,w,today,i)
            assert req['op']=='sync' and req['payment']==pid
        result=g['gateway80'](req)
        if not result.get('ok'):
            print('REVER resposta do emissor',sorted(result.keys())[:4]);raise ValueError('gateway')
        g['reconcile139'](w,req,result,today,i+1)
        job=w['asaas139'][due]
        assert job['state']=='PENDING' and job.get('url')
        pid=job['payment']
        print('CHECK Sandbox',req['op'],job['state'],job['value'],job['due'],'URL OK')
    print('CHECK mesma referencia e mesmo Pix. Sem baixa.')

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
        mode=sys.argv[1]
        if mode in ('audit','proof','run'):
            g=runpy.run_path(str(historic['trusted137'](Path('/opt/imagine-conta21/api.py'))))
            assert not g['PROD56'] and g['ENV56']=='dev' and 'tick139' in g
            if mode=='proof':proof139(g)
            else:
                if mode=='run':g['run139'](g['owner74']())
                audit139(g)
        else:a['deploy'](mode,139,prior138,patch139,check139)
        print('R139',mode,'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        if isinstance(e,ValueError) and str(e).startswith(('Âncora ','Interface ')):print(str(e)[:75])
        sys.exit(1)
