"""Dev • cobrança única, transição de contratos e acesso direto ao boleto e ao Pix."""
from pathlib import Path
import hashlib,inspect,os,runpy,sys,textwrap,traceback,json,re,datetime

def engine141(g):
    from contextlib import closing
    import time,re
    assert not g['PROD56'] and g['ENV56']=='dev'
    stamp=g['stamp75'];day=g['date76'];shift=g['shift78']
    def convert141(w,sw,k,agent,today):
        need=g['insist75']
        need(k==g['owner74']() and k!=g['LAB75'] and 1<=w['day']<=28)
        need(sw.get('enabled') and sw.get('since') and day(sw.get('end')) and not any(z['state']=='open' and z['source']=='social' for z in sw['items']))
        n=g['socialPrice118'](sw)
        need(any(z['source']=='social' and z['state']=='paid' and z['amount']==n for z in sw['items']))
        o,b=agent
        need(o['status']=='approved' and b['state']=='paid' and b['cents']==o['monthly'] and b.get('next'))
        sources=[('social',stamp('social78',k),'Social · '+sw['plan'],n,sw['since'],sw['end']),
                 ('agents',stamp('agents77',o['ref']),'Agentes de IA',o['monthly'],b['first'],b['next'])]
        items=[]
        for p,ref,name,value,start,end in sources:
            uid=stamp('ciclo141',k,p,ref)
            old=next((c for c in w['contracts'] if c['id']==uid),None)
            if old:
                need(old.get('migration141')==end and old['ref']==ref and old['amount']==value)
                continue
            need(day(start) and day(end)==end and day(start)<end and today<end and g['price75'](value))
            need(not any(c.get('ref')==ref or c['p']==p and c.get('monthly') and c['state'] in ('pending','active','requested') for c in w['contracts']))
            need(not any(z['p']==p and z['state']=='open' for z in w['bills']))
            c=dict(id=uid,p=p,name=name,ref=ref,amount=value,start=day(start),next=end,monthly=True,parts=1,
                   origin='Assinatura anterior · fatura única',migration141=end,state='active',count=1,
                   sale='',reason='',trial=0,setup=0,pixEligible=False)
            q=g['cycle138'](c,end,w['day'])
            need(q['issue']>today and q['due'] not in w.get('asaas139',{}))
            items.append(c)
        need(len(items) in (0,2))
        if items:
            need(not sw.get('central141'))
            w['contracts']+=items
            sw['central141']=items[0]['id']
            for c in items:g['trace75'](w,'Migração para a fatura única',c['id'],note=c['name']+' · desde '+c['next'])
        else:need(sw.get('central141')==stamp('ciclo141',k,'social',stamp('social78',k)))
        return bool(items)
    def binding141(p,ref):
        if g['PROD56'] or g['ENV56']!='dev':return None,None
        k=g['owner74']()
        with closing(g['con74']()) as db:
            if not db.execute("select 1 from sqlite_master where type='table' and name='central75'").fetchone():return None,None
            w=g['load75'](db,k)[1]
        return w,next((c for c in w['contracts'] if c['id']==stamp('ciclo141',k,p,ref) and c.get('migration141') and c['ref']==ref and c['p']==p),None)
    def usable141(w,c,today):
        if not c:return False
        # Respeitar o período pago e a régua da Central, sem gerar comprovante de pagamento.
        paid=max([c['migration141']]+[z['end'] for z in w['bills'] if z.get('contract')==c['id'] and z['state']=='paid' and z.get('end')])
        if paid>today:return True
        if c['state'] not in ('active','requested') or w.get('r78',{}).get('access',{}).get(c['id']):return False
        pending=any(x['state']=='open' and x.get('begin','')<=today<x.get('end','') for x in w['bills'] if x.get('contract')==c['id'])
        bridge=c['state']=='active' and c['next']==paid and today<g['cycle138'](c,paid,w['day'])['due']
        return bool((pending or bridge) and g['compute78'](w,c,today)['state']!='bloqueado')
    def active141(o,scope):
        if g['PROD56'] or scope!=(g['O'],g['P']):return False
        w,c=binding141('agents',stamp('agents77',o['ref']))
        return usable141(w,c,g['day74']())
    def social141(sw):
        if g['PROD56'] or not sw.get('central141') or not sw.get('enabled'):return False
        w,c=binding141('social',stamp('social78',g['owner74']()))
        return bool(c and sw['central141']==c['id'] and usable141(w,c,g['day74']()))
    def protect141(scope,ref):
        if not g['PROD56'] and scope==(g['O'],g['P']):
            _,c=binding141('agents',stamp('agents77',ref))
            g['check35'](not c,'A renovação desta equipe faz parte da fatura única do Portal.')
    # Manter o identificador original de cada cobrança após uma queda ou nova tentativa.
    original=g['reserve139'];reconcile=g['reconcile139'];agenda=g['info137']
    def reserve141(k,w,today,now):
        already=set(w.get('asaas139',{}))
        req=original(k,w,today,now)
        if req:
            j=w['asaas139'][req['due']]
            if req['due'] not in already:j['mode141']='monthly'
            if j.get('mode141')=='monthly':req['mode141']='monthly'
        return req
    def reconcile141(w,req,res,today,now):
        j=w['asaas139'][req['due']]
        if j.get('state') in ('RECEIVED','review'):return
        if j['id']!=req['id']:return
        if j.get('mode141') and res.get('ok') and res.get('mode141')!=j['mode141']:
            j.update(state='review',url='')
            j.pop('pay141',None)
            return
        reconcile(w,req,res,today,now)
        j.pop('pay141',None)
        if j['state']=='RECEIVED':
            if j.get('mode141') and w['receipts'][-1]['id']==j['receipt']:w['receipts'][-1]['method']='Boleto ou Pix · Asaas Sandbox'
            return
        if j['state']!='PENDING' or not j.get('url'):return
        slip=res.get('boleto141','')
        pix=res.get('payload','')
        qr=res.get('png','')
        pay=dict(at=now)
        if re.fullmatch(r'https://(?:www\.)?sandbox\.asaas\.com/b/(?:pdf/)?[A-Za-z0-9_-]+',slip or ''):pay['slip']=slip
        if isinstance(pix,str) and 40<len(pix)<2048 and pix.startswith('000201') and pix.isprintable():
            pay['code']=pix
            if re.fullmatch(r'iVBORw0KGgo[A-Za-z0-9+/]{1,109980}={0,2}',qr or ''):pay['image']=qr
        j['pay141']=pay
    def detail141(w,item):
        lines=[]
        def add(title,amount,label=''):
            lines.append(dict(name=title,amount=amount,description=label))
        if item['kind']=='bill':
            inv=next((x for x in w['bills'] if x.get('due')==item['due'] and x['state']=='open' and x.get('prorata138')),None)
            if not inv:return []
            for z in g['rows139']([],w):
                if z['due']!=item['due'] or z['state']!='open' or g['key138'](z,w)!='monthly':continue
                c=next((c for c in w['contracts'] if c['id']==z.get('contract')),None)
                add(c['name'] if c else z['name'],z['amount']-z.get('prorata138',0))
                if z.get('prorata138'):add('Proporcional · '+c['name'],z['prorata138'],[z['begin'],shift(z['due'],-1)])
        else:
            for c in w['contracts']:
                if not c.get('next') or not c.get('monthly') or c['state']!='active':continue
                q=g['cycle138'](c,c['next'],w['day'])
                if q['due']!=item['due']:continue
                add(c['name'],c['amount'],[q['due'],shift(q['through'],-1)])
                if q['total138']!=c['amount']:add('Proporcional · '+c['name'],q['total138']-c['amount'],[c['next'],shift(q['due'],-1)])
            for z in item['items138']:
                if z['p']=='performance' and z['name'].startswith('Gestão Performance · '):add(z['name'],z['amount'])
        return lines if sum(z['amount'] for z in lines)==item['amount'] else []
    def info141(a,k,mode,rows,w,sw,today):
        linked={c['p'] for c in w['contracts'] if c.get('migration141')}
        if 'agents' in linked:rows=[dict(x,cycle137='') if x['p']=='agents' else x for x in rows]
        if 'social' in linked:sw=dict(sw,enabled=False)
        out=agenda(a,k,mode,rows,w,sw,today)
        if not out:return {}
        out['summary139']['linked']=sorted(linked)
        for x in out['timeline137']:
            if not x.get('monthly138'):continue
            x['lines141']=detail141(w,x) or x.get('items138',[])
            if x['kind']!='bill':continue
            j=w.get('asaas139',{}).get(x['due'],{})
            pay=j.get('pay141',{})
            if x.get('can') and x.get('rev138')==j.get('rev') and x['amount']==j.get('value') and j.get('state')=='PENDING' and j.get('url'):
                if pay and 0<=int(time.time())-pay.get('at',0)<600:x['pay141']=pay
        return out
    g.update(convert141=convert141,usable141=usable141,active141=active141,protect141=protect141,
             social141=social141,reserve139=reserve141,reconcile139=reconcile141,info137=info141)


