def versions2(pilot):
    v1['gateV']()
    safe=g['safe106']
    raw=safe(original.parent/'api.before').read_bytes()
    src=[safe(v1['prev'].parent/n).read_bytes() for n in ('api.py.before','adapter.before')]
    core,adapter=g['patch106'](*src,g['parts'])
    assert core==raw
    base=v1['valPatch'](core,v1['partsV'])
    assert base and b'valRPublic' in base
    assert safe(D.parent/'social838.before').read_bytes()==base
    old=(integrate(base),adapter)
    a,b=assemble2(*old,pV2,pilot)
    if pilot:
        org,_,user,wa,tenant,_=json.loads(safe(x.code.parent/'titular.json').read_text())
        for key,ident in {'WU':wa,'WT':tenant,'CO':org,'CU':user}.items():
            token=('@@'+key+'@@').encode()
            assert b.count(token)==1 and re.fullmatch(r'[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}',ident)
            b=b.replace(token,ident.encode())
    return old,(a,b)
def probeBridge21(code):
    """Executa o candidato isoladamente com listas vazias antes de modificar o adaptador."""
    v1['gateV']()
    org,_,user,wa,tenant,_=json.loads(g['safe106'](x.code.parent/'titular.json').read_text())
    php=code.decode()
    entry='[$op,$value,$order]=json_decode(fgets(STDIN,8192),true,8,JSON_THROW_ON_ERROR);'
    assert php.count(entry)==1 and php.count('$svc=$argv[1];')==1
    assert php.count("if($op==='admin48.notices106'){")==1
    checks=[
        ('whatsapp',g['WA'],'/app','reply21',[wa,tenant,None,[]],[[]]),
        ('whatsapp',g['WA'],'/app','sourceV2',[wa,tenant,None,[]],[{'status':'ok','items':[]}]),
        ('crm','imagine-crm-private-journey-app-1','/var/www/html','pipelineV2',[user,org,[]],[{'status':'ok','items':[]}])]
    assert g['WA']=='imagine-whatsapp-dev-app-1'
    valid=True
    for svc,container,wd,action,params,want in checks:
        if svc=='whatsapp':params[2]=int(time.time())
        assert not params[-1]
        inp=json.dumps(['admin48.'+action,params,None],separators=(',',':'))
        assert "'" not in inp
        script=php.replace('$svc=$argv[1];',"$svc='"+svc+"';").replace(entry,entry.replace('fgets(STDIN,8192)',"'"+inp+"'"))
        script=script.split("if($op==='admin48.notices106'){",1)[0]+r"""
        throw new \RuntimeException();
        }catch(\Throwable $e){
           $where=$e->getTrace()[0]['line']??0;
           $calls=array_values(array_map(fn($s)=>$s['line']??0,array_filter($e->getTrace(),fn($s)=>($s['file']??'')==='Standard input code')));
           echo json_encode([get_class($e),$e->getLine(),$calls[0]??$where,(string)$e->getCode()]);
        }
        """
        result=sp.run(['docker','exec','-i','-w',wd,container,'php','-d','display_errors=0','-d','log_errors=0'],
                     input=script.encode(),capture_output=True,timeout=40)
        try:out=json.loads(result.stdout)
        except ValueError:out=None
        if result.returncode==0 and out==want:
            print('Ponte isolada OK',action)
            continue
        valid=False
        print('Ponte isolada indisponível',action,result.returncode)
        if (type(out)==list and len(out)==4 and type(out[0])==str and re.fullmatch(r'[A-Za-z\\]{1,120}',out[0])
                and all(type(n)==int for n in out[1:3])):
            print(out[0],out[1],out[2],out[3] if re.fullmatch('[A-Z0-9]{1,5}',out[3]) else '-')
            for number in out[1:3]:
                if 1<=number<=len(script.splitlines()):
                    line=script.splitlines()[number-1]
                    print('Verificação',next((s for s in ('Meta107::dev','testChannel','channels','imw_split','tenant_id','finance78','recipient_allowlist','count($allowed)','TenantDatabase','authV2','crm_private_trials','crm_private_accounts','federated','PrincipalReference','assertConnection','socialCrmV2','socialReplies21','owner===','clock)') if s in line),'interna'))
    assert valid,'Ponte não validada'
