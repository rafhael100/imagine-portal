"""Inventário Dev em leitura. Sem identificadores nem acesso ao gateway."""
import runpy,sys,os,hashlib,sqlite3,re
from pathlib import Path
from contextlib import closing
p=Path('/opt/imagine-conta21/api.py')
assert sys.flags.isolated and __debug__ and p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
assert hashlib.sha256(p.read_bytes()).hexdigest().startswith('019f21eaac2cca42')
g=runpy.run_path(str(p))
assert not g['PROD56'] and g['ENV56']=='dev'
db=g['DB'].parent/'agentes25.sqlite'
with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as d:
    d.row_factory=sqlite3.Row
    scope=g['O'],g['P']
    for o in g['orders35'](d,scope):
        b=g['bill36'](d,scope,o) or {}
        print('Agentes',o['status'],o.get('monthly'),b.get('state'),b.get('cents'),b.get('next'),g['eligible36'](d,scope,o))
oid,owner=g['ownerOrder75']()
r=g['rpc49']('detail',dict(id=oid,owner=owner))
assert r['product']=='performance' and r['id']==oid
print('Performance',r['payment'],r.get('work_status'),r.get('payment_hold'),len(r.get('performance_reports') or []),len(r.get('charges') or []))
s=r.get('offer_snapshot') or {}
print('Oferta',sorted(s.keys()) if type(s)==dict else type(s))
for key in ('pricing_policy','management_fee_basis_points','minimum_management_fee_per_channel_cents','currency','media_paid_directly_to_platforms'):
    print(key,s.get(key))
print('Canais',len(s.get('media_by_channel_cents') or {}))
with closing(g['con74']()) as d:
    d.execute('attach database ? as agentes',((db.as_uri()+'?mode=ro'),))
    d.execute('pragma query_only=on')
    d.execute('begin')
    k=g['owner74']()
    w=g['load75'](d,k)[1]
    sw=g['read74'](d,k)[1]
    rows=[]
    g['native75'](d,sw,rows,{})
    print('Social',sw['enabled'],sw['end'],w['day'])
    for z in rows: print(z['p'],z['state'],z['amount'],z.get('cycle137'))
    print('Ciclos',[(z['p'],z['kind'],z['amount']) for z in g['info137']({'admin':False},k,'owner',rows,w,sw,g['day74']()).get('timeline137',[])])
    print('Carteiras',d.execute('select count(distinct k) from sales80 join buyers80 using(k) where state="paid"').fetchone()[0])

