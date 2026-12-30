"""Extensão do Imagine Admin. O acesso e o segundo fator permanecem na Conta."""
def privado109(db,scope,pid):
    row=db.execute('select v,data from changes where org=? and who=? and app=? and id=? order by v desc limit 1',
                   (*scope,pid)).fetchone()
    return (row[0],json.loads(row[1])) if row else (0,dict(jobs=[],notes=[]))

def conferir109(c):
    """Análise local do conteúdo salvo. Sem rede, navegação ou estimativas de tráfego."""
    pages=c.get('pages',[])
    checks=[]
    def test(ok,tab,label,help,page=0):
        checks.append(dict(ok=bool(ok),tab=tab,label=label,help=help,page=page))
    test(all(c.get(x) for x in ('name','offer','goal','brief')),'briefing','Briefing','Defina oferta, público e ação esperada.')
    test(c.get('brand') and c.get('tone'),'marca','Identidade','Informe marca e tom de voz.')
    test(c.get('domain'),'briefing','Endereço pretendido','Confirme o domínio. A análise não consulta DNS.')
    test(SitesPrivacy.valid(c),'briefing','Dados de privacidade',SitesPrivacy.missing)
    test(pages,'paginas','Página inicial','Monte a página inicial.')
    for i,p in enumerate(pages):
        name=(p.get('title') or 'Página')+' · '
        if SitesPrivacy.valid(c) and all(k in p for k in ('title','headline','copy','benefits','cta','url')):
            html=SitesClienteDev.sample_for(c,p,True)
            ok=html.count('<footer')==1 and html.endswith(SitesPrivacy.footer(c))
        else:ok=False
        test(ok,'briefing',name+'Política e preferências','Revise a privacidade e confira a prévia.',i)
        test(p.get('headline') and p.get('copy') and p.get('benefits'),'paginas',name+'Conteúdo','Preencha chamada, texto e benefícios.',i)
        test(p.get('cta') and (p.get('url') or '').startswith('https://'),'paginas',name+'Ação','Confira o botão e o destino HTTPS.',i)
        test(p.get('meta') and p.get('description') and p.get('term'),'busca',name+'Busca','Defina título, descrição e tema.',i)
        test(p.get('meta') and sum(1 for x in pages if x.get('meta','').casefold()==p['meta'].casefold())==1,'busca',name+'Título próprio','Use um título exclusivo para cada página.',i)
        if c.get('kind')=='Landing page':
            test(p.get('form'),'busca',name+'Conversão','Descreva os campos e a finalidade do formulário.',i)
    return checks

