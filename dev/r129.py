"""Dev · menus próprios de Sites e SEO no acesso pela Conta."""
from pathlib import Path
import os,sys,hashlib,runpy,inspect,traceback,textwrap

def native129(g):
    from html import escape
    assert g['ENV56']=='dev' and not g['PROD56']
    def install(name,k):
        parent=g[name]
        class Cliente129(parent):
            names=dict(parent.names)
            names.update(consumo='Consumo',ampliar='Contratar e ampliar')
            icons=dict(parent.icons,consumo=parent.icons['relatorios'],ampliar='M12 5v14M5 12h14')
            tips=dict(parent.tips,consumo='Confira o projeto selecionado no topo. Os números refletem os registros desse projeto.',
                      ampliar='Escolha o que deseja mudar. No Portal, confira a proposta antes de confirmar. Seu plano atual será mantido até a confirmação.')
            def __init__(self,*a,**kw):
                super().__init__(*a,**kw)
                if self.tab in ('consumo','ampliar'):g['require'](self.b is None)
            def screen(self,body):
                h,nonce,cc=super().screen(body)
                a,sep,b=h.partition('</header>')
                old='<a href="'+escape(g['ORIGIN']['portal']+'/via-conta/painel')+'">'+self.icon('plano')+'Central Financeira</a>'
                if old in a:a=a.replace(old,'',1)
                return a+sep+b,nonce,cc
            def render(self,db):
                if self.tab not in ('consumo','ampliar'):return super().render(db)
                self.robot=self.icon('geo')
                if self.tab=='ampliar':
                    body=g['links127'](k).replace('<h2>Contratar e ampliar</h2>','<h2>O que você quer fazer?</h2>')
                    return '<div class="product127" data-product129>'+body+'</div>'
                if k=='sites':
                    title='Uso do projeto'
                    metrics=[('paginas','Páginas',len(self.pages),'No projeto'),('marca','Materiais',len(self.materials),'Referências'),
                             ('versoes','Versão',('v'+str(self.rev)) if self.rev else '—','Conteúdo atual'),
                             ('manutencao','Solicitações',self.opened,'Em aberto')]
                    note='Os números acompanham a produção do site. Consulte o histórico para comparar versões.' if self.pid else 'Selecione um projeto ou comece pelo briefing para acompanhar a produção.'
                    targets=[('projetos','Ver projetos'),('versoes','Histórico de versões')] if self.pid else [('briefing','Criar briefing')]
                else:
                    title='Uso do projeto e resultados do mês'
                    y,m=self.month.split('-')
                    metrics=[('paginas','Páginas',len({r[2]['c']['url'] for r in self.pages.values()}),'URLs distintas'),
                             ('temas','Temas',len(self.listing('tema')),'Ativos'),('conteudos','Conteúdos',len(self.listing('conteudo')),'Registrados'),
                             ('desempenho','Cliques',sum(z['hits'] for dt,i,z in self.manual) if self.manual else '—',m+'/'+y)]
                    note='Páginas, temas e conteúdos mostram o total atual. Os cliques somam os registros do mês. Um traço indica que ainda não há dados.'
                    targets=[('desempenho','Ver desempenho'),('relatorios','Abrir relatórios')] if self.pid else [('projeto','Configurar domínio')]
                cards=''.join('<a href="'+escape(self.link(t))+'"><span>'+self.icon(t)+label+'</span><strong>'+escape(str(v))+'</strong><p>'+hint+'</p></a>' for t,label,v,hint in metrics)
                return '<div class="metrics" data-product129>'+cards+'</div><section class="card"><h2>'+title+'</h2><p>'+note+'</p><p>'+' · '.join(self.a(t,l) for t,l in targets)+'</p></section>'
        g[name]=Cliente129
    install('SeoClienteDev','seo')
    install('SitesClienteDev','sites')

def patch129(src,picture):
    marker='    adapt127(globals())\n'
    assert src.count(marker)==1 and 'def native129(' not in src
    return src.replace(marker,marker+textwrap.indent(inspect.getsource(native129)+'\nnative129(globals())\n','    '),1)

def check129(g):
    from tempfile import TemporaryDirectory
    from types import SimpleNamespace
    from pathlib import Path
    old=g.copy()
    try:
        with TemporaryDirectory() as d:
            g.update(DB=Path(d)/'qa.sqlite',O='org-qa',P='person-qa',EMAIL='qa@example.test')
            for k in ('sites','seo'):
                for tab in ('inicio','consumo','ampliar'):
                    h,n,c=g['area24'](SimpleNamespace(headers={}),k,'painel',True,g['ORIGIN'][k],g['AUTH']+'='+'h'*64,'','t='+tab)
                    assert n and c is None and 'data-'+k+'-client=' in h
                    assert h.count('Voltar ao Portal')==1 and 'Central Financeira' not in h and '/financeiro/' not in h
                    assert 't=consumo' in h and 't=ampliar' in h and 'Contratar e ampliar' in h
                    if tab!='inicio':assert 'data-product129' in h
                    if tab=='ampliar':
                        assert '/contratar/#consulta/'+k+'/upgrade' in h and '/contratar/#consulta/'+k+'/adicional' in h
                        assert '/contratar/#ampliar/'+('site' if k=='sites' else 'seo') in h
                    print('CHECK painel',k,tab,'OK')
            assert 'product127' in g['PAGE74'] and 'product127' in g['agentView2612']
    finally:g.update(old)

if __name__=='__main__':
    try:
        assert sys.flags.isolated and __debug__ and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
        def approved(n,digests):
            p=Path.cwd()/('r'+str(n)+'.py')
            assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
            assert hashlib.sha256(p.read_bytes()).hexdigest() in digests
            return runpy.run_path(str(p))
        a=approved(126,{'b9e72736262c3fc40b979fa802f0ea8850111466407ec0efe2bf866c35ac08d4'})
        b=approved(127,{'b1dd9748a7906b3749f2cf0471f345a7a6a407c06b53e6940658cc593aee171e','e5106c91f1138eb8c57e485957b913de3c19bc9787d3db19b9220dcccb0d6228'})
        a['deploy'](sys.argv[1],129,lambda s,p:b['patch127'](a['patch126'](s,p),p),patch129,check129)
        print('R129',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)
