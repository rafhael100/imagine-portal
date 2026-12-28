"""Dev | Extrato e agenda do titular. Não altera contratos, autenticação, valores persistidos ou pagamentos."""
from pathlib import Path
import hashlib,runpy,os,sys,traceback,inspect,textwrap,re,json,datetime

def model137(g,proof):
    assert g['ENV56']=='dev' and not g['PROD56']
    day=g['date76']
    def info137(a,k,mode,rows,w,sw,today):
        allowed=(a.get('admin') is False and ((mode=='main' and k==g['owner74']() and not a.get('buyer80')) or
                     (mode=='shop' and k and k==a.get('buyer80'))))
        if not allowed:return {}
        bills=[];upcoming=[]
        for x in rows:
            state=x['state']
            if state not in ('open','forecast') or not g['price75'](x['amount']):continue
            bill=state=='open'
            auto=bool(x.get('automatic'))
            can=bool(bill and x.get('eligible') and not auto and not g['blocked78'](x,today) and not x.get('conflict'))
            (bills if bill else upcoming).append(dict(kind='bill' if bill else 'forecast',p=x['p'],name=x['name'],amount=x['amount'],
                  due=day(x.get('due')),auto=auto,can=can))
        for c in w['contracts']:
            due=day(c.get('next'))
            if c.get('state')!='active' or not due or due<=today or not g['price75'](c.get('amount')):continue
            if any(z.get('contract')==c['id'] and z.get('due')==due and z.get('kind','base')=='base' for z in rows):continue
            if c.get('monthly'):
                amount=g['quote78'](c['amount'],due,w['day'])['amount']
            else:
                parts=c.get('parts',1)
                if not 0<=c.get('count',0)<parts:continue
                amount=c['amount']//parts+int(c.get('count',0)<c['amount']%parts)
            issue=g['shift78'](due,-7)
            if issue<=today:continue
            upcoming.append(dict(kind='auto',p=c['p'],due=due,issue=issue,amount=amount,name=c['name'],
                    auto=bool(c.get('monthly') and c.get('pixEligible',True) and w.get('r78',{}).get('pix'))))
        if mode=='main' and sw.get('enabled') and day(sw.get('end')) and not any(x.get('source')=='social' and x.get('state')=='open' for x in sw.get('items',[])):
            price=g['socialPrice118'](sw)
            if g['price75'](price):
                end=day(sw['end'])
                upcoming.append(dict(kind='renew',p='social',name='Social · '+sw['plan'],amount=price,due=end,last=g['shift78'](end,-1)))
        if mode=='main' and not any(z['p']=='agents' for z in bills+upcoming):
            for r in rows:
                nxt=day(r.get('cycle137'))
                if r['p']=='agents' and r.get('state')=='paid' and nxt and nxt>=today and g['price75'](r['amount']):
                    upcoming.append(dict(kind='cycle',name=r['name'],p='agents',amount=r['amount'],due=nxt))
        payable=[z for z in bills if z['can']]
        if payable:
            early=min(x['due'] or 'z' for x in payable)
            group=[x for x in payable if (x['due'] or 'z')==early]
            if len(group)>60 or (any(x['p']=='social' for x in group) and any(x['p']=='social' and x not in group for x in bills)):
                for z in bills:z['can']=False
        order=lambda z:z['due'] or 'z'
        return dict(timeline137=sorted(bills,key=order)+sorted(upcoming,key=order))
    def bill137(b,o=None):
        fields=g['fields76'](b)
        if not fields['paidAt'] and b.get('state')=='paid' and b.get('event') in ('paid','sandbox') and b.get('receipt'):
            fields['paidAt']=day(b.get('stamp'))
        if o and o.get('status')=='approved' and b.get('state')=='paid' and b.get('cents')==o.get('monthly') and 0<b.get('cycle',0)<12:
            fields['cycle137']=day(b.get('next'))
        return fields
    def row137(x,k):
        z=g['public75'](x)
        z.pop('cycle137',None)
        if x['state'] in ('paid','refunded'):
            date=day(x.get('paidAt'))
            if x['p'] in ('agents','performance') and x.get('source')=='Asaas Sandbox' and k==g['owner74']():
                index=g['stamp75']('payment137',k,x['p'],x['id'],x['amount'])
                date=day(proof.get(index)) or date
            if date:z['paidAt']=date
        return z
    g.update(info137=info137,bill137=bill137,row137=row137)

