"""Montagem e publicação de exemplos autorizados. Não carrega pedidos no acesso público."""
import hashlib as hash138
import html as html138
import re as re138
import json as json138
import time as time138
from urllib.parse import urlencode as encode138

def digest138(value):
    return hash138.sha256(json138.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def fields138(kind,draft):
    name,offer,menu,color=CASES138[kind]
    return [name,draft['titulo'],draft['texto'],menu,draft['botao'],'contato@example.test',name,
            'privacidade@example.test','Demonstração fictícia. Não coletamos mensagens ou dados para campanhas.',color]

def link138(slug,page):
    return '/contratar/?'+encode138(dict(mostra138=slug,pagina=page))


def style138(kind):
    art={
    'site':'''background:linear-gradient(90deg,transparent 47%,#462818 47% 50%,transparent 50%),linear-gradient(0deg,transparent 49%,#462818 49% 52%,transparent 52%),repeating-linear-gradient(90deg,#b46838 0 3px,#cd8652 3px 7px,#c37743 7px 10px);border:10px solid #734329;box-shadow:12px 16px #ecc59b;border-radius:5px''',
    'onepage':'''background:radial-gradient(ellipse 31% 47% at 77% 79%,#c9df85 99%,transparent),radial-gradient(ellipse 35% 44% at 24% 29%,#3d7963 99%,transparent),radial-gradient(ellipse 42% 58% at 73% 47%,#255a46 99%,transparent),#a5c495;border-radius:51% 49% 12% 49%;box-shadow:10px 12px #e4ebce''',
    'landing':'''background:radial-gradient(circle at 34% 31%,#ffd294 0 17%,transparent 17.5%),repeating-radial-gradient(ellipse at 79% 88%,transparent 0 11px,#4b3267 11px 13px),#ccb9ec;border-radius:55% 55% 6% 6%;box-shadow:12px 14px #f7dfd4'''}[kind]
    return '''.demo138{text-align:center;padding:.48rem .85rem;background:#22221f;color:#fff;font-size:.82rem}
    h1{font-size:clamp(2.3rem,4.5vw,4rem);margin:.12em 0 .45em}h2{margin-top:0}
    #inicio{display:flow-root}#inicio::before{content:"";display:block;width:31%;aspect-ratio:1.06;float:right;margin:1rem 1rem 1.6rem 3rem;box-sizing:border-box;'''+art+'''}
    #inicio p{max-width:53ch}#exemplo{font-size:.94rem;margin:0 0 1.2rem}
    @media(max-width:740px){#inicio::before{width:100%;aspect-ratio:2.55;float:none;margin:0 auto 2rem}nav{gap:1em}section{padding-block:2.1rem}}
    '''

def release138(engine,r,draft,docs,slug,start):
    if not (engine.dev() and r['state']=='done' and r['hash']==r['approved'] and r['ver']>0 and
            re138.fullmatch('[0-9a-f]{32}',slug) and validate138(draft)):raise ValueError('Aprovação necessária')
    kind=r['kind']
    inputs=engine.brief(fields138(kind,draft),kind)
    if json138.loads(r['inputs'])!=inputs or docs!=engine.build(r,r['ver'],inputs):raise ValueError('Somente exemplos fechados')
    report=engine.review(r,r['ver'],inputs,docs)
    if r['hash']!=engine.seal(r,r['ver'],docs,report,inputs):raise ValueError('Versão divergente')
    pages={}
    for name,text in docs.items():
        for key in docs:
            text=text.replace(html138.escape(engine.url(r['pid'],r['ver'],key)),html138.escape(link138(slug,key)))
        text=text.replace('Esta versão de homologação usa a sessão do Portal para restringir o acesso.',
                          'Este exemplo temporário não exige login. O endereço de e-mail é fictício.')
        text=text.replace('Somente o acesso autenticado é necessário.', 'Este exemplo não usa cookies opcionais.')
        text=text.replace('<body>', '<body><div class="demo138">Imagine Sites · Exemplo fictício de homologação</div>')
        text=text.replace('<style>','<style>'+style138(kind))
        text=text.replace('O botão abre seu aplicativo de e-mail. Nenhuma mensagem é enviada automaticamente.',
                          'O endereço é fictício e não recebe mensagens.')
        text=text.replace('<a class="action" href="mailto:contato@example.test">','<a class="action" href="#exemplo">')
        text=text.replace('<footer>','<footer><p id="exemplo">Demonstração sem envio de e-mail. Nenhuma mensagem é coletada.</p>')
        text=text.replace('<p>contato@example.test</p>','<p>Contato de demonstração</p>')
        parser=Pagina137()
        parser.feed(text)
        parser.close()
        links={link138(slug,k) for k in docs} if len(docs)>1 else {'#inicio','#servicos','#contato'}
        if (parser.bad or set(parser.links)!=links|{'#exemplo'} or 'site137=' in text or r['pid'] in text
            or any(k.startswith('#') and k[1:] not in parser.ids for k in parser.links)
            or any(v not in text for v in ['noindex,nofollow','id="privacidade"','id="preferencias"'])):
            raise ValueError('Navegação inválida')
        pages[name]=text
    return dict(kind=kind,slug=slug,start=start,end=start+7*86400,hash=digest138(pages),pages=pages)

def render138(releases,params,now):
    if set(params)!={'mostra138','pagina'} or any(len(x)!=1 for x in params.values()):return
    slug=params['mostra138'][0]
    if not re138.fullmatch('[a-f0-9]{32}',slug):return
    found=releases.get(slug)
    if not found or found['slug']!=slug or not found['start']<=now<found['end']<=found['start']+7*86400:return
    if digest138(found['pages'])!=found['hash']:return
    return found['pages'].get(params['pagina'][0])

def lab138(g,user,rows,visit,call,start):
    # Somente em processo de homologação descartável e com compradores fictícios.
    if not (g['sites137'].dev() and user['demo'] and g.get('lab_isolated138') is True):raise RuntimeError('Ambiente inválido')
    result={}
    templates={}
    for item in sorted(rows,key=lambda x:x['offer']):
        kind=item['offer']
        n=item['num']
        def act(action,**kw):return g['client83'](user,dict(action=action,num=n,**kw))
        fresh=act('detail')
        if not (fresh['stage']=='brief' and fresh['allowed'] and fresh['access']=='Ativo'):raise ValueError()
        ai=call(kind,'gerar')
        if ai['status']!='aprovado' or not validate138(ai['conteudo']):raise RuntimeError('Aguardando redação ou auditoria')
        draft=ai['conteudo']
        templates[kind]={k:draft[k] for k in ('convite','botao')}
        engine=g['sites137']
        engine.editorial=templates.copy()
        view=act('brief',rev=fresh['rev'],values=fields138(kind,draft))
        p=view['site137']
        if view['stage']!='review' or draft['titulo'] not in visit(user,p['pages']['inicio']):raise ValueError()
        if call(kind,'ler')['conteudo']!=draft:raise ValueError('Conteúdo não auditado')
        # Aceite de teste explícito. Nunca executar no caminho de clientes.
        approved=act('approve',rev=view['rev'],ver137=p['ver'],hash137=p['hash'],confirmed=True)
        if approved['stage']!='done' or approved['site137']['hash']!=p['hash']:raise ValueError()
        with g['transaction80']() as d:
            row=engine.get(d,n,user['k'])
            docs=engine.read(d,row)
            slug=_sec137.token_hex(16)
            rec=release138(engine,row,draft,docs,slug,start)
            for key in docs:
                params={'mostra138':[slug],'pagina':[key]}
                assert render138({slug:rec},params,start)==rec['pages'][key]
                assert render138({slug:rec},params,rec['end']) is None
            result[slug]=rec
    if set(templates)!=set(CASES138) or len(result)!=3:raise ValueError()
    return dict(releases=result,templates=templates,usage={k:ai[k] for k in ('teto','usado','reservado','disponivel','chamadas')})
