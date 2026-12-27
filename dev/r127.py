"""Dev · áreas operacionais, consumo, contratações e ampliação."""
from pathlib import Path
import os,sys,inspect,hashlib,runpy,traceback
def adapt127(g):
    import re,json,functools
    from html import escape
    assert not g['PROD56'] and g['ENV56']=='dev'
    def exact(s,a,b):
        if s.count(a)!=1:raise ValueError('ponto '+format(len(a),'010x')+' n='+str(s.count(a)))
        return s.replace(a,b,1)
    def style(h):
        i=h.index('</style>')
        return h[:i]+css+h[i:]
    css="""
.product127{margin:16px 0;display:grid;gap:16px;font:14px/1.55 system-ui,sans-serif;color:#192337;min-width:0}.product127 section{background:white;padding:20px;border:1px solid #e1e4e9;border-radius:15px;min-width:0}
.product127 :is(h2,h3){font-weight:730;color:#192337;letter-spacing:-.03em;margin:0 0 6px}.product127 h2{font-size:21px}.product127 h3{font-size:16px}
.product127 p{font-size:14px;color:#566478;line-height:1.5;margin:4px 0 12px}.product127 .links127{display:flex;gap:10px;flex-wrap:wrap}
.product127 .links127 a,.product127>summary,.product127 details>summary{display:inline-flex;align-items:center;background:white;border:1px solid #d6dce4;border-radius:10px;color:#202a38;text-decoration:none;font:660 13px/1.35 system-ui,sans-serif;padding:11px 14px;min-height:44px;cursor:pointer;box-sizing:border-box}
.product127 summary:after{content:'＋';padding-left:10px}.product127 details[open]>summary:after{content:'−'}.product127 details[open]>summary{margin-bottom:10px}
.product127 .links127 a:first-child{background:#f9941d;border-color:#f9941d;color:#192337}.product127 .links127 a:hover{border-color:#c07216;background:#fff3e2;color:#192337}
.product127 .grade127{display:flex;gap:18px;flex-wrap:wrap;margin:15px 0}.grade127 div{border-left:2px solid #f9941d;padding-left:12px;min-width:120px;flex:1}.grade127 b{display:block;font-size:21px;line-height:1.4}.grade127 small{font-size:13px;color:#596677}
.product127 progress{width:100%;accent-color:#f9941d}.product127 .switch127{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-start}.product127 .switch127:has(details[open]){display:grid;grid-template-columns:1fr}
.product127 :focus-visible{outline:3px solid #914c05;outline-offset:2px}
"""
    portal=g['ORIGIN']['portal']+'/contratar/#'
    assert re.fullmatch(r'https://portal-dev[.][a-z0-9.]+/contratar/#',portal)
    defs={
    'sites':('Sites','Solicite uma página adicional ou a ampliação do seu projeto.'),
    'performance':('Performance','Inclua um canal ou solicite uma revisão da verba de mídia.'),
    'agents':('Agentes de IA','Amplie sua equipe com licenças adicionais ou mude a quantidade de agentes.'),
    'universidade':('Universidade','Solicite acesso a uma trilha ou novas vagas para sua equipe.'),
    'social':('Social','Solicite mais peças para o mês ou avalie a mudança de plano.'),
    'seo':('SEO','Solicite mais páginas e temas ou avalie outro plano para seu domínio.'),
    'crm':('CRM','Solicite novos acessos para a equipe ou uma mudança de plano.'),
    'whatsapp':('WhatsApp','Solicite números adicionais, recursos de voz ou uma mudança de plano.')}
    def links(k):
        opts={'sites':[('site','Site completo'),('onepage','One Page'),('landing','Landing Page')],'universidade':[]}.get(k,[(k,'Nova contratação')])
        new=[('ampliar/'+key,label) for key,label in opts] or [('consulta/'+k+'/contratacao','Nova contratação')]
        choices=new+[('consulta/'+k+'/'+code,title) for code,title in [('adicional','Adicionais'),('upgrade','Upgrade')]]
        buttons=''.join('<a href="'+escape(portal+path,quote=True)+'">'+label+'</a>' for path,label in choices)
        return '<section><h2>Contratar e ampliar</h2><p>'+defs[k][1]+' Revise sua escolha no Portal antes de confirmar.</p><div class="links127">'+buttons+'</div></section>'
    def grade(rows):
        return '<div class="grade127">'+''.join('<div><small>'+escape(t)+'</small><b>'+escape(str(n))+'</b></div>' for t,n in rows)+'</div>'
    def tools(k,stats):
        return '<div class="product127"><div class="switch127"><details><summary>Consumo</summary><section><h2>Consumo · '+defs[k][0]+'</h2>'+stats+'</section></details><details><summary>Contratar e ampliar</summary>'+links(k)+'</details></div></div>'
    g.update(tools127=tools,links127=links)
    workspace=g['workspace24']
    def scope127(db,scope,q,post):
        k=scope[2]
        body=workspace(db,scope,q,post)
        if k not in defs:return body
        data=g['all24'](db,scope)
        items=[r[2] for r in data.values() if not r[2].get('arch')]
        fields=[('Projetos ativos',len(items)),('Arquivados',len(data)-len(items))]
        msg='Atividade registrada na sua área.'
        if k=='universidade':
            lib=g['teach49']();hist=g['history118']()
            valid=[(len(g['current118'](i,data[i][2],z[1],hist).get('passed',{})) if i in data else 0,len(z[1])) for i,z in lib.items()]
            fields=[('Atividades concluídas',str(sum(x for x,y in valid))+' de '+str(sum(y for x,y in valid))),('Trilhas completas',str(sum(x==y and y>0 for x,y in valid))+' de '+str(len(lib)))]
            msg='O progresso considera a versão vigente das aulas.'
        if k=='seo':
            fields+=[('Registros de posição',sum(len(x.get('series',{})) for x in items)),('Cliques registrados',sum(v.get('hits',0) for x in items for v in x.get('series',{}).values()))]
            msg='Soma do histórico manual dos projetos ativos. Consulte os detalhes por página.'
        if k=='sites':
            fields+=[('Versões atuais',sum(bool(x.get('rev')) for x in items))]
            msg='Consulte o histórico de revisões em cada projeto.'
        if k=='performance':
            fields=[('Planos ativos',len(items)),('Registros de mídia',sum(len(x.get('series',{})) for x in items))]
            msg='Veja verba, anúncios e indicadores em Minhas campanhas.'
        if k=='agents':fields=[('Agentes em configuração',len(items)),('Arquivados',len(data)-len(items))]
        show=tools(k,grade(fields)+'<p>'+msg+'</p>')
        return show+body
    g['workspace24']=scope127
    oldbox=g['box24']
    def box127(a,content,warning=''):
        h,nonce,extra=oldbox(a,content,warning)
        if a not in g['A24']:return h,nonce,extra
        h=re.sub(r'<a\b[^<>]*href="[^"]*/financeiro/?"[^>]*>[^<]*</a>(?:\s*·\s*)?','',h)
        h=re.sub(r'<div class="row">\s*<a href="[^"]*/social/">Conheça o Social</a></div>','',h)
        if 'class="product127"' not in h:
            h=h.replace('<main>','<main>'+tools(a,'<p>Abra a visão geral para acompanhar o uso.</p>'),1)
        return style(h),nonce,extra
    g['box24']=box127
    # Sites com acesso por convite preserva as ações de briefing, entrega e revisão.
    h=g['HTML48']
    i=h.index("[(perf52?'Minhas campanhas':'Meus sites')")
    j=h.index('.map(t=>btn(',i)
    h=h[:i]+"['Meus sites','Consumo','Contratar e ampliar','Arquivos','Atendimento','Minha conta']"+h[j:]
    h=exact(h,"const d=desk49,t=tab49;", """const d=desk49,t=tab49;
 if(client49&&!perf52){
  if(t==='Contratar e ampliar')return draw49("""+json.dumps('<div class="product127">'+links('sites')+'</div>')+""");
  if(t==='Consumo'){
    const rows=d.orders||[];
    return draw49('<article><h1>Consumo</h1><p>Projetos vinculados à sua conta.</p>'+line('Projetos',rows.length+' pedidos')+line('Briefings recebidos',String(rows.filter(x=>x.hasBrief).length))+line('Entregas disponíveis',String(rows.filter(x=>x.hasDelivery).length))+line('Revisões pendentes',String(rows.filter(x=>x.state==='awaiting_approval').length))+'</article>'+orderList49(rows))
  }
  if(['Financeiro','Contratos','Contratar'].includes(t))return location.assign('"""+portal+"""aplicativos')
 }""")
    h=exact(h,"const ledger=o.terms?","const ledger=!client49&&o.terms?")
    h=h.replace("if(['pending','declined'].includes(r.state))next=r.source", "if(!client49&&['pending','declined'].includes(r.state))next=r.source")
    h=h.replace("['Entrada','Briefing','Produção','Aprovação','Entrega']","[client49?'Início':'Entrada','Briefing','Produção','Aprovação','Entrega']")
    g['HTML48']=style(h)
    g['client49']=g['guard126'](g['client49'])
    # Social. As ações de equipe e o Portal financeiro usam suas próprias rotas.
    h=g['PAGE74']
    i=h.index("}else nav.push(['/financeiro/','Financeiro','bill']")
    j=h.index('if(!w.active){',i)
    h=h[:i]+"""}
 if(!admin){
  nav.push(['consumo','Consumo','report'],['ampliar','Contratar e ampliar','grid']);
  const pending=!w.active, entries=pending?nav.filter(x=>['home','consumo','ampliar'].includes(x[0])):nav;
  if(tab==='ampliar'||tab==='consumo'||pending){
    const used=(w.posts||[]).filter(x=>x.at?.startsWith(month)&&x.status!=='Recusado'),limits=(w.price118||typeof legacy118==='undefined'?plans:legacy118)[w.plan]||[];
    const counts=[['Feed e carrossel',['Feed','Carrossel']],['Stories',['Story']],['Reels',['Reel']]].map(([label,f],i)=>{
       const total=limits[i+1],n=used.filter(x=>f.includes(x.format)).length;
       return item(label,n+(total==null?' peças':' de '+total+' peças'))+(total>0?'<progress value="'+Math.min(total,n)+'" max="'+total+'"></progress>':'')
    }).join('');
    const body=tab==='ampliar'?"""+json.dumps('<div class="product127">'+links('social')+'</div>')+""":tab==='consumo'?panel('Produção de '+month,counts+'<p>Peças registradas no calendário do mês, exceto as recusadas. Uma peça replicada em várias redes conta uma vez.</p>'+(!pending?link('#cal','Abrir calendário'):''))
    :panel(w.enabled?'Ativação pendente':'Comece pelo plano',w.enabled?'<p>Acompanhe o pedido pelo Portal. Não é necessário repetir a contratação.</p>'+link(portal+'/contratar/#pedidos','Meus pedidos no Portal'):link('#ampliar','Contratar e ampliar','main'));
    return frame(body+(pending&&w.meta?.exp?btn('drop','Desconectar Meta'):''),entries,entries.find(x=>x[0]===tab)?.[1]||'Imagine Social','Gestão de redes sociais')
  }
 }
 """+h[j:]
    h=h.replace("case 'plan':","case 'plan':if(!admin&&!fin)return location.assign(portal+'/contratar/#ampliar/social');")
    h=h.replace("await action('plan',q.get('plano'))","location.assign(portal+'/contratar/#ampliar/social')")
    g['PAGE74']=style(h)
    real=g['api74']
    @functools.wraps(real)
    def api127(h,a,b,fin,media,*args,**kw):
        client=not fin and a and not a.get('admin')
        if client and b.get('op') in ('contract','renew','pay','cancel','demo'):g['must74'](False,'Continue pelo Portal.',403)
        z=real(h,a,b,fin,media,*args,**kw)
        if client and isinstance(z,dict) and isinstance(z.get('w'),dict):
            z=dict(z,w=dict(z['w']))
            for key in ('items','receipts','costs','history','invoices','contracts'):z['w'].pop(key,None)
        return z
    g['api74']=api127
    # Agentes. O catálogo técnico continua disponível para montagem e treinamento.
    for key in ('agentView2612','TEMPLATE25'):
        h=g[key]
        i=h.index('const clientMenu40=');j=h.index('const adminMenu40=',i)
        menu=h[i:j]
        menu,n=re.subn(r"\['orders','[^']+','wallet','assinatura'\]", "['usage127','Consumo','trend','consumo'],['orders','Contratar e ampliar','bag','assinatura']",menu)
        assert n==1
        h=h[:i]+menu+h[j:]
        h=h.replace("go40('orders','Ver assinatura')","go40('orders','Contratar e ampliar')")
        h=h.replace("'Assinatura e pagamentos'","'Contratar e ampliar'")
        h=exact(h,'function studioPage35(){',"""function studioPage35(){
 if(!staff26&&mode35==='orders')return buy127();""")
        h=exact(h,'async function open35(mode,tid){',"""async function open35(mode,tid){
 if(!staff26&&mode==='orders')return goto26('buy127');""")
        h=exact(h,'function ordersPage35(){',"""function ordersPage35(){
 if(!staff26)return buy127();""")
        h=exact(h,'function nav40(){',"""function usage127(){
 const teams=panel40.teams||[];
 return head26('Consumo','Movimento das suas equipes no ambiente atual.')+'<div class="product127"><section><h2>Uso dos agentes</h2><div class="grade127">'+[['Consultas hoje',panel40.runs],['Equipes cadastradas',teams.length],['Equipes ativas',teams.filter(x=>x.active).length],['Implantações abertas',pending40().length]].map(([t,n])=>'<div><small>'+t+'</small><b>'+esc(n??'—')+'</b></div>').join('')+'</div><p>O consumo da sua chave de IA é medido pelo provedor.</p>'+go40('monitor','Ver relatórios')+'</section></div>'
}
function buy127(){return '<div class="product127">'+"""+json.dumps(links('agents'))+"""+'</div>'}
if(!staff26)Object.assign(workViews,{usage127,buy127});
function nav40(){""")
        h=h.replace("const current=central?central.nav:screen==='studio35'?", "const current=screen==='buy127'?'orders':central?central.nav:screen==='studio35'?")
        g[key]=style(h)
