"""Offline fixtures for company Pages and Business Profile locations. No platform calls."""
import copy as copy74
import json, sqlite3, hashlib
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).parent
PROD56=False
ENV56='dev'
ORIGINS56={'portal':'https://portal.invalid'}
class Err74(Exception):pass
def must74(ok,msg='',status=422):
    if not ok:raise Err74(msg,status)
def value74(b,n,cap,optional=False):
    text=b.get(n,'')
    must74(type(text)==str and len(text)<=cap and (optional or text.strip()))
    return text.strip()
def check74(a,right):must74(a['admin'] and right in a['acl'],'denied',403)
def valRData(w):return w.setdefault('_valor',{})
def now48():return clock
def live74(w):return w['enabled']
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def read74(d,k):return version,None
def owner74():return 'fixture'
def create74(d,k,w,a,b,op):
    if op=='cancel':
        must74(b.get('confirm') is True)
        w['enabled']=False
    return 'original'
def view74(d,k,w,a,v,finance):return dict(w=dict(active=live74(w)))
vault={}
def protect53(k,doc):
    handle='fixture-'+str(len(vault))
    vault[handle]=(k,copy74.deepcopy(doc))
    return handle
def reveal53(k,key):
    assert vault[key][0]==k
    return copy74.deepcopy(vault[key][1])
for file in ['providers.py','service.py']:
    exec(compile((root/file).read_text(),file,'exec'))
clock=2000000
version=1
k=owner74()
d=sqlite3.connect(':memory:')
d.executescript('create table flows74(state text primary key,k text,proof text,exp integer);create table links74(k text primary key,exp integer,data blob);')
w=dict(enabled=True,brand={'name':'Estúdio de teste'})
client=dict(admin=False,csrf='fixture-a')
staff=dict(admin=True,acl=['aprovar'],csrf='fixture-b')
other=dict(client,csrf='fixture-c')
def act(op,a=client,**kw):
    global w,version
    doc=copy74.deepcopy(w)
    with d:
        d.execute('begin immediate')
        out=create74(d,k,doc,a,dict(id=net,v=version,**kw),op)
    w=doc
    version+=1
    return out
blocks=0
def blocked(n,op,*args,**kw):
    global blocks
    try:act(op,*args,**kw)
    except Err74 as e:
        assert e.args[-1]==n,(op,e.args)
        blocks+=1
    else:raise AssertionError(op)
def card(a=client):
    v=view74(d,k,w,a,version,False)['w']
    assert all(word not in json.dumps(v) for word in ('demo-access','secret_box','demo-code','verifier','proof','fixture-a','foreign'))
    assert not v['channels24'][net]['canPublish']
    return v['channels24'][net]
def begin():
    q=parse24.urlsplit(act('begin24',confirm='yes')['go'])
    assert q.scheme=='https' and q.hostname in ('www.linkedin.com','accounts.google.com')
    params=parse24.parse_qs(q.query)
    assert params['redirect_uri']==[callback24(net)] and ('code_challenge' in params)==(net=='google')
    assert set(params['scope'][0].split())==scopes24[net]
    return dict(state=params['state'][0],code='demo-code')
def fake(host,path,*,data=None,bearer=None,version=None):
    assert 'demo-' not in path
    calls.append((host,path))
    if fault=='offline':raise TimeoutError()
    scope=' '.join(scopes24[net]) if fault!='scope' else 'invalid'
    if data:
        assert data['client_secret']=='demo-secret'
        if path=='/oauth/v2/introspectToken':
            assert data['token']=='demo-access'
            return dict(scope=scope,active=True,client_id='demo-app')
        assert path in ('/oauth/v2/accessToken','/token') and data['code']=='demo-code'
        assert (len(data.get('code_verifier',''))>40)==(net=='google')
        return dict(access_token='demo-access',expires_in=3600,scope=scope)
    assert bearer=='demo-access'
    if net=='google':
        if host=='mybusinessaccountmanagement.googleapis.com':
            if 'pageToken=next' in path:return dict(accounts=[{'name':'accounts/1'}])
            return dict(accounts=[{'name':'accounts/2'}],nextPageToken='next')
        assert host=='mybusinessbusinessinformation.googleapis.com' and path.startswith('/v1/accounts/1/locations?')
        if 'pageToken=units' not in path:return dict(locations=[dict(name='locations/87',title='foreign')],nextPageToken='units')
        if fault=='role':return dict(locations=[])
        return dict(locations=[dict(name='locations/88',title='Loja',storefrontAddress={'locality':'Natal'})])
    assert host=='api.linkedin.com' and version=='202612'
    org='urn:li:organization:55'
    user='urn:li:person:demo'
    if path.startswith('/rest/organizationAcls?'):
        return dict(elements=[dict(organization='urn:li:organization:56',roleAssignee=user,state='APPROVED'),
                              dict(organization=org,roleAssignee=user,state='APPROVED')])
    if path.startswith('/rest/organizationAuthorizations/'):
        assert 'ORGANIC_SHARE_CREATE' in path
        return dict(organization=org,impersonator=user,status={} if fault=='role' else {'com.linkedin.organization.Approved':{}})
    assert path=='/rest/organizations/55'
    return dict(id=55,localizedName='Estúdio de teste')