class EquipeSites109(SitesClienteDev):
    """Reutiliza as validações de projeto sem assumir a identidade do cliente."""
    def __init__(self,db,actor,b,perms):
        self.scope=(O,P,'sites')
        self.internal=(O,P,'sites-equipe109')
        self.today=now24().date().isoformat()
        self.q={}
        self.tab='inicio'
        self.b=None
        self.actor=actor
        self.rights=perms
        self.pid=b.get('id','')
        must48(isinstance(self.pid,str) and len(self.pid)<=64)
        self.load(db)
        self.sv,self.staff=privado109(db,self.internal,self.pid)
        self.db109=db

    def row109(self,k,r):
        v,at,d=r
        c=self.config(d)
        sv,s=privado109(self.db109,self.internal,k)
        tickets=d.get('tickets',[])
        return dict(id=k,name=c.get('name') or 'Sem nome',v=v,sv=sv,rev=d.get('rev',0),kind=c.get('kind','Onepage'),
            state=d.get('state','Rascunho'),arch=bool(d.get('arch')),ready=bool(d.get('state')=='Aprovado' and d.get('checked') and d.get('checked')==d.get('rev') and SitesPrivacy.current(self.scope,k,d)),
            date=at,owner=s.get('owner',''),due=s.get('due',''),priority=s.get('priority','Normal'),
            opened=sum(not t.get('closed') for t in tickets),pages=len(c['pages']),
            auto=(s['jobs'] or [{}])[0].get('status',''))

    def view109(self,b):
        if not self.pid:
            return dict(rows=[self.row109(k,r) for k,r in self.projects.items()],today=self.today,rights=self.rights,**painelIA109(self.db109))
        trail=[dict(tab=k,title=t,note=m,done=v) for k,t,m,v in self.stages()]
        history=[dict(version=x,at=at,event=label) for x,at,label in self.db109.execute(
          'select v,at,action from changes where org=? and who=? and app=? and id=? order by v desc limit 120',self.key)]
        prior=self.past(self.db109,str(b['snapshot'])) if b.get('snapshot') else None
        return dict(row=self.row109(self.pid,self.projects[self.pid]),rights=self.rights,config=self.c,
           stages=trail,privacy_ok=SitesPrivacy.valid(self.c),checks=conferir109(self.c),history=history,prior=prior,staff=self.staff,tickets=self.tickets,
           reason=self.data.get('reason',''),**painelIA109(self.db109))

    def save109(self,event):
        save24(self.db109,self.internal,self.pid,self.sv,event+' · '+self.actor[:40],self.staff)
        self.db109.commit()

    def dispatch109(self,b):
        action=b['action']
        if action=='get':return self.view109(b)
        db=self.db109
        must48(bool(self.pid) or action=='novo')
        must48(type(b.get('v')) is int and b['v']==self.version and type(b.get('sv')) is int and b['sv']==self.sv,
               'Há uma versão mais recente. Atualize antes de continuar.')
        must48(not self.archived or action=='archive','Reative o projeto antes de fazer alterações.')
        fields=b.get('fields',{})
        must48(type(fields) is dict and len(fields)<30 and all(isinstance(t,str) and len(t)<=6200 and '\0' not in t for t in fields.values()))
        txt=lambda k,n,optional=False:text24(fields,k,n,optional)
        staff=self.staff
        if action=='planejar':
            due=txt('due',10,True)
            if due:day24(due)
            priority=txt('priority',10)
            must48(priority in ('Alta','Normal','Baixa'))
            staff.update(owner=txt('owner',80,True),due=due,priority=priority)
            self.save109('Planejamento atualizado')
        elif action=='nota':
            must48(len(staff['notes'])<40,'Limite de notas deste piloto atingido.')
            staff['notes'].append(dict(author=self.actor[:55],at=self.today,note=txt('note',440)))
            self.save109('Nota interna')
        elif action=='resposta':
            t=self.tickets[self.index(fields['pos'],len(self.tickets))]
            must48(not t.get('closed') and fields.get('confirm')=='sim' and len(t.get('responses109',[]))<12)
            t.setdefault('responses109',[]).append(dict(at=self.today,text=txt('answer',600)))
            t['closed']=fields.get('close')=='sim'
            save24(db,self.scope,self.pid,self.version,'Equipe · Resposta de manutenção',self.data)
            db.commit()
        else:
            must48(action in ('novo','briefing','marca','material','retirar','pagina','mover','remover','busca','restore','archive','review','fix','fechar','reabrir'))
            if action=='novo':
                must48(not self.pid)
                if fields.get('scenario'):
                    must48(self.rights['ia'] and fields['scenario'] in CENARIOS109 and fields['kind'] in self.formats)
                    self.scenario109=fields['scenario']
                    fields=briefing109(self.scenario109,fields['kind'])
            if action in ('briefing','marca','material','retirar','pagina','mover','remover','busca','restore'):
                must48(self.state!='Em revisão','Solicite ajustes antes de editar a versão em revisão.')
                if self.approved:must48(fields.get('rewrite')=='sim','Confirme que deseja iniciar outra revisão.')
            if action=='pagina' and fields.get('pos')==str(len(self.pages)):
                must48(len(self.pages)<40,'O limite de páginas do piloto foi atingido.')
            self.b=dict(fields,op=action,id=self.pid,v=str(self.version))
            self.change(db)
        return dict(id=self.pid,ok=True)

def sitesAdmin109(db,ctx,u,s,b):
    must48(not PROD56 and ENV56=='dev' and ctx.app=='sites' and permits48(u,'sites','consultar'))
    rights={k:bool(permits48(u,'sites',k)) for k in ('editar','criar','aprovar','excluir','exportar')}
    rights['ia']=bool(u['id']==ROOT48 and rights['editar'] and rights['aprovar'] and permits48(u,'agents','total'))
    action=b.get('action')
    must48(isinstance(action,str))
    if action!='get':
        needed={'novo':'criar','archive':'excluir','fix':'aprovar'}.get(action,'editar')
        must48(rights[needed])
        if action in ('fix','resposta','archive','review') or (action=='novo' and type(b.get('fields')) is dict and b['fields'].get('scenario')):
            if action=='novo':must48(rights['ia'])
            extra48(db,ctx,u,s,b)
    try:
        with closing(openPanel24()) as a:
            if action!='get':a.execute('begin immediate')
            obj=EquipeSites109(a,str(ctx.actor),b,rights)
            result=obj.dispatch109(b)
        if action!='get':ctx.log(db,'Sites · '+action,obj.pid)
        return result
    except (ValueError,Invalid80) as exc:
        raise Deny48(str(exc)[:140] if type(exc)==ValueError and str(exc).startswith(('Este ','Use ','Preencha ','Revise ','Escolha ','Informe ','Confira ','Confirme ','O limite','A versão','Esse ','Limite ','Complete ')) else 'Confira os campos do projeto.')
    except (KeyError,IndexError,PermissionError,TypeError):
        raise Deny48('Projeto ou ação indisponível.')
