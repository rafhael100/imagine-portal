"""Migração manual da Imagine Conta Dev, com validação de base e reversão."""
import ast
import fcntl
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PRIOR = '900daa336fb9e7c6363865ccc1f7bc545dea851baf831ad18cdfe116a52818f8'
SSL_SHA = '341c8bde57fc638db38eeaad9da4f3ca5ca3132da163f41d4518e3ceb6e41db8'
PRODUCTS = ('sites','seo','agents','universidade','performance','portal','crm')
ACCOUNT = 'https://conta-dev.imaginecomunica.com.br'
PREFIX = '/via-conta/'
ROUTES = r"""
    location = / {
        if ($request_method != GET) { return 405; }
        return 303 https://portal-dev.imaginecomunica.com.br/via-conta/entrar;
    }
    location ~ ^/via-conta/(entrar/(sites|seo|agents|universidade|performance|portal|crm)|identidade|confirmar|sair104|sessao107|senha107|codigo107)$ {
        if ($args != "") { return 404; }
        if ($request_method !~ ^(GET|POST)$) { return 405; }
        proxy_pass_request_headers off;
        proxy_set_header Host $host;
        proxy_set_header Origin $http_origin;
        proxy_set_header Cookie $http_cookie;
        proxy_set_header Content-Type $content_type;
        proxy_set_header X-CSRF-TOKEN $http_x_csrf_token;
        proxy_set_header X-Conta-Prova $http_x_conta_prova;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header Sec-Fetch-Site $http_sec_fetch_site;
        proxy_cache off;
        proxy_buffering off;
        proxy_read_timeout 20s;
        proxy_pass http://unix:/run/imagine-conta21/api.sock;
    }
"""

# O identificador do provedor nativo continua privado. Não vira origem de navegação.
ACCOUNT_CODE = r"""
if PROD56 or ENV56!='dev':raise RuntimeError('Serviço exclusivo do Dev')
CONTA107='conta'
URL107='https://conta-dev.imaginecomunica.com.br'
ORIGEM107=dict(ORIGIN,conta=URL107)
ENTRADAS107={'entrar/'+a for a in ENTRY_PRODUCTS_DEV}
AUTENTICAR107={'sessao107':'session','senha107':'login','codigo107':'mfa/challenge'}
ROTAS107=ENTRADAS107|{'identidade','confirmar','sair104'}|set(AUTENTICAR107)

def destino107(target,action):
    if target==WA and action in ENTRADAS107|{'sair104'}:return URL107
    return ORIGIN[target]

def privado107(path,body,headers):
    # Somente as três operações de autenticação do provedor de identidades.
    # Não repassa URL, query, cabeçalhos ou corpo arbitrários do navegador.
    from http.client import HTTPConnection
    # Assim como native21, identifica o destino privado pelo nome cadastrado
    # para esse serviço. Nenhum valor de roteamento é fornecido pelo usuário.
    require(APPS[WA]==18087 and ORIGIN[WA]=='https://whatsapp-dev.imaginecomunica.com.br')
    require(headers['Host']==URL107[8:])
    if path!='sessao107':require(headers['Origin']==URL107)
    internal=dict(headers,Host=ORIGIN[WA][8:])
    if path!='sessao107':internal['Origin']=ORIGIN[WA]
    conn=HTTPConnection('127.0.0.1',APPS[WA],timeout=7)
    try:
        conn.request('GET' if path=='sessao107' else 'POST','/atendimento/'+AUTENTICAR107[path],
                     body=body,headers=internal)
        resp=conn.getresponse()
        data=resp.read(65537)
        require(len(data)<=65536 and resp.status in (200,201,202,401,403,419,422,429))
        result=json.loads(data) if resp.status in (200,201,202) else {}
        require(type(result) is dict)
        return resp.status,result,resp.headers.get_all('Set-Cookie',[])
    finally:
        conn.close()

def nativa107(svc,path,method,origin,cookies,body):
    import ipaddress
    require(path in AUTENTICAR107 and len(body.encode())<=2048)
    h=svc.headers
    code=h.get('X-Conta-Prova','')
    require(re.fullmatch('[0-9a-f]{64}',code))
    item=svc.pending.get(digest(code))
    require(item and item[0]>clock() and item[1:3]==('auth',WA) and item[3] in ENTRY_PRODUCTS_DEV)
    require(digest(credential(PROOF+item[3],cookies))==item[5])
    ip=str(ipaddress.ip_address(h.get('X-Real-IP','')))
    require(h.get('Sec-Fetch-Site','same-origin') in ('','same-origin'))
    out={'Host':URL107[8:],'Accept':'application/json','Connection':'close',
         'X-Real-IP':ip,'X-Forwarded-For':ip,'X-Forwarded-Proto':'https'}
    name=names[WA]
    require(name.startswith('__Host-') and re.fullmatch('[-_a-zA-Z0-9]+',name))
    raw=readcookie48(cookies,name)
    if raw:out['Cookie']=name+'='+raw
    payload=None
    if path=='sessao107':
        require(method=='GET' and not body and origin in ('',URL107))
    else:
        require(method=='POST' and origin==URL107 and raw and
                h.get('Content-Type','').partition(';')[0].lower()=='application/json')
        csrf=h.get('X-CSRF-TOKEN','')
        require(re.fullmatch('[a-zA-Z0-9]{16,128}',csrf))
        data=json.loads(body,object_pairs_hook=unique56)
        require(type(data) is dict and all(type(v) is str for v in data.values()))
        if path=='senha107':
            require(set(data)=={'email','password'} and 1<=len(data['email'])<=254 and 1<=len(data['password'])<=256)
        else:require(set(data)=={'code'} and re.fullmatch('[0-9]{6}',data['code']))
        out.update({'Content-Type':'application/json','Origin':URL107,'X-CSRF-TOKEN':csrf})
        payload=json.dumps(data).encode()
    status,data,headers=privado107(path,payload,out)
    # Reduz a resposta a presença de sessão, etapa de verificação e CSRF.
    # Nunca entrega ao navegador o cadastro do provedor ou cookies de outro serviço.
    result={'user':bool(data.get('user')),'mfa_required':data.get('mfa_required') is True}
    if status>=400:result['status107']=status
    if data.get('csrf'):
        require(type(data['csrf']) is str and re.fullmatch('[a-zA-Z0-9]{16,128}',data['csrf']))
        result['csrf']=data['csrf']
    values=[x.split(';',1)[0] for x in headers if x.startswith(name+'=')]
    require(len(values)<=1)
    cc=None
    if values:
        value=credential(name,values[0])
        cc=name+'='+value+'; Path=/; Secure; HttpOnly; SameSite=Strict'
    if path=='sessao107' and status<400:require(result.get('csrf') and (cc or raw))
    return json.dumps(result),'json',cc
"""


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def once(s, a, b):
    check(s.count(a)==1,'Verificar marcador '+a[:52])
    return s.replace(a,b,1)


