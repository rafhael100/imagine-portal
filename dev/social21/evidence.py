# Somente a leitura de agenda das versões comprovadas. As peças e o histórico original permanecem intactos.
import contextlib as context21
_oldURL21=valRURL
def valRURL(s,n):
    if n=='Facebook' and isinstance(s,str) and re.match(r'^https://(?:www\.)?facebook\.com/permalink\.php\?',s):
        try:
            parts=vurl.urlsplit(s)
            query=vurl.parse_qs(parts.query,strict_parsing=True,keep_blank_values=True)
            if (not parts.fragment and set(query)<={'story_fbid','id','fbclid'}
                and len(query['story_fbid'])==len(query['id'])==1
                and re.fullmatch(r'(pfbid[A-Za-z0-9]{8,200}|[0-9]{5,30})',query['story_fbid'][0])
                and re.fullmatch('[0-9]{5,30}',query['id'][0])):
                return 'https://www.facebook.com/permalink.php?story_fbid='+query['story_fbid'][0]+'&id='+query['id'][0]
        except (ValueError,KeyError):pass
        raise Err74('Confira o endereço da publicação no Facebook.',422)
    return _oldURL21(s,n)

@context21.contextmanager
def proofs21(k,w):
    h=w.get('_valor',{})
    initial=h.get('agenda',{})
    if not pinned21 or k!=owner74() or w.get('target')!=pilotTarget21 or not initial:
        yield
        return
    overlay=initial.copy()
    for slot,source in pinned21.items():
        r=initial.get(slot)
        if not r or r['state']!='planned' or not r.get('accepted') or r['target']!=pilotTarget21:continue
        p=next((p for p in w['posts'] if p['id']==r['post'] and p['rev']==r['version']==1),None)
        if not p or p['target']!=pilotTarget21 or p['at']!=r['at'] or p['at']!=source['at'] or p['title']!=source['title']:continue
        if hash21.sha256(p['text'].encode()).hexdigest()!=source['text'] or valRKey(p,r['network'])!=slot:continue
        overlay[slot]=dict(r,state='live',url=source['url'],proof=source['proof'],published=p['at'][:10],checked=source['checked'],archived=source['archived'])
    h['agenda']=overlay
    try:yield
    finally:h['agenda']=initial

_viewProof21=view74
_createProof21=create74
_batchProof21=batchV2
def batchV2(k,w,clock):
    with proofs21(k,w):return _batchProof21(k,w,clock)
def view74(d,k,w,a,v,finance):
    with proofs21(k,w):return _viewProof21(d,k,w,a,v,finance)
def create74(d,k,w,a,b,op):
    if op in ('svLead','svClose','svLink','svStop'):
        with proofs21(k,w):return _createProof21(d,k,w,a,b,op)
    if op=='svEvidence':
        p=pick74(w['posts'],b.get('id'))
        with proofs21(k,w):
            row=w.get('_valor',{}).get('agenda',{}).get(valRKey(p,b.get('network')),{})
            must74(row.get('state')!='live','Já existe comprovação para esta versão e rede.',409)
    return _createProof21(d,k,w,a,b,op)
