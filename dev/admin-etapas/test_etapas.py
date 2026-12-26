"""Testa o serviço real em pasta descartável, com dados fictícios e adaptador sem rede."""
import base64
import json
import os
from pathlib import Path
import secrets
import tempfile
import time
import unittest
from urllib.parse import urlsplit
import uuid


def exercise(g,d):
    import sqlite3
    assert g['ENV56']=='dev' and not g['PROD56']
    g.update(DB=d/'vinculos')
    assert not (d/'admin48.sqlite').exists()
    def localdb():
        conn=sqlite3.connect(d/'admin48.sqlite')
        conn.row_factory=sqlite3.Row
        return conn
    g['db48']=localdb
    g.update(IAM=g['IAM48']())
    g['init48']()
    mail='equipe@example.test'
    root='direcao@example.test'
    g['EMAIL']=root
    binding=[str(uuid.uuid4()),3]
    customer=secrets.token_hex(12)
    employee=secrets.token_hex(12)
    seed=base64.b32encode(os.urandom(20)).decode()
    fake_code=str(secrets.randbelow(1000000)).zfill(6)
    calls=[]
    def call(a,k,v):
        if a=='portal' and k=='conta':return [g['P'],g['O']]
        assert a=='whatsapp'
        if k=='admin48.binding':return binding
        assert v[:3]==[root,g['U'],g['W']] and v[3]==binding
        calls.append(k)
        if k=='admin48.passwordDev':
            g['must48'](v[4]==customer)
        elif k=='admin48.finishDev':
            g['must48'](v[4]==fake_code)
        else:raise AssertionError('Operação fora do ensaio')
        return binding
    g['call']=call
    t=int(time.time())
    g['now48']=lambda:t
    def edit(sql,*args):
        with g['closing'](g['db48']()) as db,db:db.execute(sql,args)
    edit("insert into people(id,email,name,role,acl,version,status,pass,seed) values('m',?,'Teste','Suporte','{}',1,'Ativo',?,?)",
        mail,g['password48'](employee),g['secret48']().encrypt(seed.encode()))
    edit("insert into people(id,email,name,role,acl,version,status,bind) values(?,?,'Titular','Direção','{}',1,'Ativo',?)",
        g['ROOT48'],root,json.dumps(binding))
    service=g['Access']()
    def api(act,ck='',ok=True,device='Fictício',ip='192.0.2.3',app='agents',origin=None,**kw):
        url=g['URL48'][app]
        head={'User-Agent':device,'X-Real-IP':ip,'Host':url[8:],'Content-Type':'application/json',
              'Cookie':ck,'Origin':origin or url}
        status,body,kind,cc=g['request48'](service,'POST',head,urlsplit('/imagine-admin/api'),
                                                    json.dumps(dict(kw,act=act,csrf='')))
        assert kind=='json' and status==(200 if ok else 403),(act,status)
        if not ok:assert not cc
        return json.loads(body),cc or ''
    def first(email=root,pwd=customer):
        res,cc=api('adminPasswordDev',email=email,password=pwd)
        assert set(res)=={'proof','expiresIn'} and res['expiresIn']==180
        assert cc.startswith(g['FATOR_COOKIE_DEV']+'=') and 'Secure' in cc and 'HttpOnly' in cc and 'SameSite=Strict' in cc
        assert g['SID48'] not in cc and not api('init',cc)[0]['user']
        assert pwd not in str(g['IAM'].pending) and pwd not in str(res)
        return res['proof'],cc.split(';')[0]
    def finish(proof,ck,code=fake_code,**kw):
        return api('adminCodeDev',ck,proof=proof,code=code,**kw)
    def expect_user(proof,ck,email,code):
        res,cookie=finish(proof,ck,code)
        assert res['ok'] and cookie.startswith(g['SID48']+'=')
        assert api('init',cookie.split(';')[0])[0]['user']['email']==email
        finish(proof,ck,code,ok=False)
    def reset():
        edit('delete from attempts')
        g['IAM']=g['IAM48']()
    # Senha inválida não abre a etapa de código, e o formato antigo não cria sessão.
    api('adminPasswordDev',ok=False,email=root,password=employee)
    api('access',ok=False,email=root,password=customer,code=fake_code)
    api('adminPasswordDev',ok=False,email=root,password=customer,app='crm')
    api('adminPasswordDev',ok=False,email=root,password=customer,origin='https://outra.example.test')
    assert not g['IAM'].pending and not g['IAM'].sess
    proof,ck=first()
    assert calls==['admin48.passwordDev','admin48.passwordDev']
    expect_user(proof,ck,root,fake_code)
    assert calls[-1]=='admin48.finishDev'
    reset()
    for change in [dict(ip='192.0.2.4'),dict(device='Outro navegador')]:
        proof,ck=first()
        finish(proof,ck,ok=False,**change)
        finish(proof,ck,ok=False)
    proof,ck=first()
    finish(proof,ck+'x',ok=False)
    proof,ck=first()
    assert api('adminCancelDev',ck,proof=proof)[0]['cancelled']
    finish(proof,ck,ok=False)
    proof,ck=first()
    t+=181
    finish(proof,ck,ok=False)
    assert not g['IAM'].sess
    reset()
    proof,ck=first()
    finish(proof,ck,str((int(fake_code)+1)%1000000).zfill(6),ok=False)
    finish(proof,ck,ok=False)
    proof,ck=first()
    edit("update people set version=version+1 where id=?",g['ROOT48'])
    finish(proof,ck,ok=False)
    proof,ck=first()
    binding[1]+=1
    finish(proof,ck,ok=False)
    binding[1]-=1
    assert not g['IAM'].sess
    reset()
    proof,ck=first(mail,employee)
    edit("update people set status='Suspenso' where id='m'")
    finish(proof,ck,ok=False)
    edit("update people set status='Ativo' where id='m'")
    proof,ck=first(mail,employee)
    code=g['otp48'](seed,t//30)
    expect_user(proof,ck,mail,code)
    reset()
    proof,ck=first(mail,employee)
    finish(proof,ck,code,ok=False)
    assert not g['IAM'].sess
    reset()
    for _ in range(6):api('adminPasswordDev',ok=False,email=root,password=employee)
    assert api('adminPasswordDev',ok=False,email=root,password=customer)[0]['error'].startswith('Muitas')
    assert not g['IAM'].pending and not g['IAM'].sess
    print('OK titular, equipe, origem, fatores, vínculo, recusa, versão, expiração, cancelamento e limite')


class Integrated(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ADMIN_DEV_REFERENCE'),'Requer referência privada do Admin')
    def test_admin(self):
        import montar
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'titular.json').write_text(json.dumps([str(uuid.uuid4()) for i in range(5)]+['direcao@example.test']))
            g={'__name__':'admin_test'}
            src=montar.integrar(Path(os.environ['ADMIN_DEV_REFERENCE']).read_bytes()).decode()
            exec(src.replace('/opt/imagine-conta21',tmp).replace('/var/lib/imagine-conta21',tmp),g)
            assert 'adminFormDev' in g['ADMIN79']
            exercise(g,d)

    def test_drift(self):
        import montar
        for fn in [montar.integrar,montar.adaptar]:
            with self.assertRaises(ValueError):fn(b'alterado')
        with self.assertRaises(ValueError):montar.formulario('<html>','','')


if __name__=='__main__':unittest.main()
