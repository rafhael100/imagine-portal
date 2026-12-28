"""Ensaio da recorrência Dev em cópias em memória.
Lê apenas as agendas de homologação, sem publicar, consultar gateway ou gravar no banco.
"""
import sys,os,runpy,hashlib,json,copy,contextlib
from pathlib import Path

def verify(g):
    assert not g['PROD56'] and g['ENV56']=='dev'
    roll=g['roll78'];shift=g['shift78'];invs=g['invoices78']
    day=g['day74']()
    def plans(who,w):
        # Dois meses inteiros, inclusive a virada do ano. Nenhuma alteração persistida.
        initial=copy.deepcopy(w['bills'])
        regular={c['id'] for c in w['contracts'] if c['monthly']}
        prior={x['id'] for x in initial}
        indiv={c['id']:c['next'] for c in w['contracts'] if not c['monthly'] and c.get('next') and c['state']=='active'}
        totals={}
        seen=set()
        for n in range(66):
            dt=shift(day,n)
            pos=len(w['bills'])
            roll(w,dt)
            for x in w['bills'][pos:]:
                due=x['due']
                assert x['id'] not in prior
                prior.add(x['id'])
                if x['contract'] in regular:
                    assert x.get('monthly138') and int(due[-2:])==w['day']
                    assert dt==max(day,shift(due,-10))
                    assert (due,x['contract']) not in seen
                    seen.add((due,x['contract']))
                    totals.setdefault(due,set()).add(x['p'])
                elif x['contract'] in indiv:
                    assert due==indiv.pop(x['contract'])
            pos=len(w['bills'])
            roll(w,dt)
            assert len(w['bills'])==pos
            for due in totals:
                current=[x for x in invs(who,w['bills'],w) if x['monthly138'] and x['due']==due]
                assert len(current)<=1
                if current:
                    subset=[x for x in w['bills'] if x['id'] in current[0]['ids']]
                    assert all(x['contract'] in regular for x in subset)
                    assert current[0]['total']==sum(x['amount'] for x in subset)
        assert all(x['due']==z['due'] and z['id']==x['id'] for x,z in zip(initial,w['bills']))
        print('SIM',who,'dia',w['day'],'datas/servicos',[(d,len(p)) for d,p in totals.items()],'itens',len(seen))
    with contextlib.closing(g['con74']()) as db:
        db.execute('pragma query_only=on')
        db.execute('begin')
        for k,raw in db.execute('select k,data from central75'):
            who='lab' if k==g['LAB75'] else 'main' if k==g['owner74']() else 'shop'
            for newday in (0,15):
                w=json.loads(raw)
                if newday:
                    roll(w,day)
                    w['day']=newday
                plans(who,w)
    print('OK simulacao sobre copias sem persistencia')
    for d in range(1,29):
        for start in ('2027-01-30','2027-12-31','2028-01-31','2028-02-28','2028-02-29','2028-03-01'):
            c=dict(amount=10001)
            q=g['cycle138'](c,start,d)
            assert start<=q['due']<q['through'] and int(q['due'][-2:])==d
            assert q['issue']==shift(q['due'],-10)
            assert q['total138']==10001+(0 if start==q['due'] else q['amount'])
            assert g['cycle138'](c,q['through'],d)['total138']==10001
    print('OK 168 transicoes e retorno ao valor integral')

if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and os.geteuid()==0
    code=Path('/opt/imagine-conta21/api.py')
    assert code.resolve()==code and code.stat().st_uid==0 and not code.stat().st_mode&0o022
    assert len(sys.argv)==2 and len(sys.argv[1])>=16 and hashlib.sha256(code.read_bytes()).hexdigest().startswith(sys.argv[1])
    verify(runpy.run_path(str(code)))

