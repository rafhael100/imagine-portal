"""Entrada da equipe na Conta Dev. Os símbolos do serviço são fornecidos pela montagem."""

FATOR_COOKIE_DEV='__Host-ImagineEtapaAdmin'
FATOR_TTL_DEV=180
FATOR_KIND_DEV='admin-second-dev'


def adminFactorsDev(db,ctx,b):
    must48(not PROD56 and ENV56=='dev' and ctx.app==CENT48)
    _,logged=IAM.lookup(db,ctx.app,readcookie48(ctx.cookies),ctx.device,False)
    must48(not logged)
    act=b['act']
    if act=='adminPasswordDev':
        must48(set(b)-{'csrf'}=={'act','email','password'})
        email=email48(b['email'])
        ctx.actor=email
        ctx.attempt(db,email)
        pwd=b['password']
        must48(type(pwd) is str and 0<len(pwd.encode())<=72)
        user=pick48(db,'email',email)
        must48(user and user['status']=='Ativo')
        if user['id']==ROOT48:
            binding=json.loads(user['bind'])
            must48(wa48('passwordDev',binding,pwd,ctx.ip)==binding)
        else:
            expected=user['pass']
            must48(hmac.compare_digest(password48(pwd,expected.split('$')[0]),expected))
        # A senha nunca integra a prova, o cookie ou o estado do desafio.
        browser=token()
        proof=IAM.ticket(FATOR_KIND_DEV,user['id'],user['version'],user['bind'],
                         ctx.device,ctx.ip,digest(browser),ttl=FATOR_TTL_DEV)
        ctx.set=cookie(FATOR_COOKIE_DEV,browser,FATOR_TTL_DEV)
        return dict(proof=proof,expiresIn=FATOR_TTL_DEV)

    must48(act in ('adminCodeDev','adminCancelDev'))
    proof=b.get('proof')
    browser=readcookie48(ctx.cookies,FATOR_COOKIE_DEV)
    must48(type(proof) is str and re.fullmatch('[a-f0-9]{64}',proof) and browser)
    uid,version,original,device,addr,marker=IAM.take(proof,FATOR_KIND_DEV)
    must48(ctx.device==device and ctx.ip==addr and hmac.compare_digest(marker,digest(browser)))
    if act=='adminCancelDev':
        ctx.set=cookie(FATOR_COOKIE_DEV,'',0)
        return dict(cancelled=True)
    must48(set(b)-{'csrf'}=={'act','code','proof'})
    code=b['code']
    must48(type(code) is str and re.fullmatch('[0-9]{6}',code))
    # Serializar a leitura da versão e a confirmação para não aceitar uma revogação concorrente.
    if not db.in_transaction:db.execute('begin immediate')
    user=pick48(db,'id',uid)
    must48(user and user['version']==version and user['status']=='Ativo' and user['bind']==original)
    ctx.actor=user['email']
    if uid==ROOT48:
        binding=json.loads(original)
        must48(bound48()==binding)
        must48(wa48('finishDev',binding,code,ctx.ip)==binding)
    else:
        verify48(db,ctx,user,code)
    return begin48(db,ctx,user)