def integrate(base):
    s=base.decode()
    check('def destino107(' not in s,'A origem já foi integrada')
    def edit(name, changes, owner=None):
        nonlocal s
        tree=ast.parse(s)
        if owner:
            tree,=[c for c in tree.body if isinstance(c,ast.ClassDef) and c.name==owner]
        f,=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name==name]
        lines=s.splitlines(True)
        part=''.join(lines[f.lineno-1:f.end_lineno])
        for a,b in changes:
            part=once(part,a,b)
        s=''.join(lines[:f.lineno-1])+part+''.join(lines[f.end_lineno:])
    # Não aumentar a lista de produtos autorizados, inclusive em ORIGINS56.
    edit('form',[('ORIGIN[target]+PREFIX+action','destino107(target,action)+PREFIX+action')])
    edit('redeem103',[('origin==ORIGIN[WA]','origin==URL107')])
    edit('route103',[("app==WA and path=='identidade'","app==CONTA107 and path=='identidade'"),
                     ('origin==ORIGIN[WA]','origin==URL107')])
    edit('deniedEntryDev',[("host!=ORIGIN['whatsapp'][8:]","host!=URL107[8:]")])
    edit('logout104',[("app==WA and path=='sair104'","app==CONTA107 and path=='sair104'")])
    edit('page',[
        ('        require(app in ORIGIN and method',"""        if app==CONTA107:
            require(path in ROTAS107 and not query)
            if path in AUTENTICAR107:return nativa107(self,path,method,origin,cookies,body)
        if app==WA:require(path not in ROTAS107)
        require(app in ORIGEM107 and method"""),
        ('origin==ORIGIN[source]','origin==ORIGEM107[source]'),
        ('        if app==WA:\n','        if app==CONTA107:\n'),
        ("posted(WA),'auth'","posted(CONTA107),'auth'"),
        ("posted(WA),'back'","posted(CONTA107),'back'")], 'Access')
    edit('do_GET',[("ORIGIN.items()","ORIGEM107.items()"),
                   ("' '.join(ORIGIN.values())","' '.join(ORIGEM107.values())")], 'Endpoint')
    line,=[r for r in s.splitlines() if r.startswith('SSO91=')]
    html=ast.literal_eval(line.split('=',1)[1])
    for a,b in [('session','sessao107'),('login','senha107'),('mfa/challenge','codigo107')]:
        html=once(html,'/atendimento/'+a,'/via-conta/'+b)
    html=once(html,"'X-CSRF-TOKEN':csrf||''","'X-Conta-Prova':key,'X-CSRF-TOKEN':csrf||''")
    # A R677 também injeta duas rotas no HTML final. Mantém o status da
    # verificação para a leitura da sessão após um 422, sem repetir o código.
    html=once(html,'const res=await fetch(url,','const response107=await fetch(url,')
    status_code='if(!res.ok)throw Error(String(res.status));'
    html=once(html,status_code,"""const answer107=response107.ok?await response107.json():{};
     const res={ok:response107.ok&&!answer107.status107,status:answer107.status107||response107.status};
     """+status_code)
    html=once(html,'return await res.json()','return answer107')
    if 'state677=await send(' in s:
        edit('login',[('/atendimento/session','/via-conta/sessao107'),('/atendimento/mfa/challenge','/via-conta/codigo107')])
    check('/atendimento/' not in html and 'whatsapp-dev.' not in html,'Rota do provedor na interface')
    s=once(s,line,'SSO91='+repr(html))
    s=once(s,'class Endpoint(BaseHTTPRequestHandler):',ACCOUNT_CODE+'\nclass Endpoint(BaseHTTPRequestHandler):')
    compile(s,'conta107','exec')
    return s.encode()

