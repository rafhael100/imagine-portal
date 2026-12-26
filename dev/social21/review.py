"""Aprovação de versão em resposta à mídia do piloto. Desligada para envios por padrão."""
import hashlib as hash21, secrets as random21

def signature21(db,k,p):
    names=('id','title','text','alt','media','format','channel','target','rev','at','when')
    data={n:p.get(n) for n in names}
    media=[]
    for mediaID in p['media']:
        file=db.execute('select typ,bin from files74 where k=? and id=?',(k,mediaID)).fetchone()
        must74(file,'Mídia indisponível.',409)
        mime,blob=file
        must74(mime in ('image/jpeg','image/png','image/webp','video/mp4','video/webm') and 0<len(blob)<=5242880,
               'Confira o formato da mídia e o limite de 5 MB. Revise a arte ou use o Portal.',422)
        media.append([mime,hash21.sha256(blob).hexdigest(),len(blob)])
    data['files']=media
    return hash21.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest(),media

def text21(p,code):
    channels='Instagram e Facebook' if p['channel']=='Ambos' else p['channel']
    return '\n'.join(['Imagine Social · '+p['title']+' · v'+str(p['rev']),p['format']+' · '+channels,
        'Destino '+p['target']+' · '+str(len(p['media']))+' arquivo(s)',
        p['at'][8:10]+'/'+p['at'][5:7]+'/'+p['at'][:4]+' às '+p['at'][11:]+' (Brasília)',
        '',p['text'],'Texto alternativo · '+p.get('alt',''),'',
        'Confira os arquivos, a legenda, as redes e o horário. Para aceitar esta versão no Dev, abra o link e envie a mensagem APROVADO já preenchida.',
        'https://wa.me/'+pilotPhone21+'?text=APROVADO%20'+code,
        'Se houver uma única peça em análise, você também pode enviar REVISAR '+code+' e depois responder APROVADO em até 10 minutos.',
        'Para pedir uma revisão, envie AJUSTES '+code+' no mesmo número.'])

def allowed21(k,w,p):
    return (enabledV2 and spaceV2(k,w) and w['target']==p['target'] and p['when']>now48()
            and p['status']=='Em aprovação' and not p['approved'] and p['media']
            and not any(v['post']==p['id'] for v in w.get('_valor',{}).get('agenda',{}).values()))


def prepare21(d,k,w,a,b):
    must74(enabledV2 and manageV2(a) and spaceV2(k,w),'Acesso restrito ao titular do piloto.',403)
    p=pick74(w['posts'],b.get('id'))
    must74(allowed21(k,w,p) and type(b.get('version'))==int and p['rev']==b['version']
           and b.get('confirm')=='yes','Revise a peça e confirme o preparo.',409)
    h=valRData(w)
    reviewer=h.get('reviewer21',{}).get('bound')
    must74(reviewer,'O cliente deve vincular o WhatsApp em Aprovações.',409)
    tickets=h.setdefault('reviews21',{})
    sig,media=signature21(d,k,p)
    must74(sig not in tickets and len(tickets)<100,'Já existe um pedido. Para alterar, crie uma nova versão.',409)
    at=now48()
    tickets[sig]=dict(post=p['id'],rev=p['rev'],issued=at,until=min(p['when'],at+86400),
                      state='waiting',reviewer=reviewer,code=random21.token_hex(10).upper(),files=media)
    valRLog(h,a['actor'],'waReview',sig,dict(post=p['id'],version=p['rev']))
    message74(p,'Imagine','Pedido para WhatsApp preparado. O compartilhamento e a entrega ainda não foram confirmados.')
    return p['id']

def enroll21(k,w,a,b,op):
    must74(not a['admin'] and spaceV2(k,w) and enabledV2 and b.get('confirm')=='yes','Vínculo exclusivo do titular no Portal.',403)
    h=valRData(w)
    if op=='waUnlink':
        h.pop('reviewer21',None)
        for s in h.get('flow2',{}).get('sources',{}).values():s.setdefault('off',now48())
        for t in h.get('reviews21',{}).values():
            if t['state']=='waiting':t['state']='expired'
    else:
        prev=h.get('reviewer21',{})
        must74(not prev.get('bound') and prev.get('until',0)<=now48(),'Já existe um vínculo ou código em aberto.',409)
        raw=str(b.get('mobile',''))
        must74(re.fullmatch(r'[+0-9 ()-]{10,24}',raw),'Informe o celular com DDD.')
        number=re.sub('[^0-9]','',raw)
        if len(number) in (10,11):number='55'+number
        must74(re.fullmatch('55[1-9][0-9](?:9[0-9]|[6-9])[0-9]{7}',number),'Confira o WhatsApp brasileiro com DDD.')
        # Algumas contas brasileiras ainda utilizam o identificador sem o nono dígito.
        variants=[number]
        if len(number)==13:variants.append(number[:4]+number[5:])
        h['reviewer21']=dict(code=random21.token_hex(16).upper(),issued=now48(),until=now48()+600,
                            senders=[hash21.sha256(n.encode()).hexdigest() for n in variants])
    valRLog(h,a['actor'],op,'WhatsApp',{})
    return ''