def ui137(g):
    css=':is(.portal90,#fin135) .up137{color:#222731;background:#fff;border:1px solid #e1e5eb;border-radius:17px;padding:19px 24px;margin:0 0 22px;box-shadow:0 3px 10px #1d242e03;overflow-wrap:anywhere}\n#fin135 .up137{margin-top:15px}\n.up137 .line137{display:grid;grid-template-columns:minmax(150px,auto) 1fr auto;align-items:center;gap:24px}\n.up137 .line137>div:nth-child(2){border-left:1px solid #e6e7e9;padding-left:24px}\n:is(.portal90,#fin135) .line137 small{display:block;font-size:12px;line-height:1.45;color:#864104;font-weight:700}\n:is(.portal90,#fin135) .line137 strong{display:block;font-weight:760;letter-spacing:-.04em;line-height:1.3;font-size:26px;color:#222731}\n:is(.portal90,#fin135) .line137 b{line-height:1.4;font-size:16px;font-weight:700}\n:is(.portal90,#fin135) .line137 p{margin:3px 0 0;color:#555e6c;font-size:14px;line-height:1.5}\n:is(.portal90,#fin135) .up137 a{display:inline-flex;justify-content:center;align-items:center;font-weight:700;color:#703608;font-size:14px;min-height:44px;text-decoration:underline;text-underline-offset:3px}\n:is(.portal90,#fin135) .up137 a.primary137{background:#f9941d;color:#24190c;border-radius:11px;padding:10px 19px;text-decoration:none;white-space:nowrap;box-sizing:border-box}\n:is(.portal90,#fin135) .up137 a.primary137:hover{background:#ffa539}\n.up137 details{margin-top:14px;border-top:1px solid #e8e9ec}\n.up137 summary{cursor:pointer;color:#784016;font-weight:650;font-size:14px;padding:13px 0 0}\n.up137 details .line137{padding:14px 0;border-bottom:1px solid #e8e9ec}\n.clear137,.guide137{display:flex;align-items:center;gap:12px;font-size:14px}\n.clear137{justify-content:space-between;flex-wrap:wrap}\n.guide137 img{object-fit:contain}\n.up137>.guide137{margin-top:12px}\n@media(max-width:970px){\n :is(.portal90,#fin135) .up137{padding:16px}\n .up137 .line137{grid-template-columns:1fr;gap:9px}\n .up137 .line137>div:nth-child(2){border:0;padding:0}\n .up137 .line137>div:first-child{display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:space-between}\n :is(.portal90,#fin135) .line137 strong{font-size:22px}\n}\n'
    js='function agenda137(f,esc,cash,br,portal,face){\n if(!f||!f.timeline137)return "";\n const list=f.timeline137, first=list.find(x=>x.kind==="bill"&&x.can), soon=list.find(x=>x.kind!=="bill");\n const href=label=>(portal?"/financeiro/":"")+"#"+label;\n const link=(k,t,prime=false)=>\'<a class="\'+(prime?\'primary137\':\'\')+\'" href="\'+href(k)+\'">\'+esc(t)+\'</a>\';\n const text=x=>{\n   const dt=x.due?br(x.due):"";\n   if(x.kind==="renew")return (x.due<=f.today?"O ciclo terminou em "+br(x.last)+". ":"Ciclo até "+br(x.last)+". Novo ciclo em "+dt+" se renovar. ")+"A fatura depende da sua confirmação.";\n   if(x.kind==="cycle")return "Próximo ciclo em "+dt+". Estimativa com base no último pagamento. Emissão sem data confirmada.";\n   if(x.kind==="auto")return "Emissão prevista em "+br(x.issue)+" · Vencimento em "+dt+(x.auto?" · Valor antes do desconto do Pix Automático":"");\n   if(x.kind==="forecast")return (dt?"Previsão para "+dt+". ":"")+"Aguardando emissão pelo produto.";\n   return (dt?(x.due<f.today?"Venceu em ":"Vence em ")+dt:"Sem vencimento informado")+(x.can?"":x.auto?" · Valor antes do desconto do Pix Automático":" · Consulte o extrato antes de pagar");\n };\n const entry=(x,main=false)=>{\n   const tag=({bill:x.due&&x.due<f.today?"Em atraso":"Fatura em aberto",auto:"Próxima fatura",renew:"Renovação manual",forecast:"Previsão",cycle:"Ciclo estimado"})[x.kind];\n   const n=x.kind==="renew"?"Renovação do "+x.name:x.name;\n   const call=x.kind==="renew"?link("plans","Ver renovação",main):x.kind==="bill"&&x.can&&!f.warnings?.length?link("pagar","Revisar e pagar",main):link(x.kind==="auto"?"plans":"bills",x.kind==="auto"?"Ver contrato":"Ver extrato",main);\n   return \'<div class="line137"><div><small>\'+tag+\'</small><strong>\'+esc(cash(x.amount))+\'</strong></div><div><b>\'+esc(n)+\'</b><p>\'+esc(text(x))+\'</p></div>\'+(main||x.kind===\'renew\'||x.kind===\'auto\'?call:\'\')+\'</div>\';\n };\n const rows=list.filter(x=>x.kind==="bill"),group=first?rows.filter(x=>x.can&&x.due===first.due):[];\n const main=group.length>1?{...first,name:group.length+" faturas para o mesmo vencimento",amount:group.reduce((n,x)=>n+x.amount,0)}:first||rows[0]||soon;\n const detail=list.filter(x=>x!==main);\n const rest=detail.length?\'<details><summary>Ver detalhes de \'+detail.length+(detail.length===1?\' lançamento\':\' lançamentos\')+\'</summary>\'+detail.map(x=>entry(x)).join("")+link("bills","Ver extrato completo")+\'</details>\':"";\n const helper=(msg)=>\'<div class="guide137">\'+(face?\'<img src="\'+esc(face)+\'" alt="Faísca" width="52" height="52">\':\'\')+\'<span>\'+esc(msg)+\'</span></div>\';\n const partial=!!f.warnings?.length;\n if(!main&&!portal&&!partial)return "";\n const inside=main?entry(main,true)+rest:\'<div class="clear137">\'+helper(partial?"Ainda estou aguardando dados de alguns serviços.":"Sem faturas em aberto ou emissões programadas.")+link("home","Abrir Financeiro")+\'</div>\';\n return \'<section class="up137" aria-label="Próximos pagamentos">\'+inside+(main&&partial?helper("Consulta parcial. Vou mostrar os demais serviços quando estiverem disponíveis."):"")+\'</section>\';\n}\n'
    def sub(h,a,b):
        if h.count(a)!=1:raise ValueError(a[:23])
        return h.replace(a,b)
    h=g['PAGE80']
    h=sub(h,'</style>',css+'\n</style>') if h.count('</style>')==1 else h.replace('</style>',css+'\n</style>',1)
    h=sub(h,' function prep(f){',js+"""
 function balance137(){
   if(!finance)return homeBusy?'<div class="guide137" role="status"><img src="'+$('face84').src+'" alt="Faísca">Estou conferindo seus próximos pagamentos…</div>':'';
   return agenda137(finance.data137,e,money90,d90,true,$('face84').src)
 }
 function prep(f){""")
    h=sub(h,'return {sum,late:late.length,n:open.length,','return {data137:f,sum,late:late.length,n:open.length,')
    h=sub(h,"class=\"body90\">'+top+((home||tasksPage)",'''class="body90">'+top+(!tasksPage?'<div id="due137" aria-live="polite">'+balance137()+'</div>':'')+((home||tasksPage)''')
    h=sub(h,'homeBusy=false;finance=prep(f);todos=tasks(model,finance);counts();',"""homeBusy=false;finance=prep(f);todos=tasks(model,finance);counts();
       const box137=app.querySelector('#due137');if(box137)box137.innerHTML=balance137();""")
    h=sub(h,"if(page==='inicio'){\n          app.querySelector('.finance90').innerHTML=balance(finance);","if(page==='inicio'){")
    h=sub(h,"""'<div class="cols90">'+hero(m)+'<section class="card90 finance90" aria-live="polite">'+balance(finance,homeBusy)+'</section></div>'""","hero(m)")
    h=sub(h,"const schedule=active&&m.rows.length?", "const schedule=active&&m.rows.length&&(!finance||!finance.data137?.timeline137)?")
    g['PAGE80']=h
    h=g['PAGE75']
    h=h.replace('</style>',css+'\n</style>',1)
    h=sub(h,'const f135=(()=>{',js+"""
function review137(){
 const next=D.timeline137?.find(z=>z.kind==='bill'&&z.can);
 if(!next)return;
 const picks=D.rows.filter(z=>z.state==='open'&&z.eligible&&!over78(z)&&!z.automatic&&!z.conflict);
 if(!picks.length||!D.timeline137?.some(z=>z.kind==='bill'&&z.can)||D.warnings.length)return;
 const due=picks.map(x=>x.due||'z').sort()[0];
 const items=picks.filter(x=>(x.due||'z')===due);
 const estimate=D.timeline137.filter(x=>x.kind==='bill'&&x.can&&(x.due||'z')===due);
 if(due!==(next.due||'z')||items.length!==estimate.length||total(items)!==total(estimate))return;
 if(items.length>60||items.some(x=>x.p==='social'&&!x.contract)&&D.rows.some(z=>z.p==='social'&&!z.contract&&z.state==='open'&&!items.includes(z)))return;
 const desc=items.map(x=>item(x.name,x.due?'Vencimento em '+fmt(x.due):'Sem vencimento',money(x.amount))).join('');
 ask75({op:'pay',ids:items.map(x=>x.id),total:total(items)},'Revisar pagamento',desc+item('Total desta revisão','Confira os serviços antes de confirmar',money(total(items))),'Confirmar pagamento de teste')
}
const f135=(()=>{""")
    h=sub(h,"const ok=x=>x.state==='open'&&x.eligible&&!over78(x);","const ok=x=>x.state==='open'&&x.eligible&&!over78(x)&&!x.automatic&&!x.conflict;")
    h=sub(h,"const over78=z=>z.dispute?","const over78=z=>z.frozen?'Em conferência':z.dispute?")
    h=sub(h,'   const h=location.hash.slice(1);',"""   const pay137=location.hash==='#pagar';
   if(pay137){history.replaceState(null,'','#bills');clear();filterS='open';order='old'}
   const h=location.hash.slice(1);""")
    h=sub(h,'   const el=document.getElementById(\'payments101\');if(el)history101(el,D);',"""   const el=document.getElementById('payments101');if(el)history101(el,D);
   if(pay137)review137();""")
    h=sub(h,"return head+summary([['Em atraso'", """return agenda137(D,E,money,fmt,false,document.querySelector('#fin135 .art135 img')?.src)+head+summary([['Em atraso'""")
    h=sub(h,"['Previsões',amt(future),'Estimativas fora do saldo em aberto','forecast']", """['Próximos ciclos',amt((D.timeline137||future).filter(x=>x.kind!=='bill')),'Estimativa com renovações manuais, sem faturas abertas',D.timeline137?null:'forecast']""")
    h=sub(h,"amt(sum(r,'forecast'))","amt((D.timeline137||sum(r,'forecast')).filter(x=>x.kind!=='bill'&&(!x.p||x.p===k)))")
    h=sub(h,"'Vencimento','Situação','Valor em reais','Origem','Recibo'", "'Vencimento','Pagamento','Situação','Valor em reais','Origem','Recibo'")
    h=sub(h,'z.name,z.due,states[z.state],','z.name,z.due,z.paidAt||f135.calendar(D.receipts.find(r=>find(r.items,z.id))?.at),states[z.state],')
    h=h.replace('Renovação manual pelo produto.','Renovação manual no Portal. A fatura é gerada após sua confirmação.')
    g['PAGE75']=h

