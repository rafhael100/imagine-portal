"""Montagem sobre a R109 conferida, sem trocar o identificador do produto Agentes."""
import ast

def integrate(raw,files):
    src=raw.decode()
    def once(s,a,b):
        if s.count(a)!=1:raise RuntimeError('Rever referência '+a[:58]+' '+str(s.count(a)))
        return s.replace(a,b,1)
    if 'def vinculo110(' in src:raise RuntimeError('Versão já incorporada')
    lines=src.splitlines(True)
    nodes=ast.parse(src).body
    def patch(name,pairs,cls=None):
        group=nodes
        if cls:
            base,=[n for n in nodes if isinstance(n,ast.ClassDef) and n.name==cls]
            group=base.body
        fun,=[n for n in group if isinstance(n,ast.FunctionDef) and n.name==name]
        text=''.join(lines[fun.lineno-1:fun.end_lineno])
        for a,b in pairs:text=once(text,a,b)
        lines[fun.lineno-1]=text
        for j in range(fun.lineno,fun.end_lineno):lines[j]=''
    patch('session',[('self.links[CENT48,digest(raw)]',"self.links[AUTH110,digest(raw)]")],'IAM48')
    patch('lookup',[("sid=self.links.get((app,digest(raw)))","sid=self.links.get((app,digest(raw)))\n        if app==AUTH110:app=CENT48")],'IAM48')
    patch('__init__',[('self.app=app','self.app=app\n        self.login110=AUTH110 if app==CENT48 and head.get("Host")==ADMIN110[8:] else app')],'Context48')
    for name in ('api48','adminFactorsDev'):
        patch(name,[('IAM.lookup(db,ctx.app,','IAM.lookup(db,ctx.login110,')])
    patch('pass48',[('origin=URL48[CENT48]',"must48(ctx.login110==AUTH110)\n    origin=ADMIN110")])
    patch('request48',[
      ("app=next(p for p,url0 in URL48.items() if url0=='https://'+host)",
       """principal=host==ADMIN110[8:]
    app=CENT48 if principal else next(p for p,url0 in URL48.items() if url0=='https://'+host)"""),
      ('central=app==CENT48','central=principal'),
      ('post and origin==URL48[app]', 'post and origin==(ADMIN110 if principal else URL48[app])'),
      ('b=json.loads(body)',"""b=json.loads(body)
                    if app==CENT48 and not principal:
                        must48(b.get('act') not in ('adminPasswordDev','adminCodeDev','adminCancelDev','access','activate','setup','recover','keyStart','keyEnd','addKey','finishKey'))
                    """.rstrip()),
      ("return 200,json.dumps(result),'json',ctx.set","""if principal and b.get('act')=='init' and result.get('user'):
                        _,current=IAM.lookup(db,AUTH110,readcookie48(ctx.cookies),ctx.device,False)
                        must48(current)
                        result['vincular110']=not current.get('linked110')
                    return 200,json.dumps(result),'json',ctx.set"""),
      ('IAM.lookup(db,app,readcookie48(ctx.cookies),ctx.device)','IAM.lookup(db,ctx.login110,readcookie48(ctx.cookies),ctx.device)'),
      ('if u:ctx.actor=u[\'email\']',"""if u:ctx.actor=u['email']
                transfer=vinculo110(db,ctx,method,route,url.query,body,origin,head,u,s)
                if transfer:return transfer
                if app==CENT48 and not principal:must48(not route and not post and s)"""),
      ('if not central and not s:', 'if app!=CENT48 and not s:'),
      ("not central and route=='retorno' and origin==URL48[CENT48]","app!=CENT48 and route=='retorno' and origin==ADMIN110")])
    patch('endpoint48',[("' '.join(URL48.values())","' '.join([*URL48.values(),ADMIN110])")])
    js=files['interface.js']
    if '</script' in js.lower():raise ValueError('Script inválido')
    block=files['central.py']+"""
def adminTela110(h):
    def change(a,b):
        nonlocal h
        if h.count(a)!=1:raise RuntimeError('Rever painel '+a[:38]+' '+str(h.count(a)))
        h=h.replace(a,b,1)
    change('<html ','<html data-admin-origin="110" ')
    change("data=await api('init');user=data.user;","data=await api('init');user=data.user;"+%r)
    # Conservar os endereços dos produtos nativos mesmo depois de mudar HOME48.
    change("data.home+'?projeto=agents'",repr(NATIVE110+'?projeto=agents'))
    if 'social' in PROJECT48 and h.count(',data.home).href')!=2:raise RuntimeError('Rever Social e Financeiro')
    h=h.replace(',data.home).href',','+repr(NATIVE110)+').href')
    h=h.replace("data.home.replace('/imagine-admin/'",repr(NATIVE110)+".replace('/imagine-admin/'")
    return h
ADMIN79=adminTela110(ADMIN79)
"""%js
    out=once(''.join(lines),'class Endpoint(BaseHTTPRequestHandler):',block+'\nclass Endpoint(BaseHTTPRequestHandler):')
    compile(out,'admin110','exec')
    return out.encode()
