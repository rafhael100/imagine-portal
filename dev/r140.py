"""Dev. Datas de recibos, consistência de ciclos e simulação da emissão sem persistência."""
from pathlib import Path
import hashlib,inspect,os,runpy,sys,textwrap,traceback,json,re,datetime

def ui140(g):
    h=g['PAGE75']
    def sub(a,b):
        nonlocal h
        if h.count(a)!=1:raise ValueError('Interface '+a[:44]+' '+str(h.count(a)))
        h=h.replace(a,b)
    sub('const history=amounts.map(x=>dateOnly(x.paidAt))',"""const history=amounts.map(x=>dateOnly(x.paidAt)||calendar(D.receipts.find(d=>d.id===x.receipt||d.items.some(i=>i.id===x.id))?.at))""")
    sub("const k=meter?(approved.length?'Apurado':'A apurar'):'—';","const k=meter?(approved.length?'Variável':'A apurar'):'—';")

    sub("cell('Fixas',m.total)","cell('Fixas',m.total,m.meter?'Só fixas':'')")
    sub("if(f.length)notes=f.map(x=>(f.length>1?x.name+' · '+money(x.amount)+' · ':'')",
        "if(f.length)notes=f.map(x=>(f.length>1?x.name+' · '+money(x.amount)+' · ':plans&&x.type==='fixed'&&x.name!==name?x.name+' · ':'')")
    sub("E(clean(s))","E(clean(s).replace(/^WhatsApp · /,'').replace(/^0 pedido\\(s\\) · /,'').replace('1 projeto(s)','1 projeto'))")
    g['PAGE75']=h

