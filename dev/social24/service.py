_create24,_view24=create74,view74

def space24(k,net,phase):
    return 'social24:'+k+':'+net+':'+phase

def store24(d,key,doc,exp):
    d.execute('insert or replace into links74 values(?,?,?)',(key,exp,protect53(key,doc)))

def load24(d,key):
    row=d.execute('select data from links74 where k=? and exp>?',(key,now48())).fetchone()
    must74(row,'Esta etapa expirou. Inicie a conexão novamente.',409)
    return reveal53(key,row[0])

def same24(d,k,v):
    d.execute('begin immediate')
    must74(read74(d,k)[0]==v,'O projeto mudou. Atualize a página e confira os canais.',409)

def apply24(d,k,w,a,b,op,net):
    must74(live74(w),'O serviço precisa estar ativo.',403)
    must74(type(net) is str and net in scopes24,'Canal indisponível.',404)
    row=valRData(w).setdefault('channels24',{}).setdefault(net,{})
    if op=='triage24':
        check74(a,'aprovar')
        state=b.get('stage')
        must74(row.get('request') and state in ('checking','correction'),'Confira o pedido.')
        req=row['request']
        must74(req['stage']!=state,'Esta etapa já está registrada.',409)
        req.update(stage=state,at=now48(),note=value74(b,'note',240))
        return net
    must74(not a['admin'] and k==owner74(),'Apenas o titular desta marca pode realizar a operação.',403)
    if op=='withdraw24':
        must74(b.get('confirm')=='yes' and row.get('request'),'Confirme a solicitação que deseja retirar.')
        del row['request']
        return net
    if op=='request24':
        prev=row.get('request',{})
        must74(not row.get('bound'),'Este canal já tem um destino. Confira o vínculo.',409)
        must74(not prev or prev['stage']=='correction','Já existe um pedido para este canal.',409)
        must74(b.get('confirm')=='yes','Confirme o pedido de avaliação.')
        name=value74(b,'destination',110)
        locality=value74(b,'location',100,net=='linkedin')
        must74(not any(x in name+locality for x in ['://','?','@','\\','\n','\r']),'Informe apenas o nome da página ou da unidade e a cidade.')
        row['request']=dict(name=name,place=locality if net=='google' else '',stage='requested',at=now48(),note='')
        return net
    flow,temp,active=[space24(k,net,p) for p in ('flow','temp','live')]
    if op=='unlink24':
        must74(b.get('confirm')=='yes','Confirme a desconexão local.')
        d.execute('delete from flows74 where k=?',(flow,))
        d.execute('delete from links74 where k in (?,?,?)',(flow,temp,active))
        for n in ('bound','choices','limit','proof'):row.pop(n,None)
        return net
    cfg=config24(k,net)
    must74(cfg,'A conexão depende da liberação do aplicativo e do canal para esta marca.',403)
    brand=digest(w['brand'].get('name',''))
    proof=digest(json.dumps([a['csrf'],k,brand,net,callback24(net),cfg['rev']]))
    if op=='begin24':
        must74(b.get('confirm')=='yes','Revise o acesso solicitado.')
        state='s24-'+net+'-'+secrets24.token_urlsafe(32)
        verifier=secrets24.token_urlsafe(48)
        params=dict(client_id=cfg['client'],redirect_uri=callback24(net),response_type='code',state=state,scope=' '.join(sorted(scopes24[net])))
        if net=='google':
            params.update(access_type='online',prompt='select_account consent',code_challenge_method='S256',
                      code_challenge=base24.urlsafe_b64encode(hash24.sha256(verifier.encode()).digest()).decode().rstrip('='))
        d.execute('delete from flows74 where k=?',(flow,))
        d.execute('insert into flows74 values(?,?,?,?)',(digest(state),flow,proof,now48()+600))
        store24(d,flow,dict(verifier=verifier),now48()+600)
        row.pop('choices',None)
        d.execute('delete from links74 where k=?',(temp,))
        return dict(go=authURL24[net]+'?'+parse24.urlencode(params))
    if op=='callback24':
        state=value74(b,'state',140)
        must74(d.execute('delete from flows74 where state=? and k=? and proof=? and exp>?',
                         (digest(state),flow,proof,now48())).rowcount==1,'Conexão expirada ou iniciada em outra sessão.',403)
        verifier=load24(d,flow)['verifier']
        d.execute('delete from links74 where k=?',(flow,))
        d.commit()
        must74(not b.get('cancelled'),'Autorização cancelada. Os vínculos anteriores foram preservados.',409)
        grant=exchange24(net,cfg,value74(b,'code',4096),verifier)
        destinations=discover24(net,cfg,grant)
        if row.get('bound'):
            destinations=[item for item in destinations if item['key']==row['bound']['key']]
        must74(destinations,'Nenhum destino compatível para esta marca. Confira a conta e as permissões.',403)
        same24(d,k,b.get('v'))
        limit=min(now48()+600,grant['until'])
        must74(limit>now48(),'A autorização expirou.',409)
        store24(d,temp,dict(grant,proof=proof),limit)
        row.update(choices=destinations,limit=limit,proof=proof)
        return net
    if op in ('choose24','check24'):
        checking=op=='check24'
        bound=row.get('bound',{})
        key=bound.get('key') if checking else value74(b,'destination',64)
        grant=load24(d,active if checking else temp)
        if not checking:
            must74(b.get('confirm')=='yes' and grant.get('proof')==proof and key in [x['key'] for x in row.get('choices',[])],
                   'Selecione um destino da lista para esta sessão.',403)
            must74(not bound or key==bound['key'],'Desconecte o destino anterior antes de trocar de página ou unidade.',409)
        else:must74(bound.get('brand')==brand,'A marca foi alterada. Reconecte o canal.',409)
        must74(grant['rev']==cfg['rev'] and key in cfg['allowed'],'A autorização mudou. Confira os canais.',403)
        d.commit()
        found=next((x for x in discover24(net,dict(cfg,allowed=[key]),grant) if x['key']==key),None)
        same24(d,k,b.get('v'))
        if checking and not found:
            bound['invalid']=True
            return net
        must74(found and grant['until']>now48(),'A plataforma não confirmou este destino. Verifique seu acesso.',403)
        grant.pop('proof',None)
        store24(d,active,grant,grant['until'])
        d.execute('delete from links74 where k=?',(temp,))
        row['bound']=dict(found,brand=brand,verified=now48(),exp=grant['until'],rev=cfg['rev'])
        for n in ('choices','limit','proof','request'):row.pop(n,None)
        return net
    raise Err74('Operação indisponível.',404)

