"""Social 2.0. Piloto do titular, duas pontes privadas, sem tráfego de saída."""
import threading as thV2, time as timeV2, datetime as dateV2
lockV2=thV2.Lock()
stateV2={'status':'idle','checked':0}
def dayV2(epoch):
    return dateV2.datetime.fromtimestamp(epoch,dateV2.timezone(dateV2.timedelta(hours=-3))).date().isoformat()
def spaceV2(k,w):
    return (not PROD56 and ENV56=='dev' and k==owner74() and live74(w)
            and w.get('target')==pilotTarget21 and w.get('brand',{}).get('name')==pilotBrand21)
def manageV2(a):
    return bool(a['admin'] and a['actor']==ROOT48 and ok74(a,'aprovar') and ok74(a,'financeiro'))
def flowV2(w):
    return valRData(w).setdefault('flow2',dict(sources={},records={}))
def matchV2(w,key):
    r=w['_valor']['agenda'].get(key)
    if not r or r['target']!=w['target']:return
    p=next((p for p in w['posts'] if p['id']==r['post'] and p['rev']==r['version'] and p['target']==r['target']),None)
    if not p or p['status'] not in ('Em aprovação','Agendado','Simulado') or valRKey(p,r['network'])!=key:return
    return p,r
def startV2(w,key,src,clock):
    m=matchV2(w,key)
    if src.get('off') or not m:return None
    p,r=m
    if r['state']!='live' or not r.get('url') or not r.get('published'):return None
    # A janela começa depois do aceite, do comprovante real e da ativação do código.
    start=max(src['born'],r['checked'],p['when'])
    if start>clock or not (dayV2(p['when'])<=r['published']<=dayV2(clock)):return None
    return start
def commandV2(k,w,a,b,op):
    must74(spaceV2(k,w) and manageV2(a) and enabledV2,'Somente o titular no piloto autorizado.',403)
    must74(b.get('confirm')=='yes','Confirme que é um teste do CRM Dev.')
    p=pick74(w['posts'],b.get('id'))
    must74(type(b.get('version'))==int and b['version']==p['rev'],'Versão alterada.',409)
    key=valRKey(p,b.get('network'))
    srcs=flowV2(w)['sources']
    if op=='svLink':
        m=matchV2(w,key)
        must74(m and m[1]['state'] in ('planned','live'),'Confira esta versão e a rede na Meta.',409)
        must74(key not in srcs and len(srcs)<20,'Código já emitido ou limite do piloto atingido.',409)
        price=valRNum(b.get('amount',0),100000000)
        marker='IS'+secrets.token_hex(9).upper()
        must74(all(s['marker']!=marker for s in srcs.values()),'Tente novamente.',409)
        srcs[key]=dict(born=now48()+1,marker=marker,price=price)
    else:
        must74(op=='svStop' and key in srcs and 'off' not in srcs[key],'Código inativo.',409)
        srcs[key]['off']=now48()
    valRLog(w['_valor'],a['actor'],op,key,{'version':p['rev']})
    return key

def batchV2(k,w,clock):
    if not enabledV2 or not spaceV2(k,w):return {}
    pack={}
    for key,src in w.get('_valor',{}).get('flow2',{}).get('sources',{}).items():
        start=startV2(w,key,src,clock)
        if start is None or clock>=start+30*86400:continue
        marker=src['marker']
        if marker in pack or not re.fullmatch('IS[0-9A-F]{18}',marker):raise ValueError()
        pack[marker]=(key,start,src['price'])
    if len(pack)>20:raise ValueError()
    return pack
def picksV2(pack,rows,clock):
    if not isinstance(rows,list) or len(rows)>20:raise ValueError()
    found={}
    for row in rows:
        if type(row)!=list or len(row)!=3:raise ValueError()
        marker,ref,at=row
        if marker not in pack or type(at)!=int or not re.fullmatch('[a-f0-9]{40}',ref):raise ValueError()
        key,start,price=pack[marker]
        if not start<=at<=clock or at>=start+30*86400:raise ValueError()
        # Primeiro código recebido vence. Conflito no mesmo segundo não recebe crédito.
        if ref not in found or at<found[ref][0]:found[ref]=(at,key,price)
        elif at==found[ref][0] and key!=found[ref][1]:found[ref]=(at,None,0)
    return found
def mergeV2(w,pack,picked,results):
    h=flowV2(w)
    records=h['records']
    tracked={v[0] for v in pack.values()}
    for ref,old in records.items():
        if old['slot'] in tracked and (ref not in picked or picked[ref][:2]!=(old['at'],old['slot'])):
            old.update(removed=True)
    if len(results)!=len(set(z[0] for z in results)):raise ValueError()
    for ref,stage,amount,version in results:
        if ref not in picked or stage not in ('new','qualified','proposal','won','lost'):raise ValueError()
        at,key,price=picked[ref]
        if not key or type(version)!=int or version<1 or type(amount)!=int or not 0<=amount<=100000000:raise ValueError()
        old=records.get(ref)
        if old:
            if old.get('removed'):continue
            if (old['at'],old['slot'])!=(at,key):raise ValueError()
            if version<old['version']:continue
            if version==old['version'] and (stage!=old['stage'] or old['amount']!=amount):raise ValueError()
            if old['stage'] in ('won','lost') and old['stage']!=stage:raise ValueError()
            if stage!='lost' and ['new','qualified','proposal','won'].index(stage)<['new','qualified','proposal','won'].index(old['stage']):raise ValueError()
        rec=dict(at=at,slot=key,stage=stage,amount=amount,version=version)
        if old==rec:continue
        records[ref]=rec
        valRLog(w['_valor'],'Integração de teste','svSync',key,dict(stage=stage,version=version))
    if len(records)>20:raise ValueError()