TESTS = r"""
import json,re
from types import SimpleNamespace
assert not g['PROD56'] and g['ENV56']=='dev'
products=('sites','seo','agents','universidade','performance','portal','crm')
assert set(g['ENTRY_PRODUCTS_DEV'])==set(products)
assert 'conta' not in g['ORIGIN'] and 'conta' not in g['ORIGINS56']
url=g['URL107']
assert len(g['ROTAS107'])==13
session_name='__Host-imw_cliente'
session_value='f'*42
csrf='a'*40
def fake(path,payload,h):
    assert h['Host']==url[8:] and h['X-Real-IP']=='192.0.2.100'
    assert 'Authorization' not in h and 'secret' not in h.get('Cookie','')
    rc={'csrf':csrf,'not_for_browser':'test'}
    if path=='sessao107':assert not payload
    else:
        assert h['X-CSRF-TOKEN']==csrf and h['Origin']==url
        assert h['Cookie']==session_name+'='+session_value
        if path=='senha107':
            assert json.loads(payload)=={'email':'teste@example.test','password':'synthetic'}
            rc['mfa_required']=True
        else:
            assert path=='codigo107' and json.loads(payload)=={'code':'000000'}
            rc['user']={'details':'test'}
    return 200,rc,[session_name+'='+session_value+'; Path=/','other=unused']
def service(app,kind,raw):
    if (app,kind)==('whatsapp','proof') and raw==session_value:return [['U','W'],None,False]
    if (app,kind)==('portal','conta'):return ['P','O']
    if (app,kind)==('crm','federado'):return [None,'O','C']
    if (app,kind)==('whatsapp','logout') and raw==session_value:return [True]
    raise AssertionError('unexpected operation')
def denied(fn,*args):
    try:fn(*args)
    except PermissionError:return
    raise AssertionError('expected denial')
g.update(dict(P='P',U='U',W='W',O='O',C='C',names={'whatsapp':session_name},
         call=service,privado107=fake,customer103=lambda x:None,activePortal74=lambda *a:False,
         close103=lambda *a:None))
def chave(html):
    return re.search(r'name="chave" value="([0-9a-f]{64})"',html)[1]
svc=g['Access']()
svc.headers={}
orig=g['ORIGIN']
for product in products:
    site=orig[product]
    entry='entrar/'+product
    start,_,proof=svc.page(product,'entrar','GET','','','','')
    assert url+'/via-conta/'+entry in start
    body='chave='+chave(start)
    denied(svc.page,'whatsapp',entry,'POST',site,'',body,'')
    denied(svc.page,'conta','painel','GET','','','','')
    html,_,cc=svc.page('conta',entry,'POST',site,'',body,'')
    assert '/atendimento/' not in html and '/via-conta/sessao107' in html and 'X-Conta-Prova' in html
    assert 'expired677' in html and site+'/via-conta/retorno' in html
    key=chave(html)
    cookie=cc.partition(';')[0]
    assert 'Secure' in cc and 'HttpOnly' in cc and 'SameSite=Strict' in cc
    svc.headers={'X-Conta-Prova':key,'X-Real-IP':'192.0.2.100','Sec-Fetch-Site':'same-origin',
                 'Content-Type':'application/json','X-CSRF-TOKEN':csrf}
    denied(svc.page,'conta','sessao107','GET','','','','')
    result,mode,sess=svc.page('conta','sessao107','GET','',cookie,'','')
    assert mode=='json' and json.loads(result)==dict(csrf=csrf,user=False,mfa_required=False)
    assert sess.startswith(session_name+'=') and 'Domain=' not in sess
    cookie+='; '+sess.partition(';')[0]+'; secret=test'
    login=json.dumps(dict(email='teste@example.test',password='synthetic'))
    denied(svc.page,'conta','senha107','POST',site,cookie,login,'')
    denied(svc.page,'conta','senha107','POST',url,cookie,'{"admin":true}','')
    assert json.loads(svc.page('conta','senha107','POST',url,cookie,login,'')[0])['mfa_required']
    data=json.loads(svc.page('conta','codigo107','POST',url,cookie,'{"code":"000000"}','')[0])
    assert data==dict(user=True,mfa_required=False,csrf=csrf)
    denied(svc.page,'conta','confirmar','POST',orig['whatsapp'],cookie,'chave='+key,'')
    back,_,_=svc.page('conta','confirmar','POST',url,cookie,'chave='+key,'')
    denied(svc.page,'conta','sessao107','GET','',cookie,'','')
    assert site+'/via-conta/retorno' in back
    sent='chave='+chave(back)
    local=proof.partition(';')[0]
    denied(svc.page,product,'retorno','POST',orig['whatsapp'],local,sent,'')
    dest,mode,final=svc.page(product,'retorno','POST',url,local,sent,'')
    assert mode=='redirect' and dest.startswith('/') and not dest.startswith('//') and 'HttpOnly' in final
    denied(svc.page,product,'retorno','POST',url,local,sent,'')
doc,_,_=svc.page('portal','sair','POST',orig['portal'],'','','')
assert url+'/via-conta/sair104' in doc
out=svc.page('conta','sair104','POST',orig['portal'],cookie,'chave='+chave(doc),'')
assert not svc.active
print('SSO107-OK')
"""


