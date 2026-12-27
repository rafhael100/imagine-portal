"""Dev | Entrada da central a partir do Portal. Sem credenciais no navegador além dos cookies nativos HttpOnly."""
from pathlib import Path
import os,sys,hashlib,runpy,inspect,traceback,textwrap

def whatsapp130(g):
    import re
    from html import escape
    assert not g['PROD56'] and g['ENV56']=='dev' and g['WA']=='whatsapp'
    wa='whatsapp'
    portal='portal'
    origins=g['ORIGIN']
    root=g['ROOT']
    proof='__Host-imagine-central130'
    require=g['require']
    digest=g['digest']
    cookie=g['cookie']
    original=g['tools90']
    before=g['Access'].page
    def links():
        return dict(original(),whatsapp=origins[wa]+root+'central')
    def stop(msg):
        doc,n=g['goodbye104']('Imagine WhatsApp',msg)
        doc=doc.replace('/contratar/#entrar','/contratar/#aplicativos').replace('Voltar ao login','Voltar ao Portal')
        return doc,n,cookie(proof,'',0)
    def bridge(target,path,key):
        doc,n=g['form'](target,path,key,'Imagine WhatsApp',True)
        require('action="'+origins[target]+root+path+'"' in doc)
        return doc.replace('Abrindo o Imagine Portal','Conferindo a Imagine Conta').replace('Vou levar você ao seu espaço.','Vou conferir o acesso à sua central.'),n
    def active(svc,idx,binding):
        current=svc.active.get((portal,idx))
        require(current and current[0]>g['clock']() and digest(current[1])==binding)
        return current
    def native(name,value):
        # O provedor responde pelo mesmo usuário, empresa e sessão autenticada.
        # Só consultamos a operação de sessão local já existente.
        status,data,headers=g['privado107']('sessao107',None,{'Host':g['URL107'][8:],'Cookie':name+'='+value,
                'X-Forwarded-Proto':'https','Accept':'application/json','Connection':'close'})
        require(status==200 and isinstance(data,dict) and 'user' in data)
        return data,[h.split(';',1)[0] for h in headers if h.startswith(name+'=')]
    def matches(data):
        return ((data.get('user') or {}).get('id')==g['U'] and (data.get('current') or {}).get('id')==g['W']
                and data['current'].get('role')=='owner' and not data.get('platform_operator') and not data.get('platform_enrollment'))
    def flow(svc,app,path,method,origin,cookies,body,query):
        require(not query)
        if (app,path)==(wa,'central'):
            require(method=='GET' and not body)
            rand=g['token']()
            ticket=svc.save(75,'init130',portal,digest(rand))
            return (*bridge(portal,'abrir-central',ticket),cookie(proof,rand,125))
        require(method=='POST' and re.fullmatch(r'chave=[a-f0-9]{64}',body))
        require(svc.headers.get('Content-Type','').partition(';')[0]=='application/x-www-form-urlencoded')
        if (app,path)==(portal,'abrir-central'):
            require(origin==origins[wa])
            chk,=svc.pop(body[6:],'init130',portal)
            owner=g['activePortal74'](svc,cookies)
            if not owner:
                return '/contratar/#aplicativos','redirect',None
            idx=digest(owner[0])
            current=svc.active[portal,idx]
            ticket=svc.save(40,'return130',wa,chk,idx,digest(current[1]))
            return (*bridge(wa,'receber-central',ticket),None)
        require(app==wa and path=='receber-central' and origin==origins[portal])
        chk,idx,binding=svc.pop(body[6:],'return130',wa)
        require(digest(g['credential'](proof,cookies))==chk)
        current=active(svc,idx,binding)
        name=g['names'][wa]
        require(name.startswith('__Host-') and re.fullmatch(r'[-_a-zA-Z0-9]+',name) and name!=proof)
        if any(x.strip().partition('=')[0]==name for x in cookies.split(';')):
            old=g['credential'](name,cookies)
            session,_=native(name,old)
            if session.get('mfa_required') or (session['user'] is not None and not matches(session)):
                return stop('Há outro acesso em uso na central. Para proteger as duas contas, conclua ou encerre esse acesso antes de continuar pelo Portal.')
        session,issued=native(name,current[1])
        require(matches(session) and len(issued)==1)
        fresh=g['credential'](name,issued[0])
        link,_,lab=g['call'](wa,'proof',fresh)
        actor=g['call'](portal,'conta',None)
        require(not lab and link[:2]==[g['U'],g['W']] and actor[:2]==[g['P'],g['O']] and (link,actor)==current[2])
        require(active(svc,idx,binding)==current)
        # Cabeçalho restrito ao host nativo. Mantém a sessão e a revogação do provedor.
        return '/','redirect',[cookie(proof,'',0),name+'='+fresh+'; Path=/; Secure; HttpOnly; SameSite=Strict']
    def page(svc,app,path,method,origin,cookies,body,query):
        if (app,path) not in ((wa,'central'),(portal,'abrir-central'),(wa,'receber-central')):
            return before(svc,app,path,method,origin,cookies,body,query)
        svc.deadline=g['clock']()+60
        svc.expire()
        try:return flow(svc,app,path,method,origin,cookies,body,query)
        except Exception:
            return stop('Não foi possível confirmar a sessão e a empresa vinculada. Volte ao Portal e escolha WhatsApp novamente.')
    g['tools90']=links
    g['Access'].page=page