def patch127(src,picture):
    import textwrap
    marker='    client126(globals())\n'
    assert src.count(marker)==1 and 'def adapt127(' not in src
    return src.replace(marker,marker+textwrap.indent(inspect.getsource(adapt127)+'\nadapt127(globals())\n','    '),1)
def check127(g):
    assert g['ENV56']=='dev' and not g['PROD56']
    for key in ('HTML48','PAGE74','TEMPLATE25','agentView2612'):
        h=g[key]
        assert 'product127' in h and 'Contratar e ampliar' in h and 'Consumo' in h and 'Voltar ao Portal' in h
        if key=='HTML48':assert 'const ledger=!client49&&' in h and 'Baixar HTML' not in h
        if key=='PAGE74':
            assert "}else nav.push(['/financeiro/'" not in h and "nav.push(['consumo','Consumo'" in h
            print('CHECK Social equipe',h.count("if(can('financeiro'))nav.push(['/financeiro/'"),'fin',h.count("nav.push(['/financeiro/'"))
            assert h.count("if(can('financeiro'))nav.push(['/financeiro/'")==h.count("nav.push(['/financeiro/'")
        if '25' in key or key.startswith('agent'):assert 'Assinatura e pagamentos' not in h
        print('CHECK',key,'OK')
    for k in g['A24']:
        h=g['box24'](k,'')[0]
        assert 'product127' in h and 'Voltar ao Portal' in h and '/financeiro/' not in h and 'Adicionais' in h
        print('CHECK',k,'painel OK')
    assert 'Meus contratos' in g['PAGE80'] and 'Financeiro' in g['ADMIN79']
    for k in ['sites','performance','agents','seo','crm','universidade','social','whatsapp']:
        h=g['links127'](k)
        assert '/contratar/#consulta/'+k+'/upgrade' in h and '/contratar/#consulta/'+k+'/adicional' in h
    print('CHECK 8 produtos, Portal e Admin OK')