def ui141(g):
    def sub(h,x,y):
        if h.count(x)!=1:raise ValueError('Interface '+x[:46]+' '+str(h.count(x)))
        return h.replace(x,y)
    css=r"""
:is(.portal90,#fin135) .pay141{position:relative;display:block;background:#fff;border:1px solid #e0e2e5;border-radius:17px;padding:22px 26px;color:#23252b;box-shadow:0 3px 8px #25242404;font-size:14px;line-height:1.45;font-variant-numeric:tabular-nums;min-width:0;overflow-wrap:anywhere}
.portal90 .pay141{margin-bottom:24px}
:is(.portal90,#fin135) .pay141 .focus141{display:flex;align-items:center;gap:24px;flex-wrap:wrap}
:is(.portal90,#fin135) .pay141 .price141{padding-left:16px;border-left:4px solid #f9941d;min-width:186px}
:is(.portal90,#fin135) .pay141 .price141 span{display:block;font-size:13px;font-weight:660;color:#874004}
:is(.portal90,#fin135) .pay141 .price141 strong{display:block;color:#23252b;font-size:clamp(26px,2.1vw,34px);letter-spacing:-.05em;line-height:1.32;font-weight:780}
:is(.portal90,#fin135) .pay141 .date141{flex:1;min-width:208px}
:is(.portal90,#fin135) .pay141 .date141 b{display:block;font-size:17px;line-height:1.45;font-weight:720}
:is(.portal90,#fin135) .pay141 small{display:block;font-size:13px;color:#565c65;line-height:1.55;font-weight:450}
:is(.portal90,#fin135) .pay141 .actions141{display:flex;gap:9px;align-items:center;flex-wrap:wrap}
:is(.portal90,#fin135) .pay141 .actions141 :is(a,button),:is(.portal90,#fin135) .pay141 .show141{font:inherit;cursor:pointer;background:#fff;border:1px solid #d9dce0;display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 17px;border-radius:10px;font-weight:680;color:#23252b;text-decoration:none;box-sizing:border-box;margin:0;gap:8px}
:is(.portal90,#fin135) .pay141 .actions141 .main141{background:#f9941d;border-color:#f9941d;color:#24190d}
:is(.portal90,#fin135) .pay141 .actions141 :is(a,button):hover,:is(.portal90,#fin135) .pay141 .show141:hover{background:#ffeed9;border-color:#ec902e}
:is(.portal90,#fin135) .pay141 :is(a,button):focus-visible{outline:3px solid #a14d00;outline-offset:3px}
:is(.portal90,#fin135) .pay141 .more141{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center;margin-top:12px}
:is(.portal90,#fin135) .pay141 .more141 button{display:inline-flex;align-items:center;background:none;border:0;box-shadow:none;cursor:pointer;padding:6px 0;min-height:30px;font-size:14px;font-weight:660;color:#8a4307}
:is(.portal90,#fin135) .pay141 .break141{border-top:1px solid #e5e5e6;margin-top:16px;padding:10px 0 0}
:is(.portal90,#fin135) .pay141 .line141{display:flex;justify-content:space-between;align-items:center;padding:10px 0;gap:20px;font-size:14px}
:is(.portal90,#fin135) .pay141 .line141 b{font-size:15px;font-weight:680;white-space:nowrap}
:is(.portal90,#fin135) .pay141 .line141:last-child{border-top:1px solid #eee;margin-top:6px;padding-top:14px;font-weight:660}
:is(.portal90,#fin135) .pay141 .qr141{display:flex;align-items:center;gap:20px;max-width:620px;flex-wrap:wrap;margin:16px auto 0}
:is(.portal90,#fin135) .pay141 .qr141>div{flex:1;min-width:160px}
:is(.portal90,#fin135) .pay141 .qr141 img{display:block;width:178px;max-width:100%;height:auto;margin:auto}
:is(.portal90,#fin135) .pay141 .qr141 textarea{font-size:13px;margin:8px 0;width:100%;min-height:76px;box-sizing:border-box;padding:8px;border:1px solid #d9dce0;border-radius:8px}
:is(.portal90,#fin135) .pay141 [hidden]{display:none!important}
:is(.portal90,#fin135) .pay141 .state141:not(:empty){margin:9px 0 0;color:#236744;font-size:14px}
#fin135 .menu141{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
#fin135 .menu141 .b135{font-size:14px}
#fin135 .terms141>div{display:flex;gap:14px;flex-wrap:wrap;align-items:center;justify-content:space-between;border-bottom:1px solid #eee;padding:14px 0;font-size:15px}
#fin135 .terms141>div:last-child{border:0}
#fin135 .terms141>div>span{flex:1;min-width:175px}
#fin135 .terms141 small{display:block;color:#5a616d;line-height:1.55;font-size:13px}
#fin135 .terms141 button{font-size:13px}
@media(max-width:740px){
:is(.portal90,#fin135) .pay141{padding:17px}
:is(.portal90,#fin135) .pay141 .focus141{display:grid;gap:14px;grid-template-columns:minmax(0,1fr)}
:is(.portal90,#fin135) .pay141 .date141,:is(.portal90,#fin135) .pay141 .price141{min-width:0}
:is(.portal90,#fin135) .pay141 .actions141 :is(a,button),:is(.portal90,#fin135) .pay141 .show141{flex:1;min-width:110px;padding:10px 8px;font-size:13px}
:is(.portal90,#fin135) .pay141 .line141{gap:10px;font-size:13px}
:is(.portal90,#fin135) .pay141 .line141 b{font-size:14px}
:is(.portal90,#fin135) .pay141 .more141{gap:5px}
}
"""
    js=r"""
 function payCard141(f,esc,cash,br,compact){
   const t=f.timeline137||[],m=f.summary139||{},partial=!!f.warnings?.length;
   const prefix=compact?'/financeiro/':'';
   const x=t.find(z=>z.kind==='bill'&&z.can)||t.find(z=>z.kind==='bill')||t.find(z=>z.kind==='auto'||z.kind==='forecast')||t[0];
   const area=v=>'<section class="pay141" aria-label="Próximo pagamento">'+v+'</section>';
   if(!x)return area('<div class="date141"><b>'+(partial?'Consulta em andamento':'Nenhum pagamento previsto')+'</b><small>'+(partial?'Atualize a página para conferir a próxima fatura.':'Quando uma fatura for emitida, ela aparecerá aqui.')+'</small></div>');
   const bill=x.kind==='bill', manual=['cycle','renew'].includes(x.kind);
   const has=x.can&&bill&&!partial,paidLink=has&&f.links139?.[x.invoice138];
   const sandbox=url=>typeof url==='string'&&/^https:\/\/(?:www\.)?sandbox\.asaas\.com\/i\/[A-Za-z0-9_-]+$/.test(url);
   const pay=has&&sandbox(paidLink)&&x.pay141||{};
   const expired=x.due&&x.due<f.today;
   const label=bill?(expired?'Pagamento em atraso':x.state139==='PENDING'?'Fatura disponível':'Pagamento atual'):manual?'Renovação opcional':'Próxima fatura · previsão';
   const heading=x.due?((expired?'Venceu em ':manual?'Renovação em ':'Vencimento em ')+br(x.due)):'Aguardando vencimento';
   const when=partial?'Consulta parcial. Atualize para conferir a fatura.':bill?(x.auto?'Pix automático programado':x.state139==='PENDING'?'Use um dos meios de pagamento.':x.state139==='queued'||x.state139==='retry'?'Preparando a cobrança no Asaas.':x.state139==='review'?'Fatura em conferência.':x.name):manual?'Confirme a renovação no plano.':x.issue?(x.issue<=f.today?'Emissão em andamento':'Emissão em '+br(x.issue)+' · Boleto e Pix disponíveis nessa data'):'Emissão prevista pelo serviço';
   let actions='',support='',qr='';
   const link=(u,title,prime=false,external=false)=>'<a class="'+(prime?'main141':'')+'" href="'+esc(u)+'"'+(external?' target="_blank" rel="noopener noreferrer"':'')+'>'+title+'</a>';
   const button=(op,title,primary=false)=>'<button type="button" data-pay141="'+op+'" class="'+(primary?'main141':'')+'"'+(op!=='copy'?' aria-expanded="false"':'')+'>'+title+'</button>';
   if(has&&sandbox(paidLink)){
     if(pay.code){
       actions+=button('copy','Copiar Pix',true);
       support+=button('qr',pay.image?'Ver QR Code':'Ver código Pix');
       qr='<div class="qr141" hidden>'+(pay.image?'<img alt="QR Code Pix desta fatura" src="data:image/png;base64,'+esc(pay.image)+'">':'')+
          '<div><b>Pix Copia e Cola</b><textarea readonly aria-label="Código Pix">'+esc(pay.code)+'</textarea><small>Confira o valor e o favorecido no aplicativo do banco.</small></div></div>';
     }
     if(/^https:\/\/(?:www\.)?sandbox\.asaas\.com\/b\/(?:pdf\/)?[A-Za-z0-9_-]+$/.test(pay.slip||''))actions+=link(pay.slip,'Abrir boleto',!pay.code,true);
     if(!pay.code||!pay.slip)actions+=link(paidLink,pay.code?'Abrir fatura':'Pagar no Asaas',!actions,true);
   }else if(has)actions=link(prefix+'#pagar-'+x.invoice138+'-'+x.rev138,'Revisar pagamento',true);
   else if(bill)actions=link(prefix+'#bills','Ver fatura');
   else if(manual)actions=link(prefix+'#plans','Revisar plano');
   const lines=x.lines141||x.items138||[x];
   const details=lines.map(z=>'<div class="line141"><span>'+esc(z.name)+(Array.isArray(z.description)?'<small>'+esc(br(z.description[0]))+' a '+esc(br(z.description[1]))+'</small>':'')+'</span><b>'+esc(cash(z.amount))+'</b></div>').join('');
   const pending=!bill&&x.monthly138&&m.meter&&!lines.some(z=>z.p==='performance'||z.name.startsWith('Gestão Performance'));
   const explain=pending?'<small>Performance entra após a apuração aprovada.</small>':'';
   const show=button('details','Ver composição');
   if(!actions&&compact)actions=show;
   else if(compact||bill)support=show+support;
   const content='<div class="focus141"><div class="price141"><span>'+esc(label)+'</span><strong>'+esc(cash(x.amount))+'</strong></div><div class="date141"><b>'+esc(heading)+'</b><small>'+esc(when)+'</small>'+explain+'</div><div class="actions141">'+actions+'</div></div>';
   return area(content+'<div role="status" class="state141"></div>'+(support?'<div class="more141">'+support+'</div>':'')+qr+'<div class="break141"'+(compact||bill?' hidden':'')+'>'+details+'<div class="line141"><span>'+(bill?'Total da fatura':'Total previsto')+'</span><b>'+esc(cash(x.amount))+'</b></div></div>');
 }
 document.addEventListener('click',async ev=>{
   const b=ev.target.closest('[data-pay141]');if(!b)return;
   const root=b.closest('.pay141');if(!root)return;
   const action=b.dataset.pay141,qr=root.querySelector('.qr141'),box=root.querySelector('.break141'),state=root.querySelector('.state141');
   if(action==='copy'){
     const code=qr.querySelector('textarea');
     try{await navigator.clipboard.writeText(code.value);state.textContent='Pix copiado. Cole o código no aplicativo do banco.'}
     catch{qr.hidden=false;code.focus();code.select();const toggle=root.querySelector('[data-pay141=qr]');toggle.setAttribute('aria-expanded','true');toggle.textContent='Ocultar Pix';state.textContent='Copie o código selecionado e cole no aplicativo do banco.'}
     return
   }
   const target=action==='qr'?qr:box;
   target.hidden=!target.hidden;
   b.setAttribute('aria-expanded',String(!target.hidden));
   if(action==='details')b.textContent=target.hidden?'Ver composição':'Ocultar composição';
   if(action==='qr')b.textContent=target.hidden?(qr.querySelector('img')?'Ver QR Code':'Ver código Pix'):'Ocultar Pix'
 });
"""
    plans=r"""
 function dashboard141(plans){
   const m=D.summary139;
   const card=payCard141(D,E,money,fmt,false);
   const more='<div class="menu141">'+go('filter','Outras faturas','open')+jump('#receipts','Histórico de pagamentos')+jump('#plans','Planos e contratos')+'</div>';
   if(!plans)return card+more+(D.collections?.blocked?jump('#collections','Consultar avisos de acesso','text135'):'');
   const rows=D.contracts.filter(c=>c.state==='active'&&c.monthly).map(c=>{
     const action=btn('request','Solicitar encerramento',c.id);
     return '<div><span><b>'+E(c.name)+'</b><small>Mensalidade na fatura única</small></span><b>'+money(c.amount)+'/mês</b>'+action+'</div>'
   });
   if(m.meter&&!m.fixed.some(c=>c.p==='performance'))rows.push('<div><span><b>Performance</b><small>Gestão variável'+(m.meter.floor?' · 20% da mídia, mínimo de '+money(m.meter.floor)+' por canal':'')+'</small></span><b>Conforme apuração</b></div>');
   const panel=document.createElement('div');panel.innerHTML=contracts75();
   const docs=jump('/contratar/#contratos','Meus contratos '+ic('arrow'),'text135');
   const controls='<div class="menu141">'+btn('day','Alterar vencimento')+jump('#bills','Faturas e extrato')+'</div>';
   const articles=[...panel.querySelectorAll('article')];
   const old=articles.filter(n=>n.querySelector('[data-a=renew],[data-a=cancel]')&&!m.linked?.includes('social')).map(n=>n.outerHTML).join('');
   const other=articles.find(n=>n.querySelector('h2')?.textContent==='Propostas e recorrências');
   const extras=other?[...other.querySelectorAll('.line')].filter(n=>!n.querySelector('[data-a=request]')).map(n=>n.outerHTML).join(''):'';
   const table=rows.length?section('Planos ativos','<div class="terms141 native135">'+rows.join('')+'</div>',docs,'Vencimento mensal no dia '+D.day+'.'):docs;
   return card+table+controls+(old||extras?'<div class="native135">'+old+(extras?section('Outros contratos e propostas',extras):'')+'</div>':'');
 }
"""
    for page in ('PAGE75','PAGE80'):
        h=g[page].replace('</style>',css+'</style>',1)
        h=sub(h,'function agenda137(f,esc,cash,br,portal,face){',js+'\nfunction agenda137(f,esc,cash,br,portal,face){\n if(f?.summary139)return payCard141(f,esc,cash,br,true);')
        if page=='PAGE75':
            i=h.index(' function account139(');j=h.index(' function home(){',i)
            h=h[:i]+plans+h[j:]
            h=sub(h,' function home(){',' function home(){\n   if(D.summary139)return dashboard141(false);')
            h=sub(h,'   if(D.summary139)return account139(false,head.match(/<img src="([^"]+)"/)?.[1]||\'\');','')
            h=sub(h,'if(plans&&D.summary139)return account139(true);','if(plans&&D.summary139)return dashboard141(true);')
            h=sub(h,'Acompanhe vencimentos, pagamentos e documentos da sua empresa.','Veja o próximo vencimento e como pagar.')
            h=sub(h,'Confira os serviços, as condições de renovação e os pagamentos da empresa.','Confira a próxima fatura e gerencie as assinaturas.')
            h=sub(h,'Abrir Pix de teste','Abrir fatura no Asaas')
        g[page]=h