def patch137(src,pic):
    marker='    finance135(globals())\n'
    assert src.count(marker)==1
    target='rows=[public75(z) for z in rows]'
    assert src.count(target)==1
    src=src.replace(target,'rows=[row137(z,k) for z in rows],**info137(a,k,mode,rows,w,sw,day74())')
    target="ov=o['v'],**fields76(b)"
    assert src.count(target)==1
    src=src.replace(target,"ov=o['v'],**bill137(b,o)")
    src=src.replace("if h not in ('paidAt','returnedAt','issuedAt','discount')","if h not in ('paidAt','returnedAt','issuedAt','discount','cycle137')")
    code=inspect.getsource(model137)+'\n'+inspect.getsource(ui137)+'\nmodel137(globals(),'+repr(evidence)+')\nui137(globals())\n'
    return src.replace(marker,marker+textwrap.indent(code,'    '))

def check137(g):
    assert g['ENV56']=='dev' and not g['PROD56'] and 'function review137' in g['PAGE75']
    assert 'function agenda137' in g['PAGE80'] and 'id="due137"' in g['PAGE80']
    assert 'function agenda137' not in g['PAGE76']
    assert g['bill137'](dict(state='paid',event='sandbox',stamp='2026-03-11T02:00:00Z',receipt='x'))['paidAt']=='2026-03-10'
    assert not g['bill137'](dict(state='open',event='invoice',stamp='2026-03-11',due='2026-03-11'))['paidAt']
    a=dict(admin=False,buyer80='demo')
    w=dict(day=10,contracts=[dict(id='x',p='crm',name='A',monthly=True,amount=10000,state='active',next='2027-04-10')])
    show=g['info137']
    assert not show(a,'outra','shop',[],w,{},'2027-03-31')
    assert not show(dict(a,admin=True),'demo','shop',[],w,{},'2027-03-31')
    assert show(a,'demo','shop',[],w,{},'2027-03-31')['timeline137'][0]['issue']=='2027-04-03'
    w['contracts'][0]['state']='cancelled'
    assert not show(a,'demo','shop',[],w,{},'2027-03-31')['timeline137']
    print('CHECK agenda, datas e isolamento OK')