def create74(d,k,w,a,b,op):
    if op not in ('withdraw24','request24','triage24','unlink24','begin24','callback24','choose24','check24'):
        result=_create24(d,k,w,a,b,op)
        # Only retire Social 2.4 authorizations after a successful cancellation.
        if op=='cancel' and not w.get('enabled') and w.get('_valor',{}).get('channels24'):
            for provider in scopes24:
                keys=[space24(k,provider,phase) for phase in ('flow','temp','live')]
                d.execute('delete from flows74 where k=?',(keys[0],))
                d.execute('delete from links74 where k in (?,?,?)',keys)
            w['_valor'].pop('channels24',None)
        return result
    try:return apply24(d,k,w,a,b,op,b.get('id'))
    except Err74:raise
    except Exception:raise Err74('Não foi possível confirmar o acesso. Confira a conta e tente mais tarde.',502) from None

def view74(d,k,w,a,v,finance):
    result=_view24(d,k,w,a,v,finance)
    out=result['w']
    if finance or not out['active']:return result
    cards=out['channels24']={}
    brand=digest(w['brand'].get('name',''))
    for net in scopes24:
        c=config24(k,net)
        record=w.get('_valor',{}).get('channels24',{}).get(net,{})
        card=cards[net]=dict(ready=bool(c),linked=False,canPublish=False)
        if record.get('request'):card['request']=copy74.deepcopy(record['request'])
        bound=record.get('bound')
        if bound:
            card['bound']={n:bound[n] for n in ('key','name','place','verified','exp')}
            card['linked']=bool(c and c['rev']==bound['rev'] and bound['key'] in c['allowed'] and bound['brand']==brand
                 and not bound.get('invalid') and bound['exp']>now48() and d.execute('select 1 from links74 where k=? and exp>?',
                   (space24(k,net,'live'),now48())).fetchone())
        if c and not a['admin'] and a.get('csrf') and record.get('choices') and record.get('limit',0)>now48():
            proof=digest(json.dumps([a['csrf'],k,brand,net,callback24(net),c['rev']]))
            if record.get('proof')==proof:card.update(choices=copy74.deepcopy(record['choices']),limit=record['limit'])
    return result