def patch140(s,pic):
    def sub(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError('Âncora '+a[:44]+' '+str(s.count(a)))
        s=s.replace(a,b)
    # As previsões não podem ocupar uma competência liquidada ou com valor já fechado.
    sub("while due<today or due in w.get('asaas139',{}):due=g['month78'](due,1,w['day'])",
        "while due<today or due in w.get('asaas139',{}) or any(z['due']==due and z['state']!='open' and g['key138'](z,w)=='monthly' for z in w['bills']):due=g['month78'](due,1,w['day'])")
    # Quando há uma apuração aceita, o débito simulado não pode consumir uma parte da fatura.
    sub("if due in w.get('asaas139',{}) or not auto138(w,dt,items):continue",
        "if due in w.get('asaas139',{}) or any(y['due']==due and y['state']=='open' for y in w.get('perf139',[])) or not auto138(w,dt,items):continue")
    # O fechamento é indivisível. Se houver valor variável, a fatura completa segue pelo Pix comum.
    # Não reaproveitar a marca do automático em faturas mistas.
    sub("if r is not None:import139(w,r,today)", """if r is not None:import139(w,r,today)
            mixed={z['due'] for z in w.get('perf139',[]) if z['state']=='open'}
            for row in w['bills']:
                if row.get('due') in mixed and row['state']=='open' and g['key138'](row,w)=='monthly':
                    row.pop('automatic',None)""")
    # Limpar a autorização simulada antes da primeira tentativa do dia em uma fatura mista.
    sub("g['roll78'](w,today)\n                req=collect139(k,w,r,today,int(time.time()))",
        "if r is not None:import139(w,r,today)\n                g['roll78'](w,today)\n                req=collect139(k,w,None,today,int(time.time()))")
    # A régua de cobrança usa o mesmo somatório da fatura.
    sub("label='Fatura de '+datebr78(due)+' · '+', '.join(dict.fromkeys(z['name'] for z in items))",
        """if group=='monthly':items=items+[z for z in w.get('perf139',[]) if z['due']==due and z['state']=='open' and not z.get('conflict')]
        label='Fatura de '+datebr78(due)+' · '+', '.join(dict.fromkeys(z['name'] for z in items))""")
    # Entrega posterior à primeira leitura do dia. Atualizar apenas o aviso interno já gerado.
    sub("w.setdefault('perf139',[]).append(z)", """w.setdefault('perf139',[]).append(z)
                amounts=[x for x in rows139([],w) if x['due']==due and x['state']=='open' and g['key138'](x,w)=='monthly']
                title='Fatura de '+g['datebr78'](due)+' · '
                for notice in w.get('r78',{}).get('notices',[]):
                    if notice.get('kind')!='emitida' or not notice['title'].startswith(title):continue
                    before=[x for x in amounts if x is not z]
                    if not before or notice['amount']!=sum(x['amount'] for x in before):continue
                    if notice['title']!=title+', '.join(dict.fromkeys(x['name'] for x in before)):continue
                    changed=notice['amount']+z['amount']
                    full=title+', '.join(dict.fromkeys(x['name'] for x in amounts))
                    notice['text']=notice['text'].replace(notice['title'],full).replace(g['cash78'](notice['amount']),g['cash78'](changed))
                    notice.update(title=full,amount=changed)""")
    # Sem rede na transação, revalidar depósito e atribuição no fechamento.
    sub("if job and job['rev']!=inv['revision']:state='review'",
        "if job and job['rev']!=inv['revision'] or not inv['can138'] or not 500<=inv['total']<=2000000:state='review'")
    sub("if any(z.get('automatic') and z['id'] in inv['ids'] for z in rows):continue",
        "if all(z.get('automatic') for z in rows if z['id'] in inv['ids']):continue")
    sub("if not r and w.get('perf139'):return","if not r and (w.get('perf139') or w.get('next139')):return")

    marker='    ui139(globals())\n'
    sub(marker,marker+textwrap.indent(inspect.getsource(ui140)+'\nui140(globals())\n','    '))
    return s


def check140(g):
    import copy
    assert g['ENV56']=='dev' and not g['PROD56'] and 'Só fixas' in g['PAGE75']
    k='d'*32;dt='2027-01-05';due='2027-01-15'
    w,r=g['case139'](g,k,dt,due)
    v=copy.deepcopy(r)
    q=v['offer_snapshot'];q['media_by_channel_cents']['google_ads']=90000
    q['activation_total_cents']=v['charges'][0]['amount_cents']=98000
    rep=v['performance_reports'][0]['report']
    rep.update(activation_paid_cents=98000,actual_management_fee_cents=49000)
    rep['channels'].update(google_ads=dict(actual_cents=1000,management_fee_cents=19000))
    assert g['fees139'](v,dt)[1][0]['amount']==49000
    for altered in ('pending','disputed'):
        n=copy.deepcopy(v);n['performance_reports'][0]['decision']=altered
        assert not g['fees139'](n,dt)[1]
    late=copy.deepcopy(w);z=copy.deepcopy(r)
    z['performance_reports'][0]['decided_at']='2027-01-06'
    g['import139'](late,z,'2027-01-06')
    assert not late.get('perf139') and len(late['next139'])==1
    g['import139'](late,z,'2027-02-05')
    assert late['perf139'][0]['due']=='2027-02-15'
    g['prefs78'](w)['pix']=True
    g['roll78'](w,dt)
    req=g['collect139'](k,w,v,dt,1)
    assert req['value']==128900 and req['op']=='issue'
    assert any(x['amount']==128900 and x['kind']=='emitida' for x in w['r78']['notices'])
    assert not g['reserve139'](k,w,dt,2)
    g['roll78'](w,due)
    assert not w['receipts']
    print('CHECK dois canais, corte, atraso, aviso e total sem baixa parcial OK')

def simulate140(g):
    from contextlib import closing
    with closing(g['con74']()) as d:
        d.execute('pragma query_only=on')
        d.execute('begin')
        keys=[z[0] for z in d.execute("select distinct k from sales80 join buyers80 using(k) where state='paid'")]
        for k in keys:
            w=g['load75'](d,k)[1]
            dt=g['day74']();checked=0
            initial=set(w.get('asaas139',{}))
            for i in range(35):
                today=g['shift78'](dt,i)
                g['roll78'](w,today)
                req=g['reserve139'](k,w,today,1+i)
                if not req or req['due'] in initial:continue
                assert req['op']=='issue' and req['due']==g['shift78'](today,10)
                picks=[x for x in w['bills'] if x['due']==req['due'] and x['state']=='open' and g['key138'](x,w)=='monthly']
                assert sum(x['amount'] for x in picks)==req['value']
                assert not g['reserve139'](k,w,today,2+i)
                checked+=1
                print('CHECK copia Dev',today,req['due'],len(picks),'itens em 1 Pix simulado')
            assert checked or initial
        print('CHECK',len(keys),'empresas em memoria. Nenhuma gravacao ou chamada externa.')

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
        mode=sys.argv[1]
        if mode=='simulate':
            g=runpy.run_path(str(historic['trusted137'](Path('/opt/imagine-conta21/api.py'))))
            assert not g['PROD56'] and g['ENV56']=='dev' and 'ui140' in g
            current['check139'](g)
            check140(g)
            simulate140(g)
            current['audit139'](g)
        else:a['deploy'](mode,140,prior139,patch140,check140)
        print('R140',mode,'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        if isinstance(e,ValueError) and str(e).startswith(('Âncora ','Interface ')):print(str(e)[:75])
        sys.exit(1)