def rehearsal(source):
    cmd="g={'__name__':'qa'}\nexec("+repr(source.decode())+",g)\n"+TESTS
    r=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
                      '--','python3','-IBu','-'],input=cmd.encode(),capture_output=True,timeout=60)
    if r.returncode or b'SSO107-OK' not in r.stdout:
        info=re.findall(rb'File "<(stdin|string)>", line ([0-9]+)',r.stderr)
        print('Ensaio',info[-6:],re.findall(rb'^([A-Za-z]+Error)',r.stderr,re.M)[-1:])
        raise RuntimeError('Verificar integração')
    print('Ensaio simulado de ida, senha, MFA, retorno, uso único e saída nos 7 produtos OK',flush=True)


def request(origin,path,status=200,body=None,headers=()):
    cmd=['curl','-qsS','--max-time','14','--noproxy','*','--resolve',origin[8:]+':443:127.0.0.1',
         '-i','--write-out','%{http_code}',origin+path]
    data='\n'.join(headers)
    check('\r' not in data and len(data.splitlines())==len(headers),'Cabeçalho inválido')
    # Não colocar provas ou cookies nos argumentos de processos.
    if headers:cmd+=['-H','@-']
    if body is not None:
        check(body.startswith(b'chave=') and len(body)==70,'Corpo inesperado')
        with __import__('tempfile').TemporaryFile() as form:
            form.write(body)
            form.seek(0)
            cmd+=['--data-binary','@/proc/self/fd/'+str(form.fileno())]
            reply=subprocess.check_output(cmd,input=data.encode(),pass_fds=(form.fileno(),),timeout=17)
    else:reply=subprocess.check_output(cmd,input=data.encode(),timeout=17)
    check(reply[-3:]==str(status).encode(),origin[8:].partition('.')[0]+' '+path+' HTTP '+reply[-3:].decode())
    header,_,doc=reply[:-3].partition(b'\r\n\r\n')
    return header.decode('latin1'),doc