def patch130(src,picture):
    marker='    native129(globals())\n'
    assert src.count(marker)==1 and 'def whatsapp130(' not in src
    return src.replace(marker,marker+textwrap.indent(inspect.getsource(whatsapp130)+'\nwhatsapp130(globals())\n','    '),1)

def check130(g):
    import re
    original=g.copy()
    try:
        wa='whatsapp'
        portal='portal'
        url=g['ORIGIN']
        key=g['token']()
        raw=g['token']()
        issued=g['token']()
        cookie='__Host-sample'
        old=g['token']()
        s=g['Access']()
        s.headers={'Content-Type':'application/x-www-form-urlencoded'}
        g.update(U='user',W='tenant',P='person',O='org',names={wa:cookie})
        ok=dict(user=dict(id='user'),current=dict(id='tenant',role='owner'))
        def me(path,body,heads):
            assert path=='sessao107' and not body
            value=g['credential'](cookie,heads['Cookie'])
            return 200,ok if value==raw else dict(user=dict(id='other')),[cookie+'='+issued+'; HttpOnly']
        def service(app,op,value):
            if (app,op)==(portal,'conta'):return ['person','org']
            assert (app,op)==(wa,'proof') and value in [raw,issued]
            return [['user','tenant'],'QA',False]
        g.update(privado107=me,call=service)
        current=(g['clock']()+470,raw,(['user','tenant'],['person','org']),None)
        index=portal,g['digest'](key)
        s.active[index]=current
        assert g['tools90']()[wa]==url[wa]+'/via-conta/central'
        def code(h):
            assert not any(x in h for x in (key,raw,issued))
            return 'chave='+re.search(r'name="chave" value="([0-9a-f]{64})"',h)[1]
        def start():
            h,n,c=s.page(wa,'central','GET','','','','')
            assert 'HttpOnly' in c and 'SameSite=Strict' in c
            return code(h),c.partition(';')[0]
        def approve(b,token=key):
            return s.page(portal,'abrir-central','POST',url[wa],g['AUTH']+'='+token,b,'')
        def go():
            msg,c=start()
            doc,n,cc=approve(msg)
            assert cc is None
            return code(doc),c
        def finish(b,c,origin=url[portal]):
            return s.page(wa,'receber-central','POST',origin,c,b,'')
        def denied(r):
            assert r[1]!='redirect' and issued not in str(r) and raw not in str(r)
        b,c=go()
        dest,n,cc=finish(b,c)
        assert n=='redirect' and dest=='/' and cc[1].startswith(cookie+'='+issued+';') and all(a in cc[1] for a in ['Secure','HttpOnly','SameSite=Strict','Path=/']) and 'Domain=' not in cc[1]
        denied(finish(b,c))
        print('CHECK Portal e central vinculada, uso unico OK')
        b,c=go()
        denied(finish(b,c+'; '+cookie+'='+old))
        b,c=go()
        denied(finish(b,''))
        denied(finish(*go(),origin=url['crm']))
        b,c=go()
        s.active.pop(index)
        denied(finish(b,c))
        assert approve(start()[0])[0]=='/contratar/#aplicativos'
        s.active[index]=current
        b,c=go()
        s.active[index]=(g['clock']()-1,*current[1:])
        denied(finish(b,c))
        s.active[index]=current
        for wrong in [dict(ok,current=dict(role='owner',id='different')),dict(ok,platform_operator=True),dict(ok,current=dict(role='agent',id='tenant'))]:
            g['privado107']=lambda *args:(200,wrong,[cookie+'='+issued])
            denied(finish(*go()))
        print('CHECK sessao, origem, empresa, perfil e conflito OK')
    finally:g.update(original)
    assert 'product127' in g['PAGE74'] and 'product127' in g['agentView2612'] and 'function open126' in g['PAGE80']
    assert all('consumo' in g[k].names for k in ('SitesClienteDev','SeoClienteDev'))

if __name__=='__main__':
    try:
        assert sys.flags.isolated and __debug__ and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
        def approved(n,digests):
            p=Path.cwd()/('r'+str(n)+'.py')
            assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
            assert hashlib.sha256(p.read_bytes()).hexdigest() in digests
            return runpy.run_path(str(p))
        a=approved(126,{'b9e72736262c3fc40b979fa802f0ea8850111466407ec0efe2bf866c35ac08d4'})
        b=approved(127,{'b1dd9748a7906b3749f2cf0471f345a7a6a407c06b53e6940658cc593aee171e','e5106c91f1138eb8c57e485957b913de3c19bc9787d3db19b9220dcccb0d6228'})
        c=approved(129,{'aa0243d8e8055a36dfcd409432f8322488c583612b0eb7c13daa167ed6d2939c'})
        def prior(s,p):return c['patch129'](b['patch127'](a['patch126'](s,p),p),p)
        a['deploy'](sys.argv[1],130,prior,patch130,check130)
        print('R130',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)
