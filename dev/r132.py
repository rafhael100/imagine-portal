"""Dev | Retorno à interface de atendimento que usa o provedor nativo da Conta."""
from pathlib import Path
import os,sys,hashlib,runpy,inspect,traceback

def patch132(s,pic):
    start=s.index('    def whatsapp130(g):')
    a="return '/','redirect',[cookie(proof,'',0),name+'='+fresh"
    assert s.count(a)==1 and s.index(a)>start
    return s.replace(a,a.replace("return '/'","return '/entrar'"))

def check132(g):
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
        assert n=='redirect' and dest=='/entrar' and cc[1].startswith(cookie+'='+issued+';') and all(a in cc[1] for a in ['Secure','HttpOnly','SameSite=Strict','Path=/']) and 'Domain=' not in cc[1]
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
        a['deploy'](sys.argv[1],132,prior130,patch132,check132)
        print('R132',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)