def probe(ready):
    import json
    def key(doc):
        m=re.search(br'name="chave" value="([0-9a-f]{64})"',doc)
        check(m,'Sem chave de uso único')
        return m[1]
    if ready:
        redir,_=request(ACCOUNT,'/',303)
        check('https://portal-dev.imaginecomunica.com.br/via-conta/entrar' in redir,'Raiz inválida')
        for path in ('/via-conta/painel','/via-conta/entrar/outro','/atendimento/','/admin','/via-conta/entrar/seo?extra=1'):
            request(ACCOUNT,path,404)
        request(ACCOUNT,PREFIX+'sessao107',403)
        print('Rotas privadas bloqueadas e raiz conferida',flush=True)
    for p in PRODUCTS:
        origin='https://'+p+'-dev.imaginecomunica.com.br'
        path=PREFIX+'entrar/'+p
        head,doc=request(origin,PREFIX+'entrar')
        target=ACCOUNT if ready else 'https://whatsapp-dev.imaginecomunica.com.br'
        check((target+path).encode() in doc and target in head,'Confira formulário ou CSP '+p)
        if not ready:continue
        extra=['Origin: '+origin]
        payload=b'chave='+key(doc)
        h,login=request(ACCOUNT,path,200,payload,extra)
        check(b'expired677' in login and b'id="signin"' in login and b'/atendimento/' not in login and
              b'X-Conta-Prova' in login and (origin+PREFIX+'retorno').encode() in login,'Login inválido '+p)
        proof=re.search(r'(?im)^Set-Cookie: ([^;\r\n]+);',h)
        check(proof and 'HttpOnly' in h and 'Secure' in h and 'SameSite=Strict' in h,'Confira cookie de prova')
        if p=='sites':
            fields=['X-Conta-Prova: '+key(login).decode(),'Cookie: '+proof[1],'Sec-Fetch-Site: same-origin']
            hd,s=request(ACCOUNT,PREFIX+'sessao107',headers=fields)
            state=json.loads(s)
            check(set(state)=={'user','mfa_required','csrf'} and not state['user'] and not state['mfa_required']
                  and state['csrf'] and 'HttpOnly' in hd and 'Domain=' not in hd,'Sessão anônima inválida')
            print('Prova de navegador e sessão anônima protegida OK',flush=True)
        for resp in (request(ACCOUNT,path),request(ACCOUNT,path,200,payload,extra),
                     request(ACCOUNT,path,403,b'chave='+b'0'*64,['Origin: null'])):
            bad=resp[1]
            check(b'data-entry677' in bad and b'id="signin"' not in bad and b'<script' not in bad and
                  (origin+PREFIX+'entrar').encode() in bad and key(doc) not in bad,'Reinício inválido '+p)
        print('HTTPS, entrada, destino, recarga e recusa de origem OK',p,flush=True)


def check_provider(source):
    # Uma sessão anônima e descartável, sem tentativas de senha ou acesso a módulos.
    script="g={'__name__':'qa'}\nexec("+repr(source.decode())+",g)\n"+r"""
status,data,headers=g['privado107']('sessao107',None,{'Host':g['URL107'][8:],'X-Forwarded-Proto':'https','Accept':'application/json','Connection':'close'})
import re
assert status==200 and not data.get('user') and not data.get('mfa_required')
assert re.fullmatch('[a-zA-Z0-9]{16,128}',data['csrf'])
assert any(h.startswith('__Host-imw_cliente=') for h in headers)
print('ANON-OK')
"""
    p=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
                      '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=30)
    if p.returncode or b'ANON-OK' not in p.stdout:
        print('Sessão',re.findall(rb'File "<(stdin|string)>", line ([0-9]+)',p.stderr)[-5:],
              re.findall(rb'^([A-Za-z]+Error)',p.stderr,re.M)[-1:])
        raise RuntimeError('Conferir a sessão anônima no provedor privado')
    print('Adaptador da Conta, sessão anônima e CSRF OK',flush=True)


