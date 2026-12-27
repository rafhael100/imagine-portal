"""Componente do serviço da Conta. O Admin usa a identidade da equipe já cadastrada."""
if PROD56 or ENV56!='dev' or CENT48!='agents':raise RuntimeError('Exclusivo do Imagine Admin Dev')
ADMIN110='https://admin-dev.imaginecomunica.com.br'
AUTH110='admin110'
NATIVE110=URL48[CENT48]+PATH48
HOME48=ADMIN110+PATH48
STATE110='__Host-ImagineAdminVolta110'
TARGETS110={k for k in PROJECT48 if re.fullmatch('[a-z]{2,24}',k)}
DEST110={'abrir='+k for k in TARGETS110}

def vinculo110(db,ctx,method,route,query,body,origin,headers,u,s):
    # Agentes hospeda os módulos nativos e tem seu próprio cookie. A sessão principal
    # só é consultada na origem do Admin. Nenhuma credencial passa entre domínios.
    if ctx.app!=CENT48:return
    principal=ctx.login110==AUTH110
    if not route and method=='GET':
        if principal:
            if query=='projeto=agents':return 303,HOME48+'?abrir=agents','redirect',None
            if query and query not in DEST110:return 303,HOME48,'redirect',None
            return
        if query=='projeto=agents':
            if s:
                must48(permits48(u,CENT48,'consultar'))
                return
            query='vincular110=agents'
        if query.startswith('vincular110='):
            dest=query[len('vincular110='):]
            must48(dest in TARGETS110|{'inicio'})
            raw=token()
            key=IAM.ticket('partida110',digest(raw),ctx.device,dest)
            return 200,*exchange48(HOME48+'vinculo110',{'key':key}),cookie(STATE110,raw,80)
        nextq=query if query in DEST110 else ''
        return 303,HOME48+('?'+nextq if nextq else ''),'redirect',None
    if route not in ('vinculo110','retorno110'):return
    must48(not query and method=='POST' and headers.get('Content-Type')=='application/x-www-form-urlencoded')
    must48(len(body)<=120)
    f=one24(body)
    must48(set(f)=={'key'})
    if principal:
        must48(route=='vinculo110' and origin==URL48[CENT48])
        browser,device,dest=IAM.take(f['key'],'partida110')
        must48(ctx.device==device)
        if not s:return 303,HOME48+('' if dest=='inicio' else '?abrir='+dest),'redirect',None
        key=IAM.ticket('volta110',s['id'],browser,device,dest)
        return 200,*exchange48(NATIVE110+'retorno110',{'key':key}),None
    must48(route=='retorno110' and origin==ADMIN110)
    sid,browser,device,dest=IAM.take(f['key'],'volta110')
    IAM.purge()
    parent=IAM.sess.get(sid)
    must48(parent and device==ctx.device==parent['agent'] and browser==digest(readcookie48(ctx.cookies,STATE110)))
    person=pick48(db,'id',parent['uid'])
    must48(person and person['status']=='Ativo' and person['version']==parent['version'])
    if s and s['id']!=sid:
        IAM.close(s['id'])
    old=parent.get('linked110')
    if old:IAM.links.pop((CENT48,old),None)
    value=token()
    parent['linked110']=digest(value)
    IAM.links[CENT48,digest(value)]=sid
    addr=HOME48+('' if dest=='inicio' else '?abrir='+dest)
    return 303,addr,'redirect',cookie(SID48,value,max(1,parent['limit']-now48()))
