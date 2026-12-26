# The only writes to provider endpoints are the OAuth exchanges and token checks.
# No social posting, advertising, business edits, messages or reviews.
import http.client as http24
import urllib.parse as parse24
import secrets as secrets24
import base64 as base24
import hashlib as hash24
import re as re24
from pathlib import Path as Path24

scopes24={'google':{'https://www.googleapis.com/auth/business.manage'},
          'linkedin':{'rw_organization_admin','w_organization_social'}}
authURL24={'google':'https://accounts.google.com/o/oauth2/v2/auth',
           'linkedin':'https://www.linkedin.com/oauth/v2/authorization'}
def callback24(net):
    return ORIGINS56['portal']+'/social/retorno?canal24='+net

def config24(k,net):
    # Per-workspace and per-channel release. Absent or invalid private config = closed.
    try:
        if PROD56 or ENV56!='dev' or net not in scopes24:return
        path=Path24('/etc/imagine-marketing56/social24-dev.json')
        if path.is_symlink() or not path.is_file():return
        st=path.stat()
        if st.st_uid!=0 or st.st_mode&0o027 or st.st_size>131072:return
        c=json.loads(path.read_text())[net]
        if not all(c.get(v) is True for v in ('approved','callback_safe','tested')):return
        allowed=c['companies'][k]
        if not isinstance(allowed,list) or not allowed or not all(isinstance(t,str) and re24.fullmatch(r'\d{1,30}(/\d{1,30})?' if net=='google' else r'\d{1,30}',t) for t in allowed):return
        if c.get('redirect')!=callback24(net) or not c.get('secret_box') or not c.get('client'):return
        if net=='linkedin' and not re24.fullmatch(r'20\d\d(0[1-9]|1[0-2])',c.get('version','')):return
        return dict(client=c['client'],secret_box=c['secret_box'],version=c.get('version',''),allowed=allowed,rev=digest(json.dumps([c['client'],c['revision'],allowed,c['redirect'],c.get('version')],sort_keys=True)))
    except Exception:return None

def remote24(host,path,*,data=None,bearer=None,version=None):
    # Static hosts and validated numeric paths only. No redirects or error-body forwarding.
    if host not in ('www.linkedin.com','api.linkedin.com','oauth2.googleapis.com',
                     'mybusinessaccountmanagement.googleapis.com','mybusinessbusinessinformation.googleapis.com'):
        raise ValueError()
    headers={'Accept':'application/json','User-Agent':'Imagine-Social-Dev/2.4'}
    if version:headers.update({'LinkedIn-Version':version,'X-Restli-Protocol-Version':'2.0.0'})
    if bearer:headers['Authorization']='Bearer '+bearer
    if data is not None:headers['Content-Type']='application/x-www-form-urlencoded'
    h=http24.HTTPSConnection(host,timeout=7)
    try:
        h.request('GET' if data is None else 'POST',path,None if data is None else parse24.urlencode(data),headers)
        response=h.getresponse()
        if response.status!=200:raise ValueError()
        raw=response.read(1048577)
        if len(raw)>1048576:raise ValueError()
        output=json.loads(raw)
        if type(output)!=dict:raise ValueError()
        return output
    finally:h.close()

def exchange24(net,c,code,verifier):
    secret=reveal53('social24:app:'+net,c['secret_box'])['secret']
    body=dict(client_id=c['client'],client_secret=secret,code=code,redirect_uri=callback24(net),grant_type='authorization_code')
    if net=='google':
        token=remote24('oauth2.googleapis.com','/token',data=dict(body,code_verifier=verifier))
        scope=token.get('scope','')
    else:
        token=remote24('www.linkedin.com','/oauth/v2/accessToken',data=body)
        check=remote24('www.linkedin.com','/oauth/v2/introspectToken',
                       data=dict(client_id=c['client'],client_secret=secret,token=token['access_token']))
        must74(check.get('active') is True and check.get('client_id')==c['client'],'A autorização do LinkedIn não está ativa.',403)
        scope=check.get('scope','')
    must74(scopes24[net]<=set(re24.split(r'[,\s]+',scope)),'Faltam permissões para este canal. Revise o acesso na plataforma.',403)
    ttl=min(604800,int(token['expires_in']))
    must74(ttl>60 and isinstance(token['access_token'],str) and token['access_token'],'A autorização expirou. Conecte de novo.',409)
    return dict(access=token['access_token'],until=now48()+ttl-30,scopes=sorted(scopes24[net]),rev=c['rev'])

def googleList24(token,host,path,field,params):
    seen=set()
    for _ in range(25):
        result=remote24(host,path+'?'+parse24.urlencode(params),bearer=token)
        yield from result.get(field,[])
        cursor=result.get('nextPageToken')
        if not cursor:return
        if cursor in seen or len(cursor)>4096:raise ValueError()
        seen.add(cursor)
        params=dict(params,pageToken=cursor)
    raise ValueError()

def discover24(net,c,grant):
    token=grant['access']
    output={}
    if net=='google':
        for account in googleList24(token,'mybusinessaccountmanagement.googleapis.com','/v1/accounts','accounts',dict(pageSize=20)):
            parent=account.get('name','')
            if not re24.fullmatch(r'accounts/\d{1,30}',parent):continue
            accountID=parent.split('/')[1]
            if not any(key.startswith(accountID+'/') for key in c['allowed']):continue
            for loc in googleList24(token,'mybusinessbusinessinformation.googleapis.com',
                        '/v1/'+parent+'/locations','locations',dict(pageSize=100,readMask='name,title,storefrontAddress')):
                if not re24.fullmatch(r'locations/\d{1,30}',loc.get('name','')):continue
                key=accountID+'/'+loc['name'].split('/')[1]
                if key not in c['allowed'] or not loc.get('title'):continue
                local=(loc.get('storefrontAddress') or {}).get('locality','')
                output[key]=dict(key=key,name=str(loc['title'])[:145],place=str(local)[:95])
    else:
        def get(path):
            return remote24('api.linkedin.com','/rest/'+path,bearer=token,version=c['version'])
        start=0
        for _ in range(25):
            result=get('organizationAcls?q=roleAssignee&state=APPROVED&start='+str(start)+'&count=50')
            rows=result.get('elements',[])
            for row in rows:
                org,who=row.get('organization',''),row.get('roleAssignee','')
                if row.get('state')!='APPROVED' or not re24.fullmatch(r'urn:li:organization:\d{1,30}',org):continue
                key=org.split(':')[-1]
                if key not in c['allowed'] or key in output or not re24.fullmatch(r'urn:li:person:[A-Za-z0-9_-]{1,100}',who):continue
                check=get('organizationAuthorizations/(impersonator:'+parse24.quote(who,safe='')+',organization:'+
                    parse24.quote(org,safe='')+',action:(organizationContentAuthorizationAction:(actionType:ORGANIC_SHARE_CREATE)))')
                if check.get('impersonator')!=who or check.get('organization')!=org or 'com.linkedin.organization.Approved' not in check.get('status',{}):continue
                page=get('organizations/'+key)
                if str(page.get('id'))==key and page.get('localizedName'):
                    output[key]=dict(key=key,name=str(page['localizedName'])[:145],place='')
            paging=result.get('paging',{})
            if not rows or not (any(l.get('rel')=='next' for l in paging.get('links',[])) or start+len(rows)<paging.get('total',0) or len(rows)==50):break
            start+=len(rows)
        else:raise ValueError()
    return list(output.values())
