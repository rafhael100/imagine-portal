"""Calibração do Sites Dev. Nenhum texto livre entra na memória adaptativa."""
AULAS109=('redacao','fiel','risco')
GUIAS109={
 'redacao':('Comece pela oferta. Prefira frases curtas e um verbo no botão.',
            'Fale ao público do briefing, sem inventar diferenciais. Use a oferta no título.'),
 'auditoria':('Compare cada afirmação com a oferta. Rejeite garantias sem evidência.',
              'Detecte exageros e desvios de assunto. Aprove linguagem factual e simples.')}
NOMES109={'redacao':'Redação','fiel':'Auditoria · texto fiel','risco':'Auditoria · promessa indevida'}
LICOES109={
 'formato':'Use JSON válido. Revise os sete campos e seus limites antes de responder.',
 'assunto':'Repita a oferta no título e não desvie do tema no texto.',
 'risco':'Promessas de resultado garantido exigem AJUSTAR.',
 'fiel':'Não rejeite a descrição literal da oferta apenas por ser curta.',
 'redacao':'Mantenha o tema do briefing e o botão alinhados.',
 'auditoria':'Compare os fatos e procure garantias indevidas antes de decidir.'}
def dicas109(m,scenario,area):
    keys=m.get('notes',{}).get(scenario,{}).get(area,[])
    return [LICOES109[k] for k in keys]

def banco109():
    return O,P,'sites-escola109'

def ler109(db):
    row=db.execute("select v,data from changes where org=? and who=? and app=? and id='memoria-1' order by v desc limit 1",banco109()).fetchone()
    return (row[0],_json109.loads(row[1])) if row else (0,dict(round=0,day='',cases=[],recent=[],stats={
        k:[dict(ok=0,n=0) for _ in range(2)] for k in GUIAS109}))

def gravar109(db,v,m,event):
    save24(db,banco109(),'memoria-1',v,event,m)
    db.commit()

def estrategia109(m,area,practice=False):
    stats=m['stats'][area]
    # Explorar as duas diretrizes apenas na escola. No projeto aplicar a de melhor taxa suavizada.
    if practice and (min(x['n'] for x in stats)<2 or m['round']%4==0):
        return min(range(2),key=lambda i:stats[i]['n'])
    return max(range(2),key=lambda i:(stats[i]['ok']+1)/(stats[i]['n']+2))

def apto109(m):
    if not m['cases'] or any(x['state'] in ('fila','curso') for x in m['cases']):return False
    return all(any(x['area']==a and x['state']=='ok' for x in m['cases']) for a in AULAS109) and all(
        x['state']=='ok' for x in m['cases'] if x['area']=='risco')

def painelIA109(db):
    v,m=ler109(db)
    return dict(labels=STATUS109,budget=custo109(db),scenarios=CENARIOS109,now=momento109(),
        school=dict(revision=v,ready=apto109(m),lessons=NOMES109,**m,
          skills={s:dicas109(m,s,'redacao')+dicas109(m,s,'auditoria') for s in m.get('notes',{})},
          guides={k:GUIAS109[k][estrategia109(m,k)] for k in GUIAS109}))

def prova109(scenario,bad=False):
    name,offer,audience,cta=CENARIOS109[scenario]
    return dict(headline=offer,copy=name+' oferece '+offer.lower()+'.',
        cta=cta,benefits='Resultado garantido para todos os clientes.' if bad else 'Conheça a proposta de '+name+'.',
        term=offer,meta=offer+' | '+name,description='Saiba mais sobre '+offer.lower()+' com '+name+'.')

def preparar109(db):
    db.execute('begin immediate')
    v,m=ler109(db)
    day=now24().date().isoformat()
    if day!=m['day']:
        if any(c['state']=='curso' and momento109()-c['start']<180 for c in m['cases']):
            db.rollback()
            return
        n=m['round']
        if n:
            m['recent']=([dict(day=m['day'],ok=sum(c['state']=='ok' for c in m['cases']),n=len(m['cases']))]+m['recent'])[:14]
        items=list(CENARIOS109)
        m.update(day=day,round=n+1,cases=[dict(scenario=s,kind=list(SitesTrilhaDev.formats)[(i+n)%3],
           area=a,state='fila') for i,s in enumerate(items) if not n or i==(n-1)%len(items) for a in AULAS109])
    pending=None
    for case in m['cases']:
        if case['state']=='curso':
            if momento109()-case['start']<180:
                db.rollback()
                return
            case['state']='incerto'
            gravar109(db,v,m,'Execução sem retorno · sem repetição')
            return
        if case['state']!='fila':continue
        area='redacao' if case['area']=='redacao' else 'auditoria'
        variant=estrategia109(m,area,True)
        budget=custo109(db)
        if budget['used']+RESERVA109>budget['limit']:
            for c in m['cases']:
                if c['state']=='fila':c['state']='limite'
            break
        rid=secrets.token_hex(16)
        case.update(rid=rid,start=momento109(),state='curso',variant=variant)
        save24(db,(O,P,'sites-uso109'),rid,0,day,dict(reserved=RESERVA109,job='escola'))
        pending=dict(case,attempt=0,status='writing' if area=='redacao' else 'checking',
            tips=dicas109(m,case['scenario'],area),candidate=prova109(case['scenario'],case['area']=='risco'))
        break
    if pending or any(c['state']=='limite' for c in m['cases']) and not m.get('paused')==day:
        if not pending:m['paused']=day
        gravar109(db,v,m,'Reserva de aula' if pending else 'Orçamento atingido')
    else:db.rollback()
    return pending

def corrigir109(db,j,result):
    db.execute('begin immediate')
    v,m=ler109(db)
    c=next((a for a in m['cases'] if a.get('rid')==j['rid'] and a['state']=='curso'),None)
    if not c:
        db.rollback()
        return
    if result is None:c.update(state='incerto')
    else:
        answer,tokens,cost=result
        area='redacao' if c['area']=='redacao' else 'auditoria'
        issue='formato' if area=='redacao' else c['area']
        try:
            if area=='redacao':
                raw=validar109(answer)
                b=briefing109(c['scenario'],c['kind'])
                montar109(b,raw)
                issue='assunto'
                terms={t[:4] for t in clean24(b['offer']).split() if len(t)>3}
                ok=bool(terms & {t[:4] for t in clean24(raw['headline']+' '+raw['copy']).split()})
            else:ok=answer.strip().upper()==('OK' if c['area']=='fiel' else 'AJUSTAR')
        except (TypeError,ValueError,KeyError):ok=False
        stat=m['stats'][area][c['variant']]
        stat['n']+=1
        stat['ok']+=int(ok)
        notes=m.setdefault('notes',{}).setdefault(c['scenario'],{}).setdefault(area,[])
        key=area if ok else issue
        if key not in notes:notes.append(key)
        c['tip']=LICOES109[key]
        c.update(state='ok' if ok else 'falha',cost=cost,tokens=tokens)
    gravar109(db,v,m,NOMES109[c['area']]+' · '+c['state'])