def test2(api,probe):
    v1['gateV']()
    script="import json,time\ng={'__name__':'qa'}\nexec("+repr(api.decode())+",g)\n"
    script+="""
g['names'],g['order'],g['ids']=json.loads((g['BASE']/'config.json').read_text())
assert not g['PROD56'] and g['ENV56']=='dev'
assert 'data-valor="2.1"' in g['PAGE74'] and 'labPanel2' in g['PAGE74']
assert g['DB74'].is_file()
with g['closing'](g['con74']()) as db:
    assert db.execute('pragma quick_check').fetchone()[0]=='ok'
    k=g['owner74']()
    version,w=g['read74'](db,k)
    assert g['spaceV2'](k,w)
    out=g['view74'](db,k,w,dict(admin=False,actor='qa',acl=[]),version,False)['w']
    assert 'labV2' in out and not out['labV2']['manage'] and '_valor' not in out
    assert 'review21' in out and 'data-social-panel' in g['PAGE74']
    assert len([r for r in out['valor']['agenda'].values() if r['state']=='live' and r.get('url')])>=5
    assert len(out['valor']['agenda'])>=7 and 'marker' not in json.dumps(out['labV2'])
"""
    if probe:script+="""
assert g['enabledV2']
assert g['call']('whatsapp','admin48.reply21',[g['U'],g['W'],int(time.time()),[]])[0] in ([],{})
assert g['call']('crm','admin48.pipelineV2',[g['C'],g['O'],[]])[0]=={'status':'ok','items':[]}
assert g['call']('whatsapp','admin48.sourceV2',[g['U'],g['W'],int(time.time()),[]])[0]=={'status':'ok','items':[]}
"""
    run=g['sp'].run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21','--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=75)
    if run.returncode:
        for app,operation,n,err in re.findall(rb"(?m)^(whatsapp|crm) admin48\.(reply21|sourceV2|pipelineV2) \['[^']{1,96}', (\d+), '([A-Za-z\\]+)'",run.stdout):
            print('Adaptador',app,operation,n,err)
        print('Ensaio interrompido',re.findall(rb'line (\d+), in ([A-Za-z0-9_<>]+)',run.stderr)[-4:])
        raise RuntimeError('ensaio')
def http2():
    x.ns['health']()
    for prefix in ('agents','portal'):
        host=prefix+'-dev.imaginecomunica.com.br'
        def get(path,*args):
            return g['cmd']('curl','-qsS','--http1.1','--noproxy','*','--max-time','10','--resolve',host+':443:127.0.0.1','https://'+host+path,*args,'-w','\n%{http_code}').rsplit(b'\n',1)
        h,c=get('/social/')
        assert c==b'200' and all(s in h for s in (b'data-valor="2.1"',b'labPanel2',b'svReport',b'data-spark105'))
        for op in ('svLink','svStop','svLead','waPair','waReview','waUnlink'):
            _,c=get('/social/api','-H','Origin: https://'+host,'-H','Content-Type: application/json','--data',json.dumps(dict(op=op)))
            assert c==b'401'
        h,c=get('/contratar/' if prefix=='portal' else '/imagine-admin/')
        assert c==b'200' and b'data-avisos="R106"' in h
    commercial='comercial-dev.imaginecomunica.com.br'
    h=g['cmd']('curl','-qfsS','--noproxy','*','--max-time','10','--resolve',commercial+':443:127.0.0.1','https://'+commercial+'/servicos/gestao-de-redes-sociais/')
    assert b'data-social="imagine-social-commercial-2026-12-23-v1"' in h
    print('HTTPS, avisos e bloqueios anônimos verificados')
def release2(mode,pilot=False):
    assert mode in ('status','plan','apply','verify','back') and type(pilot)==bool
    old,new=versions2(pilot)
    paths=[x.code,x.php]
    backups=[D/'api.before',D/'adapter.before']
    snap=lambda:tuple(f.read_bytes() for f in paths)
    active=snap()
    assert active in (old,new),'Revisão divergente'
    print('Ativa','1.0' if active==old else '2.1','Modo','piloto' if pilot else 'desligado')
    def restore():
        v1['gateV']()
        assert tuple(g['safe106'](f).read_bytes() for f in backups)==old
        here=snap()
        assert all(h in (a,b) for h,a,b in zip(here,old,new))
        for path,target,live in zip(paths,old,here):
            if live!=target:g['new106'](path,target)
        x.ns['restart']();x.ns['health']()
        assert snap()==old
        print('Código anterior restaurado. Dados preservados.')
    if mode=='status':return
    if mode=='back':
        if active==new:restore()
        return
    if active==new or mode=='verify':
        assert active==new
        test2(new[0],pilot);http2();print('SOCIAL 2.1 VERIFICADO');return
    x.verify(new[0].decode());x.phpcheck(new[1])
    test2(new[0],False)
    if pilot:probeBridge21(new[1])
    print('PLANO SOCIAL 2.1 OK',flush=True)
    if mode=='plan':return
    for path,raw in zip(backups,old):
        if not path.exists():
            with path.open('xb') as f:
                f.write(raw);f.flush();os.fsync(f.fileno())
        assert g['safe106'](path).read_bytes()==raw
    v1['gateV']()
    assert snap()==old
    try:
        if pilot:
            g['new106'](x.php,new[1])
            test2(new[0],True)
        assert snap()==(old[0],new[1])
        g['new106'](x.code,new[0])
        x.ns['restart']();time.sleep(2)
        http2();test2(new[0],pilot)
        assert snap()==new
    except BaseException:
        restore()
        raise
    print('SOCIAL 2.1 ATIVO')
with (x.D/'lock').open('a') as l,(D.parent/'cliente52/qa/lock').open('a') as j:
    for fd in (l,j):fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    try:
        release2(sys.argv[1],True)
    except Exception as e:
        for t in traceback.extract_tb(e.__traceback__)[-6:]:print(Path(t.filename).name,t.name,t.lineno)
        print(type(e).__name__);sys.exit(1)