def consume21(db,k,w,sig,receipt):
    history=w['_valor']
    ticket=history['reviews21'][sig]
    if ticket['state']!='waiting' or history.get('reviewer21',{}).get('bound')!=ticket['reviewer']:return False
    p=pick74(w['posts'],ticket['post'])
    if not allowed21(k,w,p) or now48()>=ticket['until'] or p['rev']!=ticket['rev'] or signature21(db,k,p)[0]!=sig:
        ticket['state']='expired'
        return True
    if receipt.get('key')!=sig or receipt.get('reviewer')!=ticket['reviewer']:return False
    kind=receipt.get('state')
    if kind not in ('approve','changes'):return False
    at,proof=receipt.get('at'),receipt.get('proof')
    if (type(at)!=int or not ticket['issued']<=at<=now48() or at>=ticket['until']
        or not isinstance(proof,str) or not re.fullmatch('[0-9a-f]{64}',proof)
        or any(i.get('proof')==proof for i in history['reviews21'].values())):return False
    # Exatamente a mesma transição do Portal. Nenhuma chamada de publicação.
    edit74(w,dict(id=p['id'],version=p['rev'],text='Ajustes solicitados pelo WhatsApp.'),kind,dict(admin=False))
    ticket.update(state='accepted' if kind=='approve' else 'changes',proof=proof,at=at)
    message74(p,'Cliente','Aprovação expressa pelo WhatsApp.' if kind=='approve' else 'Revisão pedida pelo WhatsApp.')
    valRLog(history,'WhatsApp · aprovador vinculado',kind,sig,dict(post=p['id'],version=p['rev'],proof=proof,at=at))
    return True

def poll21(remote=None):
    if PROD56 or ENV56!='dev' or not enabledV2:return
    k=owner74()
    with closing(con74()) as db:
        v,w=read74(db,k)
        if not spaceV2(k,w):return
        h=w.get('_valor',{})
        pair=h.get('reviewer21',{})
        tickets=h.get('reviews21',{})
        pending=[[s,t['issued'],t['until'],t['code'],t['reviewer']] for s,t in tickets.items() if t['state']=='waiting']
        if not pending and (not pair.get('code') or pair['until']<=now48()):return
        eligible=[t for t in pending if t[2]>now48()]
        if pair.get('code') and pair['until']>now48():
            eligible.append(['pair',pair['issued'],pair['until'],pair['code'],''])
        answers=(remote or call)(WA,'admin48.reply21',[U,W,now48(),eligible,pair.get('senders',[])])[0] if eligible else {}
        if answers==[]:answers={}
        if not isinstance(answers,dict):return
        with db:
            db.execute('begin immediate')
            if read74(db,k)[0]!=v:return
            changed=False
            bind=answers.get('pair',{})
            if (pair.get('code') and pair['until']>now48() and bind.get('state')=='bound' and bind.get('sender') in pair['senders']
                and re.fullmatch('[a-f0-9]{64}',bind.get('reviewer','')) and pair['issued']<=bind['at']<pair['until']):
                h['reviewer21']=dict(bound=bind['reviewer'],at=bind['at'],senders=[bind['sender']])
                valRLog(h,'WhatsApp','Vínculo confirmado','WhatsApp',{})
                changed=True
            for sig,*_ in pending:
                if consume21(db,k,w,sig,answers.get(sig,{})):changed=True
            if changed:save74(db,k,v,w,'WhatsApp Dev','waDecision','Decisão e vínculo por versão')

_create21=create74
_view21=view74
def create74(d,k,w,a,b,op):
    if op=='waReview':return prepare21(d,k,w,a,b)
    if op in ('waPair','waUnlink'):return enroll21(k,w,a,b,op)
    ref=_create21(d,k,w,a,b,op)
    if op=='svEvidence':
        r=w['_valor']['agenda'][ref]
        if any(t['post']==r['post'] and t['rev']==r['version'] and t['state']=='accepted'
               for t in w['_valor'].get('reviews21',{}).values()):r['source']='WhatsApp · versão confirmada'
    if op in ('new','edit','move','approve','reject','changes','drop','target','pause','cancel'):
        for t in w.get('_valor',{}).get('reviews21',{}).values():
            if t['state'] in ('waiting',) and (op in ('drop','target','cancel') or t['post']==b.get('id')):t['state']='expired'
    return ref
def view74(d,k,w,a,v,finance):
    result=_view21(d,k,w,a,v,finance)
    if not finance and spaceV2(k,w):
        h=w.get('_valor',{})
        pair=h.get('reviewer21',{})
        manager=manageV2(a) and enabledV2
        info=dict(items={},manager=manager,paired=bool(pair.get('bound')),enabled=enabledV2)
        if enabledV2 and not a['admin'] and pair.get('code') and pair['until']>now48():
            info.update(link='https://wa.me/'+pilotPhone21+'?text=VINCULAR%20'+pair['code'],until=pair['until'])
        visible={x['id']:x for x in result['w']['posts']}
        for sig,t in h.get('reviews21',{}).items():
            p=visible.get(t['post'])
            if not p or p['rev']!=t['rev']:continue
            state=t['state']
            if state=='waiting' and (now48()>=t['until'] or not allowed21(k,w,p)):state='expired'
            item=dict(state=state,issued=t['issued'],until=t['until'])
            if state=='waiting' and manager and pair.get('bound')==t['reviewer']:
                if signature21(d,k,p)[0]==sig:item.update(text=text21(p,t['code']),files=t['files'])
                else:item['state']='expired'
            info['items'][p['id']]=item
        result['w']['review21']=info
    return result
