"""Dev | Ciclo por competência, corte de mídia, conferência e auditoria antes de emitir."""
from pathlib import Path
import hashlib,inspect,os,runpy,sys,textwrap,traceback,json,re,datetime

def engine142(g):
    assert not g['PROD56'] and g['ENV56']=='dev'
    import copy,re,datetime as dt
    from contextlib import closing
    need,stamp,day,month,shift=g['insist75'],g['stamp75'],g['date76'],g['month78'],g['shift78']
    def cycle(c,begin,d):
        q=g['quote78'](c['amount'],begin,d)
        left=month(q['end'],-1,d)
        # O vencimento abre a competência. Nunca retroagir a antes da adesão ou reabrir fatura.
        late=left<max(c.get('effective142') or '',c.get('start') or '') or left<=(c.get('lastDue142') or '')
        if left==begin:late=False
        due=q['end'] if late else left
        return dict(**q,due=due,issue=shift(due,-10),through=month(due,1,d),full138=c['amount'],
                    total138=q['amount']+(c['amount'] if late else 0),partial142=left<begin and not late)
    def quote(c,d,asof):
        return cycle(dict(c,effective142=asof if d!=c.get('priorDay142') else c.get('effective142','')),c['next'],d)
    def details(w,x):
        if not x.get('monthly138'):return []
        due=x['due'];out=[]
        def add(name,n,start='',end=''):
            if n:out.append(dict(name=name,amount=n,description=[start,shift(end,-1)] if end else ''))
        if x['kind']=='bill':
            for row in g['rows139']([],w):
                if row.get('due')!=due or row['state']!='open' or g['key138'](row,w)!='monthly':continue
                c=next((c for c in w['contracts'] if c['id']==row.get('contract')),None)
                if not c:
                    add(row['name'],row['amount'],row.get('from142',''),row.get('until142',''));continue
                part=row.get('prorata138',0)
                if part:add('Proporcional · '+c['name'],part,row['begin'],min(due,row['end']) if due>row['begin'] else row['end'])
                add(c['name'],row['amount']-part,due,row['end'])
        else:
            for c in w['contracts']:
                if not c.get('next') or not c.get('monthly') or c['state']!='active':continue
                q=cycle(c,c['next'],w['day'])
                if q['due']!=due:continue
                if q['days']!=q['span']:add('Proporcional · '+c['name'],q['amount'],q['begin'],q['end'])
                if not q['partial142']:add(c['name'],c['amount'],due,q['through'])
            for line in x['items138']:
                if line['p']=='performance' and line['name'].startswith('Gestão Performance · '):add(line['name'],line['amount'])
        return out if sum(i['amount'] for i in out)==x['amount'] else []
    def verifiedStart(r):
        # A data provém do histórico conciliado. O orçamento nunca serve como gasto.
        oid,owner=g['ownerOrder75']()
        need(oid==r['id'])
        ident=dict(owner=owner)
        row=next(z for z in g['orders49']('performance',ident,True) if z['id']==oid)
        rows=[]
        g['appendOrder75'](rows,row,ident)
        paid=[day(g['row137'](z,g['owner74']()).get('paidAt')) for z in rows if z.get('state')=='paid'
            and z.get('source')=='Asaas Sandbox' and z['amount']==r['offer_snapshot']['activation_total_cents'] and z.get('origin')==oid]
        need(len(paid)==1 and paid[0])
        return paid[0]
    def prepare(k,r):
        if not r:return ''
        with closing(g['con74']()) as d:
            prior=g['load75'](d,k)[1].get('source142',{})
        if prior.get('key')==stamp('performance142',k,r['id']):return prior['start']
        return verifiedStart(r)
    def setup(w,k,r,orders,start,today):
        if r:
            meter,fees=g['fees139'](r,today)
            q=r['offer_snapshot'];key=stamp('performance142',k,r['id'])
            channels=[dict(key=n,name={'google_ads':'Google Ads','meta_ads':'Meta Ads'}.get(n,n),start=start,floor=meter['floor']) for n in sorted(q['media_by_channel_cents'])]
            # Não sobrepor um relatório nativo, mesmo pendente, nem uma fatura avulsa da mesma competência.
            occupied=set()
            for i in r.get('performance_reports',[]):
                z=i.get('report') or i.get('calculation')
                occupied.add(z['period'])
            for z in r['charges']:
                if z['charge_key'].startswith('performance-'):occupied.add(z['charge_key'][12:])
            w['legacy142']=sorted(occupied)
        else:
            channels=[];key=stamp('performance142',k)
            for q in orders:
                for x in q['items']:
                    if x.get('p')!='performance' or x['kind']!='setup':continue
                    paid=next((b for b in w['bills'] if b.get('number80')==x['number'] and b['p']=='performance' and b['state']=='paid' and b['amount']==x['first']),None)
                    if not paid:continue
                    c=next((c for c in w['contracts'] if c['id']==paid['contract'] and c['state']=='active'),None)
                    if not c:continue
                    base=(x['media']+2)//5
                    floors=[v for v in (17000,19000) if max(base,v)==x['fee']]
                    floor=floors[0] if len(floors)==1 else next((v for v in floors if 'R$ '+str(v//100) in q.get('terms','')),0)
                    channels.append(dict(key=stamp(c['id']),name=x['title']+' · '+str(x['number']),start=day(paid['paidAt']),floor=floor))
            if not channels:
                if w.get('source142'):w['source142']['inactive']=True
                return
            channels.sort(key=lambda z:z['key'])
            start=min(z['start'] for z in channels)
            meter=dict(count=len(channels),floor=min(z['floor'] for z in channels))
        need(start and start==day(start) and start<=today)
        w['meter139']=meter
        w['source142']=dict(key=key,start=start,channels=channels)
    def amount142(channels,values):
        need(type(values)==list and len(values)==len(channels) and values,'Informe a mídia de todos os canais.')
        need(all(type(n)==int and 0<=n<=100000000 for n in values),'Investimento inválido.')
        need(all(x['floor'] in (17000,19000) for x in channels),'Confira o mínimo do contrato.')
        return sum(max(c['floor'],(n+2)//5) for c,n in zip(channels,values))
    def target(w,z,on):
        # O aceite deve anteceder o dia de emissão, inclusive após troca do vencimento.
        d=w['day'];dt=max(on,z['cut'])
        due=g['due78'](shift(dt,10),d)
        while due in w.get('asaas139',{}) or any(b['due']==due and g['key138'](b,w)=='monthly' and b['state']!='open' for b in w['bills']):
            due=month(due,1,d)
        return due
    def blocked(w,z):
        return any(z['begin'][:7]<=p<=z['cut'][:7] for p in w.get('legacy142',[]))
    def windows(w,today):
        src=w.get('source142')
        if not src or src.get('inactive'):return
        if any(c.get('p')=='performance' and c.get('monthly') and c['state'] in ('active','requested') for c in w['contracts']):return
        entries=w.setdefault('windows142',[])
        first=shift(entries[-1]['cut'],1) if entries else src['start']
        # O primeiro corte após a ativação pode cair no mês anterior ao do vencimento.
        due=g['due78'](shift(first,14),w['day'])
        for _ in range(120):
            cut=shift(due,-15)
            if cut>today:break
            chans=[dict(c,begin=max(first,c['start'])) for c in src['channels'] if c['start']<=cut]
            if chans:
                z=dict(id=stamp('corte142',src['key'],first,cut),begin=first,cut=cut,due=due,issue=shift(due,-10),
                       channels=chans,state='waiting',versions=[])
                entries.append(z)
                g['trace75'](w,'Corte Performance',z['id'],note=first+' a '+cut+' · envio para conferência')
            first=shift(cut,1);due=month(due,1,w['day'])
    def project(w,today):
        windows(w,today)
        queued=[x for x in w.get('next139',[]) if not x.get('cut142')]
        for z in w.get('windows142',[]):
            if z['state']!='approved' or blocked(w,z):continue
            rev=z['versions'][-1]
            uid=z['id']
            if any(row['id']==uid for row in w.get('perf139',[])):continue
            due=target(w,z,rev['when'])
            while due<today:due=month(due,1,w['day'])
            period=z['due'][:7];n=rev['amount']
            if today<shift(due,-10):
                queued.append(dict(id=uid,amount=n,period=period,when=rev['when'],version=rev['v'],cut142=z['cut'],due142=due))
                continue
            label='Gestão Performance · '+g['datebr78'](z['begin'])+' a '+g['datebr78'](z['cut'])
            b=g['line75'](uid,'performance',label,n,due,'open','Performance',True,contract=stamp('gestao142',uid),
                kind='base',monthly138=True,issuedAt=today,period=period,version139=rev['v'],from142=z['begin'],until142=shift(z['cut'],1))
            w.setdefault('perf139',[]).append(b)
            g['trace75'](w,'Gestão aprovada na fatura única',uid,note=label+' · '+due)
        if queued or 'next139' in w:w['next139']=queued
        mixed={z['due'] for z in w.get('perf139',[]) if z['state']=='open'}
        for row in w['bills']:
            if row['due'] in mixed and row['state']=='open' and g['key138'](row,w)=='monthly':row.pop('automatic',None)
    def allowed(a,k,mode):
        return a.get('admin') is False and not a.get('native') and (
            (mode=='main' and k==g['owner74']() and not a.get('buyer80')) or (mode=='shop' and k and k==a.get('buyer80')))
    def act(w,k,mode,b,a,today):
        staff=a.get('admin') and a.get('manage')
        need(mode in ('main','shop') and (staff or allowed(a,k,mode)) and b.get('confirmed') is True,'Operação restrita.',403)
        z=g['pick74'](w.get('windows142',[]),b.get('id'))
        need(z['cut']<today and not blocked(w,z) and not w.get('source142',{}).get('inactive'),'Período indisponível para conferência.',409)
        op=b['op'];vs=z['versions']
        if op=='report142':
            need(staff and z['state'] in ('waiting','disputed'),'Envio restrito ao Financeiro.',403)
            ref=b.get('evidence')
            need(isinstance(ref,str) and re.fullmatch('SIM-[A-Z0-9][A-Z0-9-]{2,60}',ref),'Informe uma referência de teste SIM- válida.')
            need(not any(r['evidence']==ref for w0 in w['windows142'] for r in w0['versions']),'Esse comprovante já foi utilizado.')
            n=amount142(z['channels'],b.get('values'))
            vs.append(dict(values=b['values'],amount=n,v=len(vs)+1,evidence=ref,sent=today,actor=a['actor']))
            z['state']='pending';action='Apuração enviada'
        else:
            need(allowed(a,k,mode) and op in ('approve142','reject142'),'Somente o cliente pode conferir a apuração.',403)
            need(z['state']=='pending' and vs and b.get('version')==vs[-1]['v'] and b.get('amount')==vs[-1]['amount'],'A apuração mudou.',409)
            rev=vs[-1]
            need(rev['amount']==amount142(z['channels'],rev['values']) and rev['sent']<=today)
            if op=='reject142':
                rev['reason']=g['value74'](b,'note',180);z['state']='disputed';action='Apuração contestada'
            else:
                z['state']='approved';action='Apuração aprovada'
            rev.update(when=today,by=a['actor'],state=z['state'])
        g['trace75'](w,action,z['id'],a['actor'],z['begin']+' a '+z['cut']+' · v'+str(len(vs)))
        project(w,today)
        return z['id']

    def audit(w,today,checkMissing=False):
        # Cálculo independente do gerador. Valores preservados na linha para auditar após upgrades.
        errors=[];checked=0;totals={}
        def err(msg):
            if msg not in errors:errors.append(msg)
        ids=set();refs=set();dues=set()
        bills=w['bills'];allrows=bills+w.get('perf139',[])
        contracts={c['id']:c for c in w['contracts']}
        if len(contracts)!=len(w['contracts']):err('Contrato repetido')
        for c in w['contracts']:
            if not c.get('monthly'):continue
            if c.get('ref') and c['state']=='active':
                key=(c['p'],c['ref'])
                if key in refs:err('Serviço vinculado duas vezes')
                refs.add(key)
            current=c.get('migration141') or c.get('freeUntil') or c.get('start') or ''
            seq=sorted((b for b in bills if b.get('contract')==c['id'] and b.get('kind','base')=='base' and b.get('end') and b['state'] in ('paid','open')),key=lambda b:b['begin'])
            for b in seq:
                if current and current!=b['begin']:err('Lacuna ou sobreposição de períodos')
                current=b['end']
                if b['begin']>=current:err('Intervalo inválido')
                if not b.get('rule142'):continue
                due=b['due'];first=dt.date.fromisoformat(b['begin']);last=dt.date.fromisoformat(current)
                left=first.replace(day=b['day142'])
                if first<left:left=(left.replace(day=1)-dt.timedelta(days=1)).replace(day=b['day142'])
                end=(left.replace(day=28)+dt.timedelta(days=4)).replace(day=b['day142'])
                before=b.get('minimum142') or ''
                delayed=left.isoformat()<before and left!=first
                expected=end if delayed else left
                stop=(end.replace(day=28)+dt.timedelta(days=4)).replace(day=b['day142']) if delayed else end
                n=b['rate142'];span=(end-left).days
                subtotal=max(1,(n*(end-first).days+span//2)//span)
                if (last!=stop or due!=expected.isoformat() or b['issuedAt']<shift(due,-10) or b['issuedAt']>due):err('Vencimento, emissão ou cobertura divergente')
                if subtotal+int(delayed)*n!=b['amount']+b.get('discount',0) or (b['state']=='open' and n!=c['amount']):err('Valor divergente do contrato')
                if (first!=left and b.get('prorata138')!=subtotal) or (first==left and b.get('prorata138')):err('Proporcional divergente')
            if c['state']=='active':
                if not c.get('next') or current and current!=c['next']:err('Próximo ciclo fora da cobertura contratada')
                elif checkMissing and cycle(c,c['next'],w['day'])['issue']<=today and not c.get('paused82') and not c.get('closed82'):err('Mensalidade ausente no fechamento')
        for b in allrows:
            if b['id'] in ids:err('Lançamento repetido')
            ids.add(b['id'])
            if b['state'] not in ('paid','open') or g['key138'](b,w)!='monthly':continue
            checked+=1
            if b['state']=='open':
                if b.get('contract') not in contracts and b not in w.get('perf139',[]):err('Cobrança sem contrato')
                totals[b['due']]=totals.get(b['due'],0)+b['amount']
            key=(b['contract'],b['due'],b.get('period',''))
            if key in dues:err('Contrato repetido no mesmo vencimento')
            dues.add(key)
        for due,j in w.get('asaas139',{}).items():
            if j.get('state') not in ('RECEIVED','review') and totals.get(due)!=j['value']:err('Soma diferente da cobrança reservada')
        cuts={};end=''
        for z in w.get('windows142',[]):
            if z['cut']!=shift(z['due'],-15) or z['issue']!=shift(z['due'],-10) or z['begin']>z['cut'] or (end and z['begin']!=shift(end,1)):err('Janela de mídia divergente')
            end=z['cut'];cuts[z['id']]=z
            if z['state']=='approved' and blocked(w,z):err('Sobreposição com relatório de mídia da origem')
            if z['state']=='approved' and checkMissing and not any(r['id']==z['id'] for r in w.get('perf139',[])+w.get('next139',[])):err('Gestão aprovada sem destino')
        for b in w.get('perf139',[]):
            if b.get('conflict'):err('Apuração alterada na origem')
            if not b.get('from142') and b['id'] not in cuts:continue
            z=cuts.get(b['id'])
            if not z or z['state']!='approved' or not z['versions']:
                err('Gestão sem aceite');continue
            v=z['versions'][-1]
            if (not z['cut']<v['sent']<=v['when']<shift(b['due'],-10)<=b['issuedAt']<=b['due'] or v['state']!='approved'
                or v['amount']!=b['amount'] or b['amount']!=amount142(z['channels'],v['values']) or v['v']!=b['version139']
                or b['from142']!=z['begin'] or b['until142']!=shift(z['cut'],1)):err('Data, versão ou valor da gestão divergente')
        return dict(issues=errors,checked=checked,totals=totals,contracts=len(contracts),cuts=len(cuts),at=today)
    def review(w,today,complete=False):
        try:return audit(w,today,complete)
        except (TypeError,ValueError,IndexError,KeyError,g['Err74']):
            return dict(issues=['Registro incompleto para auditoria'],checked=0,totals={},contracts=len(w['contracts']),cuts=0,at=today)
    def public(w,today,admin):
        data=[]
        for z in reversed(w.get('windows142',[])):
            if any(b['id']==z['id'] for b in w.get('perf139',[])) and not admin:continue
            s={n:z[n] for n in ('id','begin','cut','due','issue','state')}
            if blocked(w,z):s['state']='legacy'
            s['channels']=[{k:c[k] for k in ('name','floor','begin')} for c in z['channels']]
            if z['versions']:
                v=z['versions'][-1];s['last']={k:v[k] for k in ('amount','v','sent','values','when','reason','evidence') if k in v}
            if s['state'] in ('pending','approved','waiting','disputed'):
                s['target']=target(w,z,z['versions'][-1]['when'] if s['state']=='approved' else max(today,shift(z['cut'],1)))
            data.append(s)
        return data
    roll=g['roll78'];reserve=g['reserve139'];reconcile=g['reconcile139'];agenda=g['info137'];invoice=g['invoices78'];journal=g['journal78']
    def stop(w,today,issues):
        if w.get('hold142')!=issues:
            w['hold142']=issues
            g['trace75'](w,'Emissão em conferência',note=' · '.join(issues))
            return True
        return False
    def advance(w,today):
        # Simular antes de gravar. Uma divergência mantém o razão anterior intacto.
        before=stamp(w);issues=review(w,today)['issues']
        if issues:return stop(w,today,issues)
        trial=copy.deepcopy(w);trial.pop('hold142',None)
        project(trial,today)
        roll(trial,today)
        issues=review(trial,today,True)['issues']
        if issues:return stop(w,today,issues)
        if stamp(trial)==before:return False
        w.clear();w.update(trial)
        return True
    def safeReserve(k,w,today,now):
        issues=review(w,today,True)['issues']
        if issues:stop(w,today,issues)
        if w.get('hold142'):return
        req=reserve(k,w,today,now)
        if req:
            rows=[b for b in g['rows139']([],w) if b['state']=='open' and b['due']==req['due'] and g['key138'](b,w)=='monthly']
            if not rows or sum(b['amount'] for b in rows)!=req['value'] or req['due']>shift(today,10):
                stop(w,today,['Total ou data fora do fechamento']);return
        return req
    def safeReconcile(w,req,res,today,now):
        if w.get('hold142') or review(w,today)['issues']:
            stop(w,today,['Conciliação em conferência']);return
        return reconcile(w,req,res,today,now)
    def safeInvoices(k,rows,w=None):
        out=invoice(k,rows,w)
        if w and w.get('hold142'):
            for z in out:
                if z.get('monthly138'):z.update(can138=False,sandbox139='review')
        return out
    def info(a,k,mode,rows,w,sw,today):
        out=agenda(a,k,mode,rows,w,sw,today)
        if not out:return out
        if w.get('hold142') or review(w,today)['issues']:
            out.update(timeline137=[],hold142=True,links139={})
        if allowed(a,k,mode):out['cuts142']=public(w,today,False)
        for x in out['timeline137']:
            if x.get('monthly138'):
                x['lines141']=details(w,x) or x['items138']
        return out
    def book(w,today,admin):
        out=journal(w,today,admin)
        if admin:
            a=review(w,today,True)
            a['issues']=w.get('hold142') or a['issues']
            out.update(audit142=a,cuts142=public(w,today,True))
        return out
    g.update(cycle138=cycle,quote142=quote,details142=details,setup142=setup,prepare142=prepare,
        project142=project,act142=act,audit142=review,roll78=advance,reserve139=safeReserve,
        reconcile139=safeReconcile,info137=info,invoices78=safeInvoices,journal78=book)

def ui142(g):
    js=r"""
function cuts142(){
 const rows=staff?D.collections?.cuts142:D.cuts142;
 if(!rows?.length)return '';
 const render=z=>{
    const v=z.last,edit=staff&&D.a.manage,can=z.cut<D.today&&z.channels.every(c=>c.floor>0);
    let actions='';
    if(can&&edit&&['waiting','disputed'].includes(z.state))actions=btn('report142','Informar mídia',z.id,'main');
    if(!staff&&z.state==='pending')actions=btn('approve142','Aprovar valor',z.id,'main')+btn('reject142','Solicitar correção',z.id);
    const caption=({waiting:'Aguardando dados de mídia',pending:'Aguardando sua conferência',approved:'Gestão aprovada',disputed:'Correção solicitada',legacy:'Relatório registrado na origem'})[z.state];
    const title=fmt(z.begin)+' a '+fmt(z.cut);
    const deadline=new Date(z.issue+'T12:00:00Z');deadline.setUTCDate(deadline.getUTCDate()-1);
    const terms=(!can&&z.cut===D.today?'Fechamento ao fim do dia. ':!can?'Conferir mínimo do contrato. ':'')+
        (z.target&&z.target!==z.due?'Próximo vencimento elegível em '+fmt(z.target)+'.':z.state==='approved'?'Vencimento em '+fmt(z.due):'Aceite até '+fmt(deadline.toISOString().slice(0,10))+' para a fatura de '+fmt(z.due)+'.');
    return '<div class="window142"><b>'+E(title)+'</b><small>'+E(caption)+' · '+E(terms)+'</small>'+
      (v?z.channels.map((c,i)=>item(c.name,'Mídia informada '+money(v.values[i])+' · 20%, mínimo de '+money(c.floor),money(Math.max(c.floor,Math.round(v.values[i]/5))))).join('')+item('Gestão do período','Versão '+v.v+' · '+v.evidence,money(v.amount))+(v.reason?note(v.reason):''):'')+
      '<div class="actions">'+actions+'</div></div>'
 };
 return panel('Performance · apurações',rows.map(render).join(''))
}
function audit142(){
 const a=D.collections?.audit142;if(!staff||!a)return '';
 return panel('Auditoria de contratos e faturas',item(a.issues.length?'Emissão em conferência':'Sem divergências detectadas',a.contracts+' contratos · '+a.checked+' itens mensais · '+a.cuts+' cortes de mídia · '+fmt(a.at))+
   a.issues.map(t=>note(t)).join('')+Object.entries(a.totals).map(([d,n])=>item('Fatura de '+fmt(d),'Soma dos itens mensais em aberto',money(n))).join(''))
}
function show142(op,id){
 const z=(staff?D.collections.cuts142:D.cuts142).find(r=>r.id===id);
 const title=fmt(z.begin)+' a '+fmt(z.cut);
 if(op==='report142')return modal75('Apurar Performance',note(title+' · Informe o investimento comprovado em cada canal. O orçamento e a entrada ficam de fora.')+
    form('media142',z.channels.map((c,i)=>field('spend'+i,c.name+' · desde '+fmt(c.begin)+' · mídia em R$','','text',11)).join('')+field('evidence','Referência de teste SIM-','','text',64),'Conferir gestão',id));
 const v=z.last,accept=op==='approve142';
 return ask75({op,id,version:v.v,amount:v.amount},accept?'Aprovar gestão do Performance':'Pedir correção',item(title,'Versão '+v.v,money(v.amount))+
   note(accept?'O valor entrará na fatura única de '+fmt(z.target)+'. A aprovação não efetua pagamento.':'O valor aguardará nova conferência.'),accept?'Confirmar valor':'Solicitar correção',accept?'':field('note','Motivo','','area',180))
}
function media142(id,x){
 const z=D.collections.cuts142.find(r=>r.id===id);
 const values=z.channels.map((c,i)=>{if(!x['spend'+i])throw Error('Informe todos os investimentos.');return amount78(x['spend'+i])});
 const fees=values.map((n,i)=>Math.max(z.channels[i].floor,Math.round(n/5)));
 return ask75({op:'report142',id,evidence:x.evidence,values},'Revisar apuração',z.channels.map((c,i)=>item(c.name,'Mídia '+money(values[i]),money(fees[i]))).join('')+item('Total da gestão',fmt(z.begin)+' a '+fmt(z.cut),money(fees.reduce((a,b)=>a+b,0)))+note('O cliente precisa aprovar antes da emissão.'),'Enviar para conferência')
}
"""
    for key in ('PAGE75','PAGE76','PAGE80'):
        h=g[key]
        def sub(x,y):
            nonlocal h
            if h.count(x)!=1:raise ValueError('Interface '+key+' '+x[:35]+' '+str(h.count(x)))
            h=h.replace(x,y)
        if key!='PAGE76':
            sub('if(!x)return area(','''if(f.hold142)return area('<div class="date141"><b>Fatura em conferência</b><small>Estamos verificando valores e períodos antes de liberar o pagamento.</small></div>');
   if(!x)return area(''')
            sub("const explain=pending?'<small>Performance entra após a apuração aprovada.</small>':'';", """const cut=(f.cuts142||[]).find(z=>z.target===x.due||z.due===x.due);
   const review=(f.cuts142||[]).some(z=>z.state==='pending');
   const explain=review?'<small><a href="'+prefix+'#plans">Conferir gestão do Performance</a></small>':pending&&cut?.state!=='approved'?'<small>'+(cut?'Performance · corte em '+esc(br(cut.cut))+' · aguardando apuração.':'Performance entra após a apuração aprovada.')+'</small>':'';""")
        if key=='PAGE80':
            sub('O período de transição e o mês seguinte entram na mesma fatura.','Os dias ainda sem cobertura entram no vencimento da competência. O histórico já emitido é preservado.')
            sub("date(y.days===y.span?y.begin:y.end)+' · '+money(y.days===y.span?y.amount:y.amount+y.full)","date(y.due||y.begin)+' · '+money(y.parts.reduce((s,t)=>s+(t.total138??t.amount),0))")
            sub("(y.days===y.span?date(y.end)+' · ': 'Incluídos na primeira fatura · ')","(date(y.through||y.end)+' · ')")
        else:
            sub('function contracts75(){',js+'\nfunction contracts75(){')
            sub('function show75(op,id){',"""function show75(op,id){
 if(['report142','approve142','reject142'].includes(op))return show142(op,id);""")
            sub("if(f.dataset.op==='offer'){","if(f.dataset.op==='media142')return media142(f.dataset.id,x);\n if(f.dataset.op==='offer'){")
            if key=='PAGE76':sub('plans:contracts75,receipts:','plans:()=>audit142()+cuts142()+contracts75(),receipts:')
            sub('</style>',""".window142{padding:14px 0;border-top:1px solid #e7e7e7}.window142 small{display:block;color:#52555a;font-size:14px;margin:5px 0}.window142 .actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}
</style>""")
            if key=='PAGE75':
                sub("q.due&&q.due!==q.begin?'Inclui","q.due&&q.total138>q.amount?'Inclui")
                sub("return card+table+controls+","return card+'<div class=\"native135\">'+cuts142()+'</div>'+table+controls+")
                sub("fmt(z.begin)+' até '+fmt(z.end)+' (fim exclusivo) · '+z.days+'/'+z.span+' dias',money(z.amount)","'Vencimento em '+fmt(z.due||z.begin)+' · '+fmt(z.begin)+' até '+fmt(z.end)+' (fim exclusivo)',money(z.total138??z.amount)")
            else:
                sub("audit:()=>panel('Movimentações da empresa'","audit:()=>audit142()+panel('Movimentações da empresa'")
            h=h.replace('A transição proporcional entra na mesma fatura da mensalidade.','O proporcional cobre apenas os dias ainda sem cobertura.')
        g[key]=h

def patch142(s,pic,fixture=False):
    def sub(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError('Âncora '+a[:45]+' '+str(s.count(a)))
        s=s.replace(a,b)
    sub("q=cycle138(c,begin,w['day'])\n                    due=q['due'];n=q['total138']","q=g['cycle138'](c,begin,w['day'])\n                    due=q['due'];n=q['total138']")
    sub("if not begin or begin>until:break","if not begin or (not c['monthly'] and begin>until):break")
    sub("info=dict(begin=begin,end=nxt,monthly138=True,span=days78(due,nxt),days=days78(begin,nxt))",
        """minimum=max(c.get('effective142') or '',c.get('start') or '',shift78(c['lastDue142'],1) if c.get('lastDue142') else '')
            info=dict(begin=begin,end=nxt,monthly138=True,span=q['span'],days=days78(begin,nxt),rule142=True,
                      day142=w['day'],rate142=c['amount'],minimum142=minimum)
            c['lastDue142']=due""")
    sub("name+=' · mês + proporcional %d/%d (%s)'%(q['days'],q['span'],cash78(q['amount']))","name+=(' · proporcional %d/%d' if q['partial142'] else ' · mês + proporcional %d/%d')%(q['days'],q['span'])")
    sub("if c['monthly']:return cycle138(c,begin,day)","if c['monthly']:return cycle138(dict(c,start=dt),begin,day)")
    sub("**quote78(c['amount'],c['next'],day)","**quote142(dict(c,priorDay142=w['day']),day,day74())")
    sub("        w['day']=day\n        return log('Dia de vencimento alterado'", """        if w['day']!=day:
            for c in w['contracts']:
                if c.get('monthly'):c['effective142']=dt
        w['day']=day
        return log('Dia de vencimento alterado'""")
    sub("    guard138(w,rows,k,b)\n    r=prefs78(w)","""    guard138(w,rows,k,b)
    if op in ('report142','approve142','reject142'):return act142(w,k,mode,b,a,dt)
    r=prefs78(w)""")
    sub("if z['state']!='open':continue\n                f=active.get(uid,{})","if z['state']!='open' or z.get('from142'):continue\n                f=active.get(uid,{})")
    sub("z['status']=='postpaid_requires_review' and","z['status'] in ('postpaid_requires_review','postpaid_requires_finance_review') and")
    sub("due=forecast139(w,f,today)","due=f.get('due142') or forecast139(w,f,today)")
    sub("r=ownerDetail139() if main else None","r=ownerDetail139() if main else None\n            start=g['prepare142'](k,r) if r else ''")
    sub("if r is not None:import139(w,r,today)\n                g['roll78'](w,today)","""if r is not None:import139(w,r,today)
                if main and not r and w.get('source142'):return
                g['setup142'](w,k,r,[] if main else orders,start,today)
                g['roll78'](w,today)""")
    sub("x['lines141']=detail141(w,x)","x['lines141']=g['details142'](w,x)")
    if not fixture:
        sub("q=cycle138(c,c['next'],day)","q=quote142(dict(c,priorDay142=w['day']),day,now)")
        sub("w.update(day=info['day'],day80=True)","""for c in w['contracts']:
            if c.get('monthly') and info['day']!=w['day']:c['effective142']=day74()
        w.update(day=info['day'],day80=True)""")
    marker='    ui141(globals())\n'
    sub(marker,marker+textwrap.indent(inspect.getsource(engine142)+'\n'+inspect.getsource(ui142)+'\nengine142(globals())\nui142(globals())\n','    '))
    return s

def check142(g):
    import copy
    assert g['ENV56']=='dev' and not g['PROD56']
    assert all('function cuts142()' in g[h] for h in ('PAGE75','PAGE76'))
    k=g['owner74']()
    owner=dict(admin=False,actor='test')
    staff=dict(admin=True,manage=True,actor='finance')
    w,r=g['case139'](g,k,'2026-12-27','2027-01-10')
    r['performance_reports']=[]
    s='2026-12-21';due='2027-01-10';issue='2026-12-31';dt='2026-12-27';start='2027-01-21'
    w=g['fresh75']()
    for p,n in [('social',31000),('agents',15500)]:
        w['contracts'].append(dict(id=p,p=p,ref=p,name=p,monthly=True,next=start,state='active',amount=n,count=1,start=s,migration141=start,pixEligible=False))
    g['setup142'](w,k,r,[],s,dt)
    roll=g['roll78'];reserve=g['reserve139']
    def plan(w,t):return g['info137'](owner,k,'main',g['rows139']([],w),w,{},t)['timeline137'][0]
    roll(w,dt)
    x=plan(w,dt)
    assert x['amount']==30000 and x['due']==due and x['issue']==issue and [v['amount'] for v in x['lines141']]==[20000,10000]
    assert all(z['description']==[start,'2027-02-09'] for z in x['lines141'])
    assert len(w['windows142'])==1 and w['windows142'][0]['cut']=='2026-12-26'
    assert not g['info137'](dict(owner,buyer80='alien'),k,'shop',[],w,{},dt)
    uid=w['windows142'][0]['id']
    def op(a,t,d,**kw):
        b=dict(op=d,id=uid,confirmed=True,**kw)
        return g['act142'](w,k,'main',b,a,t)
    def denied(*args,**kwargs):
        try:op(*args,**kwargs)
        except g['Err74']:return
        raise AssertionError('bloqueio de apuração')
    clean=copy.deepcopy(w)
    denied(owner,dt,'report142',values=[150000],evidence='SIM-TEST')
    denied(staff,'2026-12-26','report142',values=[150000],evidence='SIM-TEST')
    op(staff,dt,'report142',values=[150000],evidence='SIM-TEST')
    denied(staff,dt,'approve142',version=1,amount=30000)
    denied(dict(owner,buyer80='alien'),dt,'approve142',version=1,amount=30000)
    assert plan(w,dt)['amount']==30000
    op(owner,dt,'reject142',version=1,amount=30000,note='Conferir')
    op(staff,dt,'report142',values=[110000],evidence='SIM-CORRECAO')
    denied(owner,dt,'approve142',version=1,amount=30000)
    pending=copy.deepcopy(w)
    op(owner,'2026-12-30','approve142',version=2,amount=22000)
    assert plan(w,'2026-12-30')['amount']==52000
    roll(w,'2026-12-30')
    assert not w['bills'] and not reserve(k,w,'2026-12-30',1)
    roll(w,issue)
    req=reserve(k,w,issue,2)
    assert req and req['due']==due and req['value']==52000 and req['mode141']=='monthly'
    assert not reserve(k,w,issue,3)
    assert plan(w,issue)['amount']==52000 and len(w['bills'])==2 and len(w['perf139'])==1
    assert all(b['begin']==start and b['end']=='2027-02-10' and b['issuedAt']==issue for b in w['bills'])
    g['import139'](w,r,issue);roll(w,issue)
    assert not w.get('hold142') and not w['perf139'][0].get('conflict')
    res=dict(ok=True,id=req['id'],ref='imagine80-pix-'+req['id'],due=due,payment='pay_'+'a'*12,mode141='monthly',status='RECEIVED',value=req['value'])
    g['reconcile139'](w,req,res,issue,4)
    assert len(w['receipts'])==1 and plan(w,issue)['amount']==46500 and plan(w,issue)['due']=='2027-02-10'
    roll(w,'2027-01-31')
    assert reserve(k,w,'2027-01-31',5)['value']==46500
    assert len(w['windows142'])==2 and w['windows142'][1]['begin']=='2026-12-27' and w['windows142'][1]['cut']=='2027-01-26'
    w=pending
    op(owner,issue,'approve142',version=2,amount=22000)
    assert w['next139'][0]['due142']=='2027-02-10'
    roll(w,issue);assert reserve(k,w,issue,3)['value']==30000
    roll(w,'2027-01-31')
    assert w['perf139'][0]['due']=='2027-02-10' and len(w['perf139'])==1
    for bug in ('omit','dup','price','date','span','gap','early'):
        w=copy.deepcopy(clean)
        roll(w,issue);b=w['bills'][0]
        if bug=='omit':w['bills'].pop()
        if bug=='dup':w['bills'].append(dict(b))
        if bug=='price':b['amount']+=1
        if bug=='date':b['due']='2027-02-10'
        if bug=='span':b['end']='2027-03-10'
        if bug=='gap':w['contracts'][0]['next']='2027-03-10'
        if bug=='early':b['issuedAt']='2026-12-30'
        assert not reserve(k,w,issue,1) and w.get('hold142'),bug
    for due in ['2027-01-01','2027-03-15','2028-03-01','2028-02-28','2027-12-10']:
        w=g['fresh75']();w['day']=int(due[-2:])
        cut=g['shift78'](due,-15);invoice=g['shift78'](due,-10)
        g['setup142'](w,k,r,[],g['shift78'](cut,-2),cut)
        roll(w,g['shift78'](cut,-1));assert not w.get('windows142')
        roll(w,cut)
        assert w['windows142'][0]['cut']==cut and w['windows142'][0]['issue']==invoice
    print('CHECK proporcional isolado, D-15, D-10, aceite, atraso, isolamento, auditoria OK')

def simulate142(g):
    from contextlib import closing
    import copy
    assert not g['PROD56'] and g['ENV56']=='dev' and 'audit142' in g
    dt=g['day74']();main=g['owner74']();r=g['ownerDetail139']()
    begin=g['prepare142'](main,r)
    print('CHECK Performance',begin,'relatorios',len(r['performance_reports']))
    with closing(g['con74']()) as db:
        db.execute('attach database ? as agentes',(str(g['DB'].parent/'agentes25.sqlite'),))
        db.execute('pragma query_only=on')
        db.execute('begin')
        keys=[main]+[x[0] for x in db.execute("select distinct k from sales80 join buyers80 using(k) where state='paid'") if x[0]!=main]
        for j,k in enumerate(keys):
            w=g['load75'](db,k)[1];hist=copy.deepcopy([w['bills'],w['receipts']])
            orders=[] if not j else [json.loads(z[0])['q'] for z in db.execute("select data from sales80 join buyers80 using(k) where k=? and state='paid'",(k,))]
            if not j:
                sw=g['read74'](db,k)[1];scope=g['O'],g['P']
                a,=[(o,g['bill36'](db,scope,o)) for o in g['orders35'](db,scope) if o['status']=='approved' and g['eligible36'](db,scope,o)]
                assert not g['convert141'](w,sw,k,a,dt)
                g['import139'](w,r,dt)
            g['setup142'](w,k,None if j else r,orders,begin if not j else '',dt)
            g['roll78'](w,dt)
            print('CHECK carteira',j+1,'contratos',len(w['contracts']),'baixas',len(w['receipts']),'reservas',len(w.get('asaas139',{})),'alertas',w.get('hold142',[]))
            if not j:
                assert hist==[w['bills'],w['receipts']]
                print('CHECK coberturas',[(x['p'],x['next']) for x in w['contracts'] if x.get('migration141')])
                print('CHECK cortes',[(z['begin'],z['cut'],z['issue'],z['due'],z['state']) for z in w.get('windows142',[])])
                info=g['info137'](dict(admin=False),k,'main',g['rows139']([],w),w,sw,dt)
                print('CHECK previsao',[(x.get('issue'),x['due'],x['amount']) for x in info['timeline137']])
            assert not w.get('hold142')
            pre=set(w.get('asaas139',{}))
            for n in range(70):
                today=g['shift78'](dt,n)
                g['roll78'](w,today)
                req=g['reserve139'](k,w,today,n+1)
                if w.get('hold142'):print('REVER ciclo',today,w['hold142']);raise ValueError('audit')
                if req and req['due'] not in pre:
                    assert req['due']==g['shift78'](today,10)
                    rows=[z for z in g['rows139']([],w) if z['due']==req['due'] and z['state']=='open' and g['key138'](z,w)=='monthly']
                    assert req['value']==sum(z['amount'] for z in rows) and not g['reserve139'](k,w,today,n+1)
                    print('CHECK copia',today,req['due'],len(rows),'itens',req['value'] if not j else 'OK')
                    pre.add(req['due'])
    print('CHECK 70 dias por empresa em memoria, sem envio ao Asaas')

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
        mode=sys.argv[1]
        if mode in ('preview','audit'):
            path=historic['trusted137'](Path('/opt/imagine-conta21/api.py'))
            if mode=='preview':
                code=patch142(path.read_text(),'')
                g={'__name__':'qa','__file__':str(path)}
                exec(compile(code,'candidate','exec'),g)
            else:g=runpy.run_path(str(path))
            simulate142(g)
        else:a['deploy'](mode,142,prior141,patch142,check142)
        print('R142',mode,'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        if isinstance(e,ValueError) and str(e).startswith(('Âncora ','Interface ')):print(str(e)[:80])
        sys.exit(1)