def conf(k,net):
    return config.get(net) if k==owner74() else None
config={}
config_orig=config24
remote24=fake
for net,key in (('google','1/88'),('linkedin','55')):
    calls=[]
    fault=''
    config24=config_orig
    with patch.object(Path24,'is_file',return_value=False):
        assert not card()['ready']
        blocked(403,'begin24',confirm='yes')
    assert act('brand')=='original'
    assert 'channels24' not in view74(d,k,w,client,version,True)['w']
    blocked(403,'request24',staff)
    blocked(422,'request24',destination='abc')
    blocked(422,'request24',destination='user@example.invalid',confirm='yes',location='Natal')
    params=dict(destination='Loja',location='Natal',confirm='yes')
    act('request24',**params)
    blocked(409,'request24',**params)
    blocked(403,'triage24',stage='checking',note='Revisar')
    act('triage24',staff,stage='checking',note='Revisar')
    act('triage24',staff,stage='correction',note='Ajustar')
    assert card()['request']['note']=='Ajustar'
    act('request24',**params)
    act('withdraw24',confirm='yes')
    assert 'request' not in card() and not calls
    config[net]=dict(rev='r1',allowed=[key],client='demo-app',version='202612',
        secret_box=protect53('social24:app:'+net,dict(secret='demo-secret')))
    config24=conf
    assert card()['ready'] and not card()['linked']
    blocked(403,'begin24',staff,confirm='yes')
    blocked(422,'begin24')
    code=begin()
    blocked(403,'callback24',other,**code)
    blocked(409,'callback24',cancelled=True,**code)
    blocked(403,'callback24',**code)
    code=begin()
    clock+=601
    blocked(403,'callback24',**code)
    assert not calls
    for fault,status in [('scope',403),('role',403),('offline',502)]:
        code=begin()
        blocked(status,'callback24',**code)
        blocked(403,'callback24',**code)
        assert not card()['linked']
    fault=''
    code=begin()
    act('callback24',**code)
    blocked(403,'callback24',**code)
    assert len(card()['choices'])==1 and card()['choices'][0]['key']==key
    assert 'choices' not in card(staff) and 'choices' not in card(other)
    blocked(403,'choose24',destination='99',confirm='yes')
    blocked(403,'choose24',other,destination=key,confirm='yes')
    blocked(403,'choose24',destination=key)
    act('choose24',destination=key,confirm='yes')
    assert card()['linked'] and not card().get('choices')
    blocked(409,'choose24',destination=key,confirm='yes')
    existing=card()['bound']
    blocked(409,'callback24',cancelled=True,**begin())
    assert card()['linked'] and card()['bound']==existing
    w['brand']['name']='Outra marca'
    assert not card()['linked']
    blocked(409,'check24')
    w['brand']['name']='Estúdio de teste'
    config[net]['rev']='r2'
    assert not card()['linked']
    blocked(403,'check24')
    config[net]['rev']='r1'
    fault='role'
    act('check24')
    assert not card()['linked']
    fault=''
    act('check24')
    assert card()['linked']
    clock+=3601
    assert not card()['linked']
    blocked(409,'check24')
    blocked(422,'unlink24')
    act('unlink24',confirm='yes')
    assert not card().get('bound') and not d.execute('select 1 from links74').fetchone()
    print(net,'OK')
begin()
blocked(422,'cancel')
assert d.execute('select 1 from flows74').fetchone()
act('cancel',confirm=True)
assert not d.execute('select 1 from flows74').fetchone() and not d.execute('select 1 from links74').fetchone()
assert 'channels24' not in w['_valor']
blocked(403,'begin24',confirm='yes')
print(blocks,'controlled refusals, no network')
d.close()
