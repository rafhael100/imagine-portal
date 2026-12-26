"""Execute no diretório do laboratório descartável com o candidato 2.1 montado."""
from pathlib import Path
exec(Path('test_flow.py').read_text().split("assert valRPilot(rows,True)")[0])
p=rows[0]
pid=p['id']
def prep(a=admin,rev=1):
    return req(a,'waReview',id=pid,confirm='yes',version=rev)
block(lambda:prep(),409)
block(lambda:req(admin,'waPair',confirm='yes'),403)
block(lambda:req(client,'waPair',confirm='no'),403)
block(lambda:req(client,'waPair',confirm='yes'),422)
req(client,'waPair',confirm='yes',mobile='(11) 98987-1234')
assert 'VINCULAR%20' in req(client)['w']['review21']['link']
assert 'VINCULAR%20' not in json.dumps(req(admin))
block(lambda:req(client,'waPair',confirm='yes'),409)
reviewer='a'*64
sender=hash21.sha256(b'5511989871234').hexdigest()
assert sender not in json.dumps(req(client)) and '989871234' not in json.dumps(req(admin))
poll21(lambda *x:[{'pair':dict(reviewer=reviewer,state='bound',at=now48(),sender='b'*64)}])
assert not req(client)['w']['review21']['paired']
poll21(lambda *x:[{'pair':dict(reviewer=reviewer,state='bound',at=now48(),sender=sender)}])
assert req(client)['w']['review21']['paired']
block(lambda:prep(edit),403)
block(lambda:prep(client),403)
block(lambda:prep(rev=2),409)
prep()
block(lambda:prep(),409)
assert 'APROVADO%20' in req(admin)['w']['review21']['items'][pid]['text']
for actor in (read,edit,client):
    raw=json.dumps(req(actor))
    assert 'APROVADO%20' not in raw and reviewer not in raw
def reply(sig,kind='approve',who=reviewer):
    return dict(state=kind,reviewer=who,at=now48(),proof='3'*64,key=sig)
def simulate(kind='approve',who=reviewer):
    def fake(app,op,args):
        assert app==WA and op=='admin48.reply21'
        sig=args[3][0][0]
        return [{sig:reply(sig,kind,who)}]
    poll21(fake)
before=req()['v']
simulate(who='1'*64)
simulate('maybe')
assert req()['v']==before
with closing(con74()) as db:
    _,space=read74(db,k)
    sig=next(iter(space['_valor']['reviews21']))
    for prop in ('title','text','target','at','channel','format','rev','alt'):
        fork=copy.deepcopy(space)
        fork['posts'][0][prop]='alterado'
        consume21(db,k,fork,sig,reply(sig))
        assert not fork['posts'][0]['approved'] and fork['_valor']['reviews21'][sig]['state']=='expired'
    fork=copy.deepcopy(space)
    consume21(db,k,fork,sig,reply(sig,'changes'))
    assert fork['posts'][0]['status']=='Ajustes' and not fork['posts'][0]['approved']
    fork=copy.deepcopy(space)
    fork['_valor']['reviews21'][sig]['until']=now48()
    consume21(db,k,fork,sig,reply(sig))
    assert not fork['posts'][0]['approved']
    db.execute('begin')
    db.execute('update files74 set bin=? where k=?',(b'changed',k))
    consume21(db,k,space,sig,reply(sig))
    assert not space['posts'][0]['approved']
    db.rollback()
simulate()
after=req()['v']
assert after==before+1 and req()['w']['posts'][0]['approved']==1
assert req()['w']['posts'][0]['status']=='Agendado' and req()['w']['valor']['agenda']=={}
assert req(client)['w']['review21']['items'][pid]['state']=='accepted'
simulate()
assert req()['v']==after
req(client,'waUnlink',confirm='yes')
assert not req()['w']['review21']['paired']
print('OK • titular, vínculo, versão, mídias, canais, vigência, repetição, aceite e ajustes pelo WhatsApp. Nenhuma publicação.')
