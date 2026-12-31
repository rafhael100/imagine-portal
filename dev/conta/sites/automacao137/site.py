"""Imagine Sites Dev. Uma implantação por item pago. A autorização continua no Portal."""
import hashlib as _hash137
import html as _h137
import json as _j137
import re as _re137
import secrets as _sec137
from html.parser import HTMLParser as _Parser137
from urllib.parse import urlencode as _query137

class Pagina137(_Parser137):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.titles=[]
        self.bad=False
    def handle_starttag(self,tag,attrs):
        if tag not in 'html head meta title style body header nav a main section h1 h2 h3 p ul li footer details summary div small strong span'.split():
            self.bad=True
        for k,v in attrs:
            if k not in ('id','class','name','content','charset','lang','aria-label','aria-current','href','open'):
                self.bad=True
            if k=='id':
                if v in self.ids:self.bad=True
                self.ids.add(v)
            if k=='href':
                if tag!='a':self.bad=True
                self.links.append(v)
        if tag=='h1':self.titles.append(1)

class Sites137:
    formats={'site':'Site completo','onepage':'One Page','landing':'Landing Page'}
    editorial={}
    fields=[
        ('Marca ou nome que deve aparecer no site',90),
        ('Título principal (opcional)',105),
        ('Apresentação da empresa para o visitante',570),
        ('Serviços ou benefícios, um por linha',640),
        ('Chamada do botão de contato (opcional)',48),
        ('E-mail público de atendimento',150),
        ('Responsável pelo tratamento dos dados',145),
        ('E-mail público de privacidade',150),
        ('Finalidade do contato, prazo de conservação e compartilhamento',530),
        ('Cor principal em hexadecimal, por exemplo #B35C02',7)]
    names=('marca','titulo','apresentacao','servicos','acao','contato','responsavel','privacidade','dados','cor')
    def __init__(self,g):
        self.g=g
    def dev(self):
        return self.g['ENV56']=='dev' and self.g['PROD56']==False
    def need(self,ok,reason='Atualize o serviço e confira a versão do projeto.',status=409):
        self.g['need80'](bool(ok),reason,status)
    @staticmethod
    def pack(v):
        return _j137.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)
    def digest(self,x):
        return _hash137.sha256(self.pack(x).encode()).hexdigest()
    @staticmethod
    def exists(db):
        return db.execute("select 1 from sqlite_master where type='table' and name='projetos137'").fetchone() is not None
    def open(self,db,k,oid,n,offer):
        if offer not in self.formats or not self.dev():return
        self.need(db.in_transaction)
        q=db.execute("""select 1 from work83 w join sales80 s on w.k=s.k and w.oid=s.id
         join agreements80 a on w.number=a.number and w.k=a.tenant and w.oid=a.oid and w.offer=a.offer
         where w.number=? and w.k=? and w.oid=? and w.offer=? and w.stage='brief'
         and s.state='paid' and a.document_state='accepted' and a.accepted_at is not null""",(n,k,oid,offer)).fetchone()
        self.need(q)
        db.execute("""create table if not exists projetos137(
          k text, n text, oid text, kind text, pid text unique not null, ver integer not null default 0,
          state text not null default 'brief', inputs text, hash text, approved text,
          primary key(k,n), unique(k,oid,kind))""")
        db.execute("""create table if not exists versoes137(
          pid text,ver integer,hash text,body text,report text,at integer,
          primary key(pid,ver),unique(pid,hash))""")
        db.execute("""create table if not exists entregas137(
          pid text primary key,ver integer,hash text,at integer)""")
        db.execute('insert or ignore into projetos137(k,n,oid,kind,pid) values(?,?,?,?,?)',
                   (k,n,oid,offer,_sec137.token_hex(16)))
        self.g['event83'](db,n,'Faísca','brief','Projeto criado. Complete os dados públicos para gerar o site.')
        self.need(db.execute('select 1 from projetos137 where k=? and n=? and oid=? and kind=?',(k,n,oid,offer)).fetchone())
    def get(self,d,n,k=None):
        if not self.dev() or not self.exists(d):return
        return d.execute('select * from projetos137 where n=? and (? is null or k=?)',(n,k,k)).fetchone()
    def exclude(self,d,k,plans):
        if plans is None or not self.exists(d):return plans
        occupied={r[0] for r in d.execute("select n from projetos137 where k=?",(k,))}
        return {n:v for n,v in plans.items() if n not in occupied}
    def authorize(self,d,r,detail):
        self.need(r and detail['allowed'] and detail['access']=='Ativo' and detail['num']==r['n'] and detail['offer']==r['kind'],
                  'Este projeto não está disponível para esta conta.',403)
        self.need(d.execute("""select 1 from work83 w join sales80 s on w.k=s.k and w.oid=s.id
         join agreements80 a on w.number=a.number and w.k=a.tenant and w.oid=a.oid and w.offer=a.offer
         where w.number=? and w.k=? and w.oid=? and w.offer=? and s.state='paid'
           and a.document_state='accepted' and a.accepted_at is not null""",
         (r['n'],r['k'],r['oid'],r['kind'])).fetchone(),'Contrato indisponível.',403)
        plan=d.execute('select q from planos120 where k=? and n=? and o=? and p=?',
                       (r['k'],r['n'],r['oid'],r['kind'])).fetchone()
        self.need(plan and _j137.loads(plan[0]).get('projetos')==1,'O plano deste serviço precisa estar ativo.',403)
        w=self.g['load75'](d,r['k'])[1]
        self.need(not w.get('hold142'),'Acesso ao serviço suspenso.',403)
        for c in w.get('contracts',[]):
            if c.get('number80')==r['n'] and c.get('shop80')==r['oid']:
                self.need(not (c.get('paused82') or c.get('closed82') or c.get('state') in ('cancelled','canceled','suspended','closed')
                           or w.get('r78',{}).get('access',{}).get(c.get('id'))),'Acesso ao serviço suspenso.',403)
    def brief(self,values,kind):
        self.need(type(values) is list and len(values)==len(self.fields),'Complete o briefing do site.',422)
        inputs={}
        for (label,cap),key,v in zip(self.fields,self.names,values):
            if v=='' and key=='titulo':
                v=inputs['marca']
            if v=='' and key=='acao':
                v=self.editorial.get(kind,{}).get('botao','Entre em contato')
            self.need(type(v) is str and 2<=len(v.strip())<=cap and
                      all((ch.isprintable() or ch=='\n' and key=='servicos') and ch not in '<>' for ch in v),
                      'Confira o campo “'+label+'”.',422)
            if key in ('acao','titulo','servicos'):
                self.need(len(v.strip())>=3,'Use pelo menos três caracteres em “'+label+'”.',422)
            inputs[key]=v.strip()
        for key in ('contato','privacidade'):
            self.need('..' not in inputs[key] and _re137.fullmatch(
              r'[A-Za-z0-9_+-]+(?:\.[A-Za-z0-9_+-]+)*@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}',inputs[key]),
              'Confira os e-mails de atendimento e privacidade.',422)
        self.need(_re137.fullmatch('#[a-fA-F0-9]{6}',inputs['cor']),'Informe a cor com seis dígitos após o sinal #.',422)
        items=[x.strip() for x in inputs['servicos'].splitlines() if x.strip()]
        self.need(1<=len(items)<=12 and all(2<=len(x)<=160 for x in items),'Use até 12 serviços, com até 160 caracteres em cada linha.',422)
        return inputs
    def url(self,pid,ver,name):
        return '/contratar/?'+_query137(dict(site137=pid,v=ver,pagina=name))
    def build(self,r,ver,i):
        # Produção local por regras. O texto livre, e-mails e inventário não saem do Dev.
        e=_h137.escape
        data={k:e(v) for k,v in i.items()}
        sections={'inicio':'Início','servicos':'Serviços','contato':'Contato'}
        multi=r['kind']=='site'
        if r['kind']=='landing':sections['servicos']='Benefícios'
        docs={}
        for page in (sections if multi else ['inicio']):
            def href(k):
                return e(self.url(r['pid'],ver,k)) if multi else '#'+k
            nav=''.join('<a href="'+href(k)+'">'+v+'</a>' for k,v in sections.items())
            brand=data['marca']
            title=(data['titulo'] if page=='inicio' else sections[page])+' · '+brand
            action='<a class="action" href="mailto:'+data['contato']+'">'+data['acao']+'</a>'
            listing=''.join('<li>'+e(x.strip())+'</li>' for x in i['servicos'].splitlines() if x.strip())
            invitation=e(self.editorial.get(r['kind'],{}).get('convite','Ficou com alguma dúvida? Escreva para nós.'))
            blocks={'inicio':'<h1>'+data['titulo']+'</h1><p>'+data['apresentacao']+'</p>'+action,
                    'servicos':'<h2>'+sections['servicos']+'</h2><ul>'+listing+'</ul>',
                    'contato':'<h2>Contato</h2><p>'+invitation+'</p><p>'+data['contato']+'</p>'+action+
                              '<p>O botão abre seu aplicativo de e-mail. Nenhuma mensagem é enviada automaticamente.</p>'}
            if multi and page!='inicio':blocks[page]=blocks[page].replace('h2>','h1>')
            if multi and page=='servicos':blocks[page]+=action
            body=''.join('<section id="'+k+'">'+v+'</section>' for k,v in blocks.items() if k==page or not multi)
            desc=data['apresentacao'][:158] if page=='inicio' else sections[page]+' · '+brand
            privacy=('<footer><details id="privacidade"><summary>Política de Privacidade</summary>'
                     '<p>Responsável pelo tratamento dos dados — '+data['responsavel']+'.</p><p>'+data['dados']+'</p>'
                     '<p>Para solicitar acesso, correção ou exclusão, escreva para '+data['privacidade']+'.</p>'
                     '<p>Esta versão de homologação usa a sessão do Portal para restringir o acesso. '
                     'Não existe inscrição automática em campanhas.</p></details>'
                     '<details id="preferencias"><summary>Preferências de cookies</summary>'
                     '<p>Somente o acesso autenticado é necessário. Não ativamos publicidade, medição de audiência ou outros recursos opcionais.</p>'
                     '</details></footer>')
            docs[page]=('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                        '<meta name="robots" content="noindex,nofollow"><title>'+title+'</title><meta name="description" content="'+desc+'">'
                        '<style>'+self.css.replace('COR137',data['cor'])+'</style></head><body>'
                        '<header><strong>'+brand+'</strong><nav aria-label="Páginas">'+nav+'</nav></header>'
                        '<main>'+body+'</main>'+privacy+'</body></html>')
        return docs
    css="""*{box-sizing:border-box}body{margin:0;color:#232320;font:17px/1.65 system-ui,sans-serif;overflow-wrap:anywhere;border-top:9px solid COR137}
header,section,footer{padding:clamp(20px,5vw,70px) max(6%,(100% - 1040px)/2)}header,nav{display:flex;gap:1rem;justify-content:space-between;align-items:center;flex-wrap:wrap}
header{padding-block:25px;border-bottom:1px solid #ddd}header strong{font-size:1.35rem;letter-spacing:-.045em}a{color:inherit;text-underline-offset:.28em}
section:first-child{background:linear-gradient(120deg,#f7f6f2,white);border-bottom:4px solid COR137}
h1,h2{font-size:clamp(2.2rem,5.6vw,4.6rem);letter-spacing:-.05em;line-height:1.05;text-wrap:balance;max-width:21ch}
h2{font-size:clamp(1.65rem,4vw,2.65rem)}p{max-width:65ch}ul{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(15rem,100%),1fr));gap:1rem;padding:0}
li{padding:1.3rem;border-top:4px solid COR137;background:#f6f5f2}.action{display:inline-block;color:white;background:#242422;text-decoration:none;padding:.8rem 1.4rem;border-radius:.7rem;max-width:100%}
summary{cursor:pointer;min-height:46px}footer{background:#f6f5f2;border-top:1px solid #ddd}a:focus-visible,summary:focus-visible{outline:3px solid #5757a3;outline-offset:3px}"""
    def review(self,r,ver,i,docs):
        expected={'inicio','servicos','contato'} if r['kind']=='site' else {'inicio'}
        self.need(set(docs)==expected)
        result={}
        for page,html in docs.items():
            check=Pagina137()
            check.feed(html)
            check.close()
            self.need(not check.bad and len(check.titles)==1 and {'privacidade','preferencias',page}<=check.ids and
                      all(_h137.escape(i[k]) in html for k in ['marca','privacidade','responsavel','dados','contato']) and
                      all(html.count(marker)==1 for marker in ('<title>','<footer>','<style>','name="viewport"','name="description"','<main>')) and
                      'Política de Privacidade' in html and 'Preferências de cookies' in html)
            links={'mailto:'+i['contato']}
            if len(expected)>1:links.update(self.url(r['pid'],ver,p) for p in expected)
            else:links.update(('#inicio','#servicos','#contato'))
            self.need(set(check.links)==links and all(v[1:] in check.ids for v in check.links if v.startswith('#')))
            result[page]=dict(sha=self.digest(html),links=len(check.links),privacidade=True,opcionais=0)
        return result
    def seal(self,r,ver,docs,report,inputs):
        return self.digest([r['k'],r['oid'],r['n'],r['kind'],r['pid'],ver,docs,report,inputs])
    def read(self,d,r):
        v=d.execute('select * from versoes137 where pid=? and ver=?',(r['pid'],r['ver'])).fetchone()
        self.need(v,'A prévia desta versão está indisponível.')
        docs=_j137.loads(v['body'])
        i=_j137.loads(r['inputs'])
        audit=self.review(r,r['ver'],i,docs)
        self.need(audit==_j137.loads(v['report']) and r['hash']==v['hash']==self.seal(r,r['ver'],docs,audit,i),
                  'O conteúdo mudou. A versão não foi liberada.')
        if r['state']=='done':
            self.need(r['approved']==r['hash'] and d.execute(
                'select 1 from entregas137 where pid=? and ver=? and hash=?',(r['pid'],r['ver'],r['hash'])).fetchone())
        return docs
    def state(self,d,r,stage,note):
        self.need(d.execute('update work83 set stage=?,rev=rev+1,at=? where k=? and number=? and oid=? and stage=?',
            (stage,self.g['now80'](),r['k'],r['n'],r['oid'],r['state'])).rowcount==1)
        self.need(d.execute('update projetos137 set state=? where k=? and n=? and state=?',
            (stage,r['k'],r['n'],r['state'])).rowcount==1)
        self.g['event83'](d,r['n'],'Faísca',stage,note)
    def produce(self,d,r,inputs,revise):
        # Toda a montagem e o registro usam a mesma transação da solicitação.
        self.state(d,r,'work','O Faísca iniciou os ajustes.' if revise else 'O Faísca iniciou a produção do site.')
        ver=r['ver']+1
        docs=self.build(r,ver,inputs)
        audit=self.review(r,ver,inputs,docs)
        seal=self.seal(r,ver,docs,audit,inputs)
        d.execute('insert into versoes137 values(?,?,?,?,?,?)',
                (r['pid'],ver,seal,self.pack(docs),self.pack(audit),self.g['now80']()))
        d.execute('update projetos137 set ver=?,hash=?,inputs=? where k=? and n=?',
                  (ver,seal,self.pack(inputs),r['k'],r['n']))
        r=self.get(d,r['n'],r['k'])
        self.need(self.read(d,r)==docs)
        self.state(d,r,'review','Versão '+str(ver)+' conferida. Abra a prévia para aprovar ou ajustar os dados.')
    def view(self,d,r,detail):
        self.need(detail['stage']==r['state'])
        self.authorize(d,r,detail)
        inputs=_j137.loads(r['inputs'] or '{}')
        site=dict(pid=r['pid'],kind=self.formats[r['kind']],ver=r['ver'],hash=r['hash'],
                  labels=self.fields,values=[inputs.get(k,'#F9941D' if k=='cor' else '') for k in self.names])
        if r['ver']:
            site['pages']={name:self.url(r['pid'],r['ver'],name) for name in sorted(self.read(d,r),key=('inicio','servicos','contato').index)}
        detail.update(site137=site,moves={})
        return detail
    def original(self,d,b,k='',p='',who='',edit=False,money=False):
        return self.g['_original83'](d,b,k,p,who,edit,money)
    def work(self,d,b,k='',p='',who='',edit=False,money=False):
        n=b.get('num','')
        act=b.get('action','list')
        if not self.dev() or act=='list' or type(n)!=str or not n:
            return self.original(d,b,k,p,who,edit,money)
        row=self.get(d,n,k if k else None)
        if row is None:return self.original(d,b,k,p,who,edit,money)
        self.need(act=='detail' or (k and not p and act in ('brief','approve','revise','add','move')),
                  'O Faísca conduz a implantação deste contrato.',403)
        if p:
            detail=self.original(d,b,k,p,who,edit,money)
            detail['moves']={}
            return detail
        self.need(k and not p)
        def info():return self.original(d,dict(action='detail',num=n),k,who=who)
        detail=info()
        if act=='detail':
            if not detail['allowed'] or detail['access']!='Ativo':
                detail.update(moves={},allowed=False)
                return detail
            return self.view(d,row,detail)
        self.authorize(d,row,detail)
        self.need(d.in_transaction and type(b.get('rev')) is int and b.get('rev')==detail['rev'] and row['state']==detail['stage'])
        if act in ('add','move'):
            return self.original(d,b,k,p,who,edit,money)
        self.need(act in detail['moves'])
        if act!='brief':
            self.need(row['state']=='review' and b.get('hash137')==row['hash'] and b.get('ver137')==row['ver'])
            self.read(d,row)
        if act=='approve':
            self.need(b.get('confirmed') is True,'Confirme a aprovação desta versão.',422)
            # O próprio Portal registra o aceite. Falha de leitura reverte inclusive o aceite.
            self.original(d,b,k,who=who)
            self.need(info()['stage']=='done')
            d.execute('insert into entregas137 values(?,?,?,?)',(row['pid'],row['ver'],row['hash'],self.g['now80']()))
            d.execute("update projetos137 set state='done',approved=hash where k=? and n=?",(k,n))
            self.g['event83'](d,n,'Faísca','done','Site entregue no Portal Dev após aprovação da versão '+str(row['ver'])+'.')
        else:
            i=self.brief(b.get('values'),row['kind'])
            revise=act=='revise'
            if revise:self.need(i!=_j137.loads(row['inputs']),'Altere os dados que deseja revisar antes de solicitar outra prévia.',422)
            self.need(detail['stage']==('review' if revise else 'brief'))
            brief=['Site privado no Portal Dev',i['servicos'],'Identidade visual '+i['cor']] if row['kind']=='site' else (
                [i['acao'],i['titulo'],'Contato por e-mail'] if row['kind']=='landing' else [i['titulo'],i['servicos'],i['contato']])
            self.original(d,dict(b,values=brief,note='Cliente atualizou o briefing e solicitou nova versão.'),k,who=who)
            stage='revise' if revise else 'ready'
            self.need(info()['stage']==stage)
            d.execute('update projetos137 set state=? where k=? and n=?',(stage,k,n))
            d.execute('update work83 set brief=? where k=? and number=?',(self.pack(brief),k,n))
            self.produce(d,self.get(d,n,k),i,revise)
        return self.view(d,self.get(d,n,k),info())
    def page(self,d,k,params):
        self.need(self.dev() and k and set(params)=={'site137','v','pagina'} and all(len(a)==1 for a in params.values()),'Página indisponível.',404)
        r=d.execute('select * from projetos137 where pid=? and k=?',(params['site137'][0],k)).fetchone() if self.exists(d) else None
        self.need(r and r['state'] in ('review','done') and params['v'][0]==str(r['ver']),'Página indisponível.',404)
        detail=self.original(d,dict(action='detail',num=r['n']),k)
        self.authorize(d,r,detail)
        self.need(detail['stage']==r['state'])
        docs=self.read(d,r)
        self.need(params['pagina'][0] in docs,'Página indisponível.',404)
        return docs[params['pagina'][0]]