def info127():
    import re
    prev=runpy.run_path(str(Path.cwd()/'r124.py'))
    e,(m,paths,domain,get)=prev['setup124']()
    p=Path('/opt/imagine-crm22/crm-private-journey.blade.php')
    t=p.read_text()
    print('CRM',hashlib.sha256(p.read_bytes()).hexdigest(),oct(p.stat().st_mode&511),p.stat().st_uid)
    print('CRM layout',*(t.count(x) for x in ("@elseif($section==='billing')","@if($owner&&count($data['orders'])<50)",'Uso do teste','<main id="main" tabindex="-1">','<header><div class="identity">','data-return122','Voltar ao Portal','<div class="duo">',"{{ $t('Plano e pedidos') }}","'billing'=>$t('Plano e pedidos')",'@endif\n</div>')))
    if "@elseif($section==='billing')" in t:
        i=t.index("@elseif($section==='billing')")
        print('billing',t[i:i+3000].find('@endif\n</div>'),t[i:i+4800].rfind('</tbody></table></div></section>'))
    c,h,b=get('whatsapp','/')
    print('WA',c,'head',b.count(b'</head>'),'body',b.count(b'</body>'),'module',re.findall(rb'assets/[-a-zA-Z0-9_]+[.]js',b)[:3])
    print('CSP',bool(h.get('content-security-policy')))
    for directive in h.get('content-security-policy','').split(';'):
        if directive.strip().split(' ')[0] in ('script-src','style-src','default-src'):print(directive.split(' ')[0],"'self'" in directive,"'unsafe-inline'" in directive)
    w=paths[1].read_text()
    print('WA layout',*(w.count(x) for x in ['location = / {','location / {','location = /entrar {','sub_filter ','proxy_pass ','location = /cadastro','location ^~ /build/']))
    print('WA base',hashlib.sha256(w.encode()).hexdigest())
    for x in re.findall(r'(?m)^[ \t]*location [a-z0-9 ^~=/.\-]+\{',w)[:12]:print(x.strip()[:58])
if __name__=='__main__':
    try:
        path=Path.cwd()/'r126.py'
        assert sys.flags.isolated and __debug__ and os.geteuid()==0 and path.parent==Path('/root/imagine-meta-dev-117')
        assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='b9e72736262c3fc40b979fa802f0ea8850111466407ec0efe2bf866c35ac08d4'
        prev=runpy.run_path(str(path))
        prev['deploy'](sys.argv[1],127,prev['patch126'],patch127,check127)
        if sys.argv[1]=='plan':info127()
        print('R127',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)