def change(path,ns,web,start,goal,old_host,new_host,enabled):
    def restart():
        ns['x'].ns['restart']()
        time.sleep(2)
        subprocess.run(['systemctl','is-active','--quiet','imagine-conta21'],check=True)
    check(path.read_bytes()==start,'Base ativa divergente')
    web.switch(old_host,new_host)
    try:
        ns['new106'](path,goal)
        restart()
        probe(enabled)
        check(path.read_bytes()==goal and web.read(web.CONF)==new_host,'Conferir versão em disco')
    except BaseException:
        try:
            if path.read_bytes()==goal:
                ns['new106'](path,start)
                restart()
        finally:
            web.switch(new_host,old_host)
        check(path.read_bytes()==start,'Conferir restauração')
        probe(not enabled)
        print('Aplicação e host anteriores restaurados e verificados')
        raise


def deploy(action):
    check(sys.flags.isolated and __debug__ and os.geteuid()==0 and HERE==Path('/var/lib/imagine-ops/conta107'),
          'Somente Dev com python3 -IB')
    check(action in ('plan','apply','verify','back'),'Ação inválida')
    check(sha((HERE/'https.py').read_bytes())==SSL_SHA and not (HERE/'__pycache__').exists()
          and not any(f.is_dir() or f.is_symlink() or f.stat().st_uid!=0 or f.stat().st_mode & 0o022 for f in HERE.iterdir()),
          'Verifique a pasta antes de continuar')
    os.umask(0o077)
    sys.path.insert(0,str(HERE))
    import https as web
    if action!='back':web.guard()
    else:
        web.trusted(HERE)
        check(sha(web.trusted(HERE/'conferir.py').read_bytes())=='2034cf13cbb571eddb32bbd09e96a961fcd3b89842baefe76834a0f255346a65',
              'Verifique o módulo de conferência')
    from conferir import ops,BASE
    ns=ops()
    x=ns['x']
    path=x.code
    check(path.resolve()==path and path.stat().st_nlink==1,'Verifique o arquivo da Conta')
    host=once(web.TLS,'    # ROTAS AUTORIZADAS',ROUTES)
    saved=HERE/'conta.before'
    vhost=HERE/'nginx.before'
    with (HERE/'lock').open('a') as f,(x.D/'lock').open('a') as lk,(BASE/'cliente52/qa/lock').open('a') as qa:
        for fd in (f,lk,qa):fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        active=path.read_bytes()
        base=web.trusted(saved).read_bytes() if saved.exists() else active
        print('Base',sha(base),flush=True)
        check(sha(base)==PRIOR,'Confirmar a revisão do painel Sites')
        candidate=integrate(base)
        print('Candidato',sha(candidate),flush=True)
        check(active in (base,candidate),'Aplicação mudou, revisar')
        installed=active==candidate
        check(web.read(web.CONF)==(host if installed else web.TLS),'Configuração divergente')
        if installed:check(saved.exists() and web.read(vhost)==web.TLS,'Verifique os backups locais')
        if action=='back':
            if installed:change(path,ns,web,candidate,base,host,web.TLS,False)
            print('Base anterior ativa. HTTPS isolado, sem tráfego dos produtos.')
            return
        x.verify(base.decode())
        check(b'def centralAdminDev(' in candidate and b'def site81(' in candidate and
              b'openPanel24' in candidate and b'auth' in candidate,'Base Dev não reconhecida')
        rehearsal(candidate)
        check_provider(candidate)
        probe(installed)
        if action=='verify':check(installed,'Ainda não instalado')
        if action=='apply' and not installed:
            for file,content in ((saved,base),(vhost,web.TLS.encode())):
                if not file.exists():
                    with file.open('xb') as out:
                        out.write(content)
                        out.flush()
                        os.fsync(out.fileno())
                check(web.trusted(file).read_bytes()==content,'Backup inválido')
            print('Backups do serviço e do host TLS conferidos',flush=True)
            change(path,ns,web,base,candidate,web.TLS,host,True)
            installed=True
        print('Imagine Conta Dev, domínio próprio ativo' if installed else 'Ensaio concluído, sem troca de origem')


if __name__=='__main__':
    try:
        deploy(sys.argv[1])
    except Exception as e:
        import traceback
        print('Linhas',[r.lineno for r in traceback.extract_tb(e.__traceback__)[-5:]])
        print(type(e).__name__,str(e)[:95] if type(e)==RuntimeError else 'Verifique a revisão antes de continuar')
        sys.exit(1)