def syncV2(remote=None):
    if not enabledV2 or PROD56 or ENV56!='dev':return 'off'
    remote=remote or call
    k=owner74()
    clock=now48()
    with closing(con74()) as db:
        version,w=read74(db,k)
    pack=batchV2(k,w,clock)
    if not pack:return 'waiting'
    pair=w.get('_valor',{}).get('reviewer21',{})
    if not pair.get('bound') or len(pair.get('senders',[]))!=1:return 'pairing'
    try:res=remote(WA,'admin48.sourceV2',[U,W,clock,[[m,max(v[1],pair['at'])] for m,v in pack.items()],pair['senders']])[0]
    except Exception:return 'whatsapp'
    if res.get('status')!='ok':return 'limit' if res.get('status')=='limit' else 'whatsapp'
    picked=picksV2(pack,res['items'],clock)
    old=flowV2(w)['records']
    keys=sorted((ref for ref,(at,key,_) in picked.items() if key and
        (ref not in old or (not old[ref].get('removed') and (old[ref]['at'],old[ref]['slot'])==(at,key)))),key=lambda r:(picked[r][0],r))
    if len(set(old)|set(keys))>20:return 'limit'
    # A chave não é fornecida pelo navegador. A repetição retorna a mesma oportunidade.
    sources=flowV2(w)['sources']
    ask=[[ref,sources[picked[ref][1]]['marker'],picked[ref][2],ref not in old] for ref in keys]
    with closing(con74()) as db:
        if read74(db,k)[0]!=version:return 'retry'
    try:ans=remote('crm','admin48.pipelineV2',[C,O,ask])[0]
    except Exception:return 'crm'
    if ans.get('status')!='ok':return 'limit' if ans.get('status')=='limit' else 'crm'
    if sorted(x[0] for x in ans['items'])!=sorted(keys):raise ValueError()
    with closing(con74()) as db,db:
        db.execute('begin immediate')
        v,latest=read74(db,k)
        if v!=version or batchV2(k,latest,now48())!=pack:return 'retry'
        mergeV2(latest,pack,picked,ans['items'])
        if w!=latest:save74(db,k,v,latest,'Integração de teste','svSync','WhatsApp e CRM Dev')
    return 'ok'
def tickV2(remote=None):
    if not lockV2.acquire(False):return 'busy'
    try:
        try:status=syncV2(remote)
        except Exception:
            status='retry'
        stateV2.update(status=status,checked=now48())
        return status
    finally:lockV2.release()
def timerV2():
    if __name__!='__main__' or PROD56 or ENV56!='dev' or not enabledV2 or globals().get('_socialTimerV2'):return
    def run():
        while True:
            timeV2.sleep(90)
            tickV2()
            try:poll21()
            except Exception:stateV2.update(status="whatsapp")
    globals()['_socialTimerV2']=True
    thV2.Thread(name='social-conversoes-dev',target=run,daemon=True).start()
def publicV2(k,w,a,out):
    if not spaceV2(k,w):return
    h=w.get('_valor',{}).get('flow2',{})
    admin=manageV2(a)
    clock=now48()
    slots=out['w']['valor']['agenda']
    stats={}
    exposed={}
    for key,s in h.get('sources',{}).items():
        if key not in slots:continue
        start=startV2(w,key,s,clock)
        status='stopped' if s.get('off') else 'pending' if start is None else 'active' if clock<start+2592000 else 'expired'
        exposed[key]=dict(status=status)
        if enabledV2 and admin and status in ('active','pending'):exposed[key].update(marker=s['marker'],price=s['price'])
    for ref,rec in h.get('records',{}).items():
        if rec.get('removed') or rec['slot'] not in slots:continue
        z=stats.setdefault(dayV2(rec['at'])[:7],{}).setdefault(rec['slot'],dict(total=0,new=0,qualified=0,proposal=0,won=0,lost=0))
        z['total']+=1
        z[rec['stage']]+=1
        if valRMoney(a):z['value']=z.get('value',0)+(rec['amount'] if rec['stage']=='won' else 0)
    out['w']['labV2']=dict(enabled=enabledV2,manage=admin and enabledV2,stats=stats,sources=exposed,phone=pilotPhone21 if admin and enabledV2 else None,**stateV2)
_createV2=create74
_viewV2=view74
def create74(d,k,w,a,b,op):
    if op=='svLead':
        ref=str(b.get('ref','')).strip().upper()
        markers=(src['marker'] for src in w.get('_valor',{}).get('flow2',{}).get('sources',{}).values())
        must74(not ref.startswith('LEAD_TESTE_') and ref not in markers,'Oportunidades de homologação ficam fora da receita real.',409)
    if op not in ('svLink','svStop'):return _createV2(d,k,w,a,b,op)
    must74(lockV2.acquire(False),'Sincronização em andamento. Tente novamente.',409)
    try:return commandV2(k,w,a,b,op)
    finally:lockV2.release()
def view74(d,k,w,a,v,finance):
    out=_viewV2(d,k,w,a,v,finance)
    if not finance:publicV2(k,w,a,out)
    return out