def checked137(which,item,row,worker):
    from decimal import Decimal
    assert item.get('object','payment')=='payment' and item.get('deleted') is False and item.get('currency','BRL')=='BRL'
    assert item['status'] in ('RECEIVED','CONFIRMED') and not any(item.get(k) for k in ['refundedDate','refunds','chargeback'])
    assert re.fullmatch('pay_[A-Za-z0-9_]{6,64}',item['id'])
    if which=='performance':
        assert worker['verify_payment'](item,row)=='approved'
    else:
        ref='imagine-agentes35-'+row['invoice']
        assert item['billingType']=='PIX' and item['externalReference']==ref and item['dueDate']==row['due']
        assert item['status']=='RECEIVED' and Decimal(str(item['value']))*100==row['cents']
        assert hashlib.sha256((item['id']+'|'+ref).encode()).hexdigest()==row['receipt']
    date=item.get('clientPaymentDate') or item['paymentDate']
    assert datetime.date.fromisoformat(date).isoformat()==date
    return date

def trusted137(p):
    assert p.resolve()==p and p.is_file() and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    return p
def read137(wk,out):
    import sqlite3,contextlib
    assert not out.exists()
    assert wk.name=='asaas_sandbox_worker.py' and hashlib.sha256(trusted137(wk).read_bytes()).hexdigest().startswith('e77f85866910c805fc47')
    worker=runpy.run_path(str(wk))
    assert worker['BASE']=='https://api-sandbox.asaas.com/v3' and os.getenv('APP_ENV')!='production'
    file=trusted137(wk.parent/'.private'/'asaas-sandbox.json')
    assert file.stat().st_mode&0o777==0o600
    config=json.loads(file.read_bytes())
    assert config['environment']=='sandbox'
    api=worker['Asaas'](config['api_key'])
    del config
    path=trusted137(Path('/opt/imagine-conta21/api.py'))
    assert hashlib.sha256(path.read_bytes()).hexdigest().startswith('0c9acd8f2f739ef1')
    g=runpy.run_path(str(path))
    assert g['ENV56']=='dev' and not g['PROD56']
    k=g['owner74']()
    oid,owner=g['ownerOrder75']()
    assert re.fullmatch('TEST-[a-fA-F0-9]{8,64}',oid)
    detail=g['rpc49']('detail',dict(id=oid,owner=owner))
    assert detail['product']=='performance' and detail['id']==oid and detail['payment_source']=='asaas_sandbox'
    assert detail['payment']=='approved' and not detail.get('payment_hold') in (True,1,'t')
    amount,=[r['amount_cents'] for r in detail['charges'] if r['charge_key']=='initial' and r['provider_status'] in ('RECEIVED','CONFIRMED')]
    select="select row_to_json(v) from (select order_id,customer_ref,payment_ref,amount_cents from purchase_rehearsal.sandbox_payment_intents where order_id='"+oid+"' and state='approved') v;"
    row=json.loads(worker['Database']().sql(select))
    assert row['amount_cents']==amount and row['order_id']==oid and re.fullmatch('pay_[A-Za-z0-9_]{6,64}',row['payment_ref'])
    db=g['DB'].parent/'agentes25.sqlite'
    with contextlib.closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as d:
        d.row_factory=sqlite3.Row
        scope=g['O'],g['P']
        bills=[g['bill36'](d,scope,o) for o in g['orders35'](d,scope)]
        agent,=[b for b in bills if b and b['state']=='paid' and b['event']=='sandbox' and b['provider']=='Asaas Sandbox']
        assert re.fullmatch('[0-9a-f]{32}',agent['invoice'])
    print('CHECK escopo confirmado')
    with out.open('x') as dest:
        results={}
        for which,r,idx,n in [('performance',row,g['stamp75']('entrada',oid),amount),('agents',agent,'ag-'+agent['id'],agent['cents'])]:
            try:
                if which=='agents':
                    page=api.call('GET','/payments?externalReference=imagine-agentes35-'+agent['invoice']+'&limit=2')
                    assert page['totalCount']==1 and page['hasMore'] is False
                    item,=page['data']
                else:item=api.call('GET','/payments/'+row['payment_ref'])
                when=checked137(which,item,r,worker)
                assert when<=g['day74']()
                results[g['stamp75']('payment137',k,which,idx,n)]=when
                print('CHECK',which,when)
            except Exception as ex:
                print('REVER',which,type(ex).__name__,[f.lineno for f in traceback.extract_tb(ex.__traceback__)][-4:])
        json.dump(results,dest);dest.flush();os.fsync(dest.fileno())
    assert len(results)==2

