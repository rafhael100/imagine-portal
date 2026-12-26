"""Offline. No access to the Dev database or network."""
from pathlib import Path
from types import SimpleNamespace
import datetime as dt
import copy

clock=dt.datetime(2026,12,25,21)
now24=lambda:clock
now48=lambda:int(clock.replace(tzinfo=dt.timezone(dt.timedelta(hours=-3))).timestamp())
day74=lambda:str(clock.date())
live74=lambda w:w['enabled'] and day74()<w['end']
def must74(value,msg='',status=422):
    if not value: raise ValueError(status)
def check74(a,right):
    must74(a['admin'] and right in a['acl'],'',403)
def pick74(rows,key):
    row=next((r for r in rows if r['id']==key),None)
    must74(row,'',404)
    return row
def value74(b,n,limit):
    s=b.get(n)
    must74(type(s)==str and 0<len(s.strip())<=limit)
    return s.strip()
def valRData(w):return w.setdefault('_valor',{})
def create74(d,k,w,a,b,op):
    assert op=='review'
    w['posts'][0]['status']='Em aprovação'
    return b['id']
def view74(d,k,w,a,v,fin):
    doc=copy.deepcopy(w)
    if not a['admin']:doc['posts']=[p for p in doc['posts'] if p['status']!='Rascunho']
    return {'w':doc}
def api74(*args):
    raise AssertionError('unexpected operation')
ORIGINS56={'portal':'https://portal.invalid'}
AUTH='local'
readcookie48=lambda cookie,key:cookie
digest=lambda s:'test-'+s
exec(Path(__file__).with_name('service.py').read_text())
user=dict(admin=False,csrf='mock')
manager=dict(admin=True,acl=['aprovar'])
viewer=dict(admin=True,acl=[])
w=dict(end='2027-01-21',since='',enabled=True,active=True,
       posts=[dict(id='draft-id',rev=1,title='private',at='2027-01-02T10:00',status='Rascunho')])
def timeline(a=user):return view74(None,None,w,a,0,False)['w']['timeline22']
def expect(code,call):
    try:call()
    except ValueError as e:assert e.args[0]==code
    else:raise AssertionError('expected refusal')
slots=timeline()
assert [s['preview'][:10] for s in slots]==['2026-12-29','2027-01-05','2027-01-12','2027-01-19']
assert slots[-1]['reply']=='2027-01-20T17:00' and '_valor' not in w
assert slots22(dict(w,enabled=False))==[]
b=dict(id=slots[0]['key'],revision=0,title='Exemplo',scope='1 arte',posts=['draft-id'],
       preview=slots[0]['preview'],request=slots[0]['request'],reply=slots[0]['reply'])
def save(a=manager,op='plan22',**changes):
    return create74(None,'example',w,a,dict(b,**changes),op)
expect(403,lambda:save(user))
expect(403,lambda:save(viewer))
expect(422,lambda:save(request=b['reply']))
expect(422,lambda:save(reply='2027-01-20T12:00'))
expect(422,lambda:save(request='2026-12-31T25:00'))
expect(422,lambda:save(posts=['draft-id']*2))
expect(404,lambda:save(posts=['other']))
expect(409,lambda:save(id='2027-01-25'))
save()
expect(409,lambda:save())
assert timeline()[0]['count']==1 and not timeline()[0]['posts']
assert timeline(manager)[0]['posts']==['draft-id']
visible=view74(None,None,w,user,0,False)['w']
assert 'draft-id' not in repr(visible) and 'private' not in repr(visible) and '_valor' not in visible
finance=view74(None,None,w,user,0,True)['w']
assert '_valor' not in finance and 'timeline22' not in finance
save(revision=1,scope='1 carrossel')
assert timeline()[0]['revision']==2 and w['_valor']['route22'][b['id']][0]['scope']=='1 arte'
expect(409,lambda:save(op='shown22',revision=2))
save(op='shown22',revision=2,confirm='yes')
expect(409,lambda:save(op='shown22',revision=3,confirm='yes'))
expect(409,lambda:save(revision=3))
assert w['posts'][0]['status']=='Rascunho'
save(op='review',id='draft-id')
assert timeline()[0]['posts']==['draft-id'] and w['posts'][0]['review22']['rev']==1
h=SimpleNamespace(command='POST',headers={'Origin':ORIGINS56['portal'],'Cookie':'test'})
exitProof=lambda a=user,token='mock':api74(h,a,dict(op='exitProof22',csrf=token),False,'')
assert exitProof()['proof']=='test-cart80test'
expect(401,lambda:exitProof(None))
expect(403,lambda:exitProof(token='other'))
h.headers['Origin']='null'
expect(403,exitProof)
print('OK - predictions, dates, permissions, drafts, audit, versioning, isolation, exit')