def patch141(s,pic,fixture=False):
    def sub(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError('Âncora '+a[:42]+' '+str(s.count(a)))
        s=s.replace(a,b)
    sub('return reserve139(k,w,today,now)',"return g['reserve139'](k,w,today,now)")
    sub("reconcile139(w,req,res,g['day74'](),int(time.time()))","g['reconcile139'](w,req,res,g['day74'](),int(time.time()))")
    # Centralizar a renovação dos contratos vinculados sem duplicar os ciclos antigos.
    if not fixture:
        sub("def live74(w):return w['enabled'] and w['end']>day74()", "def live74(w):return w['enabled'] and (w['end']>day74() or (not PROD56 and social141(w)))")
        sub("if b and b['state']=='paid' and now24().date().isoformat()<b['next']:return o",
            "if b and b['state']=='paid' and (now24().date().isoformat()<b['next'] or (not PROD56 and active141(o,scope))):return o")
        sub("def settle36(db,scope,ref,action,v,ov):","def settle36(db,scope,ref,action,v,ov):\n    if not PROD56 and action=='invoice':protect141(scope,ref)")
        sub("def finance74(d,w,k,b,op):","def finance74(d,w,k,b,op):\n    if not PROD56 and op in ('renew','cancel') and w.get('central141'):must74(False,'Gerencie esta assinatura pelo contrato da fatura única.',409)")
        # O relatório administrativo também deve contar a assinatura uma única vez.
        sub("if bill.get('state')!='paid' or cycle<today:continue",
            "if bill.get('state')!='paid' or cycle<today or any(c.get('migration141') and c['ref']==stamp75('agents77',order['ref']) for c in w['contracts']):continue")
        sub("if sw.get('plan') in PLANS74 and sw.get('since') and sw.get('end'):", "if not sw.get('central141') and sw.get('plan') in PLANS74 and sw.get('since') and sw.get('end'):")
    marker='    ui140(globals())\n'
    sub(marker,marker+textwrap.indent(inspect.getsource(engine141)+'\n'+inspect.getsource(ui141)+'\nengine141(globals())\nui141(globals())\n','    '))
    return s

def check141(g):
    import copy,time
    assert g['ENV56']=='dev' and not g['PROD56']
    assert all('function payCard141' in g[key] and 'Copiar Pix' in g[key] and 'Abrir boleto' in g[key] for key in ('PAGE75','PAGE80'))
    assert 'function account139' not in g['PAGE75']
    k=g['owner74']();dt='2027-01-01';end='2027-01-21'
    w=g['fresh75']()
    sw=dict(plan='Exemplo',price118=31000,price=31000,since='2026-12-21',enabled=True,end=end,items=[dict(source='social',state='paid',amount=31000)])
    agent=(dict(status='approved',ref='demo',monthly=15500),dict(first=sw['since'],state='paid',next=end,cents=15500))
    assert g['convert141'](w,sw,k,agent,dt)
    assert not g['convert141'](w,sw,k,agent,dt)
    hist=[dict(id='x',state='paid',p='agents',name='Equipe',amount=15500,cycle137=end)]
    def info():return g['info137'](dict(admin=False),k,'main',hist+g['rows139']([],w),w,sw,dt)
    before=info()
    assert len(before['timeline137'])==1
    plan=before['timeline137'][0]
    assert plan['amount']==76500 and plan['issue']=='2027-01-31' and plan['due']=='2027-02-10' and len(plan['lines141'])==4
    assert before['summary139']['manual']==0 and before['summary139']['total']==46500
    g['roll78'](w,'2027-01-30')
    assert not w['bills'] and g['usable141'](w,w['contracts'][0],'2027-01-29')
    dt='2027-01-31';g['roll78'](w,dt)
    now=int(time.time())
    req=g['collect139'](k,w,None,dt,now)
    assert req['mode141']=='monthly' and req['value']==76500 and not g['collect139'](k,w,None,dt,now+1)
    res=dict(ok=True,mode141='monthly',payment='pay_'+'A'*12,ref='imagine80-pix-'+req['id'],id=req['id'],value=req['value'],status='PENDING',due=req['due'],
        url='https://sandbox.asaas.com/i/demo',boleto141='https://sandbox.asaas.com/b/pdf/demo',payload='000201'+'X'*88)
    g['reconcile139'](w,req,res,dt,now)
    inv=info()['timeline137'][0]
    assert inv['can'] and inv['pay141']['slip']==res['boleto141'] and inv['pay141']['code']==res['payload']
    assert not g['info137'](dict(admin=True),k,'main',w['bills'],w,sw,dt)
    assert not g['info137'](dict(admin=False,buyer80='other'),k,'shop',w['bills'],w,sw,dt)
    req=g['reserve139'](k,w,dt,now+200)
    assert req['op']=='sync' and req['mode141']=='monthly'
    g['reconcile139'](w,req,dict(res,status='RECEIVED'),dt,now+201)
    assert len(w['receipts'])==1 and 'pay141' not in w['asaas139'][req['due']]
    assert info()['timeline137'][0]['amount']==46500 and g['usable141'](w,w['contracts'][0],'2027-03-09')
    print('CHECK migracao, proporcional, D-10, Pix e boleto, baixa e privacidade OK')

def migrate141(g,mode):
    from contextlib import closing
    import copy,fcntl
    assert g['ENV56']=='dev' and not g['PROD56'] and 'convert141' in g
    root=Path.cwd()
    lock=historic['trusted137'](root/'lock118').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    today=g['day74']()
    k=g['owner74']();scope=g['O'],g['P']
    with closing(g['con74']()) as d,d:
        path=g['DB'].parent/'agentes25.sqlite'
        assert path.is_file()
        d.execute('attach database ? as agentes',(str(path),))
        if mode!='migrate':d.execute('pragma query_only=on')
        d.execute('begin immediate' if mode=='migrate' else 'begin')
        v,w=g['load75'](d,k);sv,sw=g['read74'](d,k)
        original=copy.deepcopy(w);native=copy.deepcopy(sw)
        orders=[(o,g['bill36'](d,scope,o)) for o in g['orders35'](d,scope) if o['status']=='approved' and g['eligible36'](d,scope,o)]
        agent,=orders
        assert agent[1]['provider']=='Asaas Sandbox' and agent[1]['event']=='sandbox'
        linked=g['convert141'](w,sw,k,agent,today)
        if mode=='audit':assert not linked
        assert w['bills']==original['bills'] and w['receipts']==original['receipts'] and sw['items']==native['items']
        rows=[]
        g['native75'](d,sw,rows,{})
        meta=g['info137'](dict(admin=False),k,'main',g['rows139'](rows,w),w,sw,today)
        assert meta['summary139']['manual']==0 and set(meta['summary139']['linked'])=={'agents','social'}
        assert not any(z['kind'] in ('renew','cycle') for z in meta['timeline137'])
        nexts=[z for z in meta['timeline137'] if z.get('monthly138') and z['kind']=='auto']
        assert nexts and all(z['issue']>today for z in nexts)
        print('CHECK recorrencia',meta['summary139']['total'],'previsao',[(z['issue'],z['due'],z['amount']) for z in nexts])
        print('CHECK parcelas',[(z['amount'],z.get('description')) for z in nexts[0]['lines141']])
        if mode=='migrate' and linked:
            backup=root/'ciclos141.before'
            state=dict(k=k,v=v,w=original,sv=sv,social=native)
            if not backup.exists():
                with backup.open('x') as b:json.dump(state,b);b.flush();os.fsync(b.fileno())
            assert json.loads(historic['trusted137'](backup).read_bytes())==state
            g['save74'](d,k,sv,sw,'Sistema','Migração da recorrência Dev',sw['central141'])
            g['store75'](d,k,v,w)
            assert g['load75'](d,k)[1]==w and g['read74'](d,k)[1]==sw
            print('CHECK duas assinaturas, backup privado, historico intacto')
    if mode=='audit':
        with closing(g['con74']()) as d:
            d.execute('attach database ? as agentes',(str(path),))
            d.execute('pragma query_only=on')
            assert g['active36'](d,scope,agent[0]['team']) and g['live74'](sw)
        try:g['protect141'](scope,agent[0]['ref'])
        except Exception as e:
            assert 'fatura única' in str(e)
        else:raise AssertionError('segunda via')
        print('CHECK vigencias e bloqueio de renovacao avulsa OK')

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
        mode=sys.argv[1]
        if mode in ('preview','migrate','audit'):
            g=runpy.run_path(str(historic['trusted137'](Path('/opt/imagine-conta21/api.py'))))
            migrate141(g,mode)
        else:a['deploy'](mode,141,prior140,patch141,check141)
        print('R141',mode,'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        if isinstance(e,ValueError) and str(e).startswith(('Âncora ','Interface ')):print(str(e)[:75])
        sys.exit(1)