def audit137():
    from contextlib import closing
    g=runpy.run_path(str(trusted137(Path('/opt/imagine-conta21/api.py'))))
    assert g['ENV56']=='dev' and not g['PROD56'] and 'info137' in g
    p=runpy.run_path('r124.py')['setup124']()[1][3]
    for url in ('/financeiro/','/contratar/'):
        status,_,html=p('portal',url)
        assert status==200 and b'function agenda137' in html
    print('CHECK agenda no Portal e Financeiro OK')
    k=g['owner74']()
    oid,owner=g['ownerOrder75']()
    ident=dict(owner=owner)
    rows=[]
    with closing(g['con74']()) as d:
        d.execute('attach database ? as agentes',((g['DB'].parent/'agentes25.sqlite').as_uri()+'?mode=ro',))
        d.execute('pragma query_only=on')
        d.execute('begin')
        w=g['load75'](d,k)[1]
        sw=g['read74'](d,k)[1]
        g['native75'](d,sw,rows,{})
        rows+=w['bills']
    r=next(x for x in g['orders49']('performance',ident,True) if x['id']==oid)
    g['appendOrder75'](rows,r,ident)
    dates={i['id']:g['date76'](rec.get('at')) for rec in g['receipthistory75'](w,sw) for i in rec['items']}
    for x in rows:
        if x['p'] not in ('agents','social','performance') or x['state']!='paid':continue
        z=g['row137'](x,k)
        matched=g['stamp75']('payment137',k,x['p'],x['id'],x['amount']) in evidence
        print('DATA',x['p'],z.get('paidAt') or dates.get(z['id'],'-'),matched)
    agenda=g['info137'](dict(admin=False),k,'main',rows,w,sw,g['day74']())['timeline137']
    for x in agenda:
        print('AGENDA',x['kind'],x['p'],x['amount'],x.get('due'),x.get('issue','-'))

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
        if sys.argv[1]=='lookup':
            read137(Path(sys.argv[2]),proof)
        else:
            evidence=json.loads(trusted137(proof).read_bytes()) if proof.exists() else {}
            assert len(evidence)<=2 and all(re.fullmatch('[0-9a-f]{32}',k) and datetime.date.fromisoformat(t).isoformat()==t for k,t in evidence.items())
            if sys.argv[1]=='audit':audit137()
            else:a['deploy'](sys.argv[1],137,prior135,patch137,check137)
        print('R137',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)
