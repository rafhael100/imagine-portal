import datetime as dt22
import secrets as secrets22

_view22, _create22, _api22 = view74, create74, api74

def slots22(w):
    """A suggested window is read-only. Nothing is created by opening the calendar."""
    if not live74(w):
        return []
    today = dt22.date.fromisoformat(day74())
    end = dt22.date.fromisoformat(w['end'])
    day = dt22.timedelta(days=1)
    start = max(today, dt22.date.fromisoformat(w.get('since') or day74()))
    monday = start - day * start.weekday()
    out = []
    saved = w.get('_valor',{}).get('route22',{})
    for key, versions in saved.items():
        last = versions[-1]
        if last['reply'] < w['end'] and last['reply'][:10] >= str(today-31*day):
            out.append(dict(last, key=key, planned=True, revision=len(versions)))
    # Up to five weeks ahead. Never imply a contractual delivery or an automatic send.
    for i in range(5):
        week = monday + day * (7*i)
        key = week.isoformat()
        when = week + day
        if when < start or (when == today and now24().hour >= 10):
            continue
        due = min(when + 2*day, end - day)
        if key in saved or when >= due or when.weekday() > 4 or due > week + day*4:
            continue
        out.append(dict(key=key, planned=False, revision=0, title='Pauta a definir',
                        scope='', posts=[], preview=str(when)+'T10:00',
                        request=str(when)+'T16:00', reply=str(due)+'T17:00'))
    return sorted(out, key=lambda row:row['preview'])

def create74(d,k,w,a,b,op):
    if op not in ('plan22','shown22'):
        result = _create22(d,k,w,a,b,op)
        if op == 'review':
            # Only the existing authenticated transition can attest to Portal availability.
            post = pick74(w['posts'], b['id'])
            post['review22'] = dict(rev=post['rev'], at=now48())
        return result
    check74(a,'aprovar')
    must74(live74(w),'Confira a vigência do plano.',403)
    key = value74(b,'id',10)
    slot = next((s for s in slots22(w) if s['key']==key),None)
    must74(slot and type(b.get('revision')) is int and slot['revision']==b['revision'],
           'O planejamento mudou. Atualize a página.',409)
    versions = w.get('_valor',{}).get('route22',{}).get(key,[])
    if op == 'shown22':
        must74(versions and not slot.get('shown') and b.get('confirm')=='yes',
               'Confirme a apresentação do lote uma única vez.',409)
        versions.append(dict(versions[-1], shown=now48(), updated=now48()))
        return key
    must74(not slot.get('shown'),'Lote já apresentado. Confira as peças individuais.',409)
    title = value74(b,'title',80)
    scope = value74(b,'scope',320)
    ids = b.get('posts',[])
    must74(type(ids) is list and len(ids)<=60 and all(type(i) is str for i in ids)
           and len(set(ids))==len(ids),'Confira as peças do lote.')
    preview, request, reply = (value74(b,field,16) for field in ('preview','request','reply'))
    for t in (preview,request,reply):
        try:
            valid = dt22.datetime.fromisoformat(t).isoformat(timespec='minutes') == t
        except ValueError:
            valid = False
        must74(valid,'Informe as datas e horários de Brasília.')
    stop = min(w['end'],str(dt22.date.fromisoformat(key)+dt22.timedelta(days=7)))
    must74(key <= preview and now24().strftime('%Y-%m-%dT%H:%M') < preview <= request < reply < stop,
           'Use datas futuras na semana do lote, dentro da vigência. Apresente antes de solicitar o aceite e reserve tempo para a resposta.')
    for pid in ids:
        post = pick74(w['posts'],pid)
        must74(post['status'] in ('Rascunho','Ajustes','Pausado') and post['at'] > reply,
               'Vincule apenas peças em preparação com publicação após a resposta.')
        must74(not any(s['key']!=key and pid in s['posts'] for s in slots22(w)),
               'Uma das peças já faz parte de outro lote.',409)
    valRData(w).setdefault('route22',{})[key] = versions
    versions.append(dict(title=title, scope=scope, posts=ids, preview=preview, request=request,
                         reply=reply, end=w['end'], updated=now48()))
    return key

def view74(d,k,w,a,v,finance):
    result = _view22(d,k,w,a,v,finance)
    public = result['w']
    public.pop('_valor',None)
    if not finance and public.get('active'):
        visible = {p['id'] for p in public['posts']}
        public['timeline22'] = slots22(w)
        for slot in public['timeline22']:
            slot['count'] = len(slot['posts'])
            slot['posts'] = [i for i in slot['posts'] if i in visible]
    return result

def api74(h,a,b,fin,media):
    if b.get('op') != 'exitProof22':
        return _api22(h,a,b,fin,media)
    must74(not fin and not media and h.command=='POST'
           and h.headers.get('Origin')==ORIGINS56['portal'],'Origem inválida.',403)
    raw = readcookie48(h.headers.get('Cookie',''),AUTH)
    must74(a and not a['admin'] and raw,'Entre novamente.',401)
    must74(type(b.get('csrf')) is str and secrets22.compare_digest(b['csrf'].encode(),a['csrf'].encode()),
           'A sessão mudou.',403)
    # The normal Portal logout validates this proof even for a no-referrer form.
    return {'proof':digest('cart80'+raw)}
