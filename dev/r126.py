"""Dev · área de Performance, dados mínimos e revisão comercial no Portal."""
from pathlib import Path
import sys,os,hashlib,re,runpy,traceback,fcntl,inspect,time
def client126(g):
    import re,json,sqlite3,functools
    from contextlib import closing
    assert not g['PROD56'] and g['ENV56']=='dev'
    def once(h,x,y):
        if h.count(x)!=1:raise ValueError('layout126 '+str(len(x)))
        return h.replace(x,y,1)
    def safe(x):
        return json.dumps(x,ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e')
    names=dict(sites='Sites',performance='Performance',seo='SEO',universidade='Universidade',social='Social',agents='Agentes de IA',crm='CRM',whatsapp='WhatsApp')
    kinds=dict(adicional='Adicional',upgrade='Upgrade',contratacao='Contratação')
    root=g['ORIGIN']['portal']
    assert re.fullmatch(r'https://portal-dev[.][a-z0-9.]+',root)
    pic='@@PICTURE126@@'
    cat=g['catalog80']()
    assert 'performance' in cat
    h=g['HTML48'].replace('includes(o.meta52.status)','includes(o.meta52?.status)')
    back=re.search(r'<a data-return122="portal" href="https://portal-dev[.][^"]+/contratar/#aplicativos">.*?</a>',h).group()
    clientjs='const P126=(()=>{\n const portal=\'@@ROOT126@@/contratar/#\',picture=\'@@FAISCA126@@\',products=@@CAT126@@;\n const number=x=>Number.isSafeInteger(x)&&x>=0,fmt=x=>number(x)?x.toLocaleString(\'pt-BR\'):\'—\',br=x=>number(x)?money49(x):\'—\',pct=x=>x==null?\'—\':x.toLocaleString(\'pt-BR\',{maximumFractionDigits:1})+\'%\',ratio=(a,b)=>number(a)&&b>0?100*a/b:null;\n const channel=k=>({meta_ads:\'Meta Ads\',google_ads:\'Google Ads\',chatgpt_ads:\'ChatGPT Ads\'})[k]||k||\'Canal não informado\';\n let page=\'home\',selected=\'\',filter={},exportRows=[];\n const menu=[[\'ACOMPANHAR\'],[\'home\',\'Visão geral\',\'grid\'],[\'journey\',\'Minha jornada\',\'audit\'],[\'ads\',\'Campanhas\',\'comercial\'],[\'results\',\'Relatórios\',\'performance\'],[\'usage\',\'Consumo\',\'seo\'],[\'GERENCIAR\'],[\'plans\',\'Planos e aprovações\',\'sites\'],[\'files\',\'Arquivos\',\'portal\'],[\'connect\',\'Conexões\',\'agents\'],[\'buy\',\'Contratar e ampliar\',\'next\'],[\'support\',\'Atendimento\',\'social\'],[\'account\',\'Minha conta\',\'people\']];\n const go=(id,label,css=\'\')=>\'<button type="button" data-p126="\'+id+\'" class="\'+css+\'">\'+E(label)+\'</button>\';\n const card=(title,body,more=\'\')=>\'<article><div class="flex126"><h2>\'+E(title)+\'</h2>\'+more+\'</div>\'+body+\'</article>\';\n const p=t=>\'<p>\'+E(t)+\'</p>\',note=t=>\'<p class="note126">\'+E(t)+\'</p>\',actions=s=>\'<div class="actions">\'+s+\'</div>\',values=rows=>\'<div class="k126">\'+rows.map(([k,v,x])=>\'<div><small>\'+E(k)+\'</small><strong>\'+E(v)+\'</strong>\'+(x?\'<small>\'+E(x)+\'</small>\':\'\')+\'</div>\').join(\'\')+\'</div>\';\n const options=(a,v)=>a.map(([k,t])=>\'<option value="\'+E(k)+\'" \'+(k===v?\'selected\':\'\')+\'>\'+E(t)+\'</option>\').join(\'\');\n const select=(key,l,a)=>\'<label>\'+l+\'<select data-filter126="\'+key+\'">\'+options(a,filter[key])+\'</select></label>\';\n const distinct=a=>[...new Set(a)];\n function shell(body,heading,sub=\'\',right=\'\'){\n   const nav=menu.map(([id,name,icon])=>name?\'<button type="button" data-p126="\'+id+\'" \'+(id===page?\'class="selected" aria-current="page"\':\'\')+\'>\'+ico(icon)+\'<span>\'+name+\'</span></button>\':\'<div class="tiny">\'+id+\'</div>\').join(\'\');\n   root.innerHTML=\'<div class="layout c126"><aside>\'+mark.replace(\'ADMIN\',\'PERFORMANCE\')+\'<nav aria-label="Área do cliente">\'+nav+\'</nav></aside><div><header><div class="row">@@BACK126@@\'+tag(\'Homologação\',\'orange\')+btn(\'out49\',desk49?.account54?\'Sair da Imagine Conta\':\'Sair\')+\'</div></header><main tabindex="-1"><div class="flex126"><div><h1>\'+E(heading)+\'</h1>\'+(sub?p(sub):\'\')+\'</div>\'+right+\'</div>\'+body+\'</main></div></div>\';\n   document.title=heading+\' · Imagine Performance\';\n   const item=root.querySelector(\'[aria-current="page"]\');if(item&&innerWidth<781)item.parentElement.scrollLeft=Math.max(0,item.offsetLeft-45);\n }\n function rows(o){\n   const m=new Map();\n   for(const event of o.events||[]){\n     const x=event.progress;if(!x?.campaign||!x.from||!x.to||x.from>x.to)continue;\n     const row={...x,at:Date.parse(event.created_at)||Number(event.created_at)||0},k=JSON.stringify([x.channel,x.campaign,x.from,x.to]);\n     if(!m.has(k)||m.get(k).at<=row.at)m.set(k,row)\n   }\n   return [...m.values()].sort((x,y)=>x.from.localeCompare(y.from)||x.to.localeCompare(y.to))\n }\n function totals(a){\n   const ranges=new Map();\n   for(const x of a){let k=JSON.stringify([x.channel,x.campaign]);if(ranges.get(k)>=x.from)return null;ranges.set(k,x.to)}\n   const sum=k=>a.length&&a.every(x=>number(x[k]))?a.reduce((n,x)=>n+x[k],0):null;\n   const cost=sum(\'cents\'),clicks=sum(\'clicks\'),leads=sum(\'leads\'),div=n=>number(cost)&&n>0?Math.round(cost/n):null;\n   return {cost,clicks,leads,cpc:div(clicks),cpl:div(leads),rate:ratio(leads,clicks)}\n }\n const kpis=z=>values([[\'Mídia utilizada\',br(z?.cost)],[\'Cliques\',fmt(z?.clicks)],[\'Contatos\',fmt(z?.leads)],[\'Custo por contato\',br(z?.cpl)]]);\n function reports(a,blocked,r){\n   const nets=distinct(a.map(x=>x.channel)),base=a.filter(x=>!filter.net||x.channel===filter.net),campaigns=distinct(base.map(x=>x.campaign));\n   const chooser=\'<div class="toolbar126">\'+select(\'net\',\'Canal\',[[\'\',\'Todos os canais\'],...nets.map(k=>[k,channel(k)])])+select(\'ad\',\'Campanha\',[[\'\',\'Todas as campanhas\'],...campaigns.map(k=>[k,k])])+[\'from\',\'to\'].map((k,i)=>\'<label>\'+(i?\'Até\':\'De\')+\'<input type="date" data-filter126="\'+k+\'" value="\'+E(filter[k])+\'"></label>\').join(\'\')+go(\'reset\',\'Limpar\')+\'</div>\';\n   const list=base.filter(x=>(!filter.ad||x.campaign===filter.ad)&&(!filter.from||filter.from<=x.from)&&(!filter.to||filter.to>=x.to));\n   const total=totals(list);\n   exportRows=[];\n   if(!a.length)return card(\'Resultados da campanha\',p(blocked?\'A Meta ainda não criou os anúncios deste pedido. Os indicadores ficam disponíveis após a veiculação e o primeiro registro de resultados.\':\'Aguardando o primeiro período com resultados registrados.\')+kpis({cost:blocked?0:null})+actions(go(\'journey\',\'Ver minha jornada\')));\n   let h=card(\'Período de análise\',chooser+p(\'Somente períodos completos dentro das datas escolhidas. Dados registrados no acompanhamento da campanha. Horário de Brasília.\'));\n   if(!list.length)return h+card(\'Sem registros\',p(filter.from>filter.to&&filter.to?\'A data inicial precisa ser anterior ou igual à final.\':\'Amplie o período ou altere os filtros.\'));\n   const columns=[\'Período\',\'Campanha\',\'Canal\',\'Mídia\',\'Cliques\',\'Contatos\',\'CPC\',\'Custo por contato\',\'Conversão\'];\n   const records=list.map(x=>{const t=totals([x]);return [day51(x.from)+\' – \'+day51(x.to),x.campaign,channel(x.channel),br(t.cost),fmt(t.clicks),fmt(t.leads),br(t.cpc),br(t.cpl),pct(t.rate)]});\n   exportRows=[columns,...records];\n   const cells=(a,k=\'td\')=>\'<tr>\'+a.map(x=>\'<\'+k+\'>\'+E(x)+\'</\'+k+\'>\').join(\'\')+\'</tr>\';\n   let compare=\'\';\n   if(list.length===1){\n     const x=list[0],ms=86400000,start=Date.parse(x.from),prev=base.find(y=>y.channel===x.channel&&y.campaign===x.campaign&&Date.parse(y.to)===start-ms&&Date.parse(y.from)===2*start-Date.parse(x.to)-ms);\n     if(prev&&prev.leads>0&&number(x.leads))compare=note(\'Contatos em relação ao período anterior de mesma duração (\'+day51(prev.from)+\' a \'+day51(prev.to)+\') · \'+(x.leads>prev.leads?\'+\':\'\')+pct((x.leads/prev.leads-1)*100))\n   }\n   const partial=!total?note(\'Há períodos sobrepostos na mesma campanha. Escolha um intervalo único para consultar os totais sem duplicar resultados.\'):kpis(total)+values([[\'Custo por clique\',br(total.cpc)],[\'Conversão\',pct(total.rate),\'Contatos ÷ cliques\']])+compare;\n   const bars=list.filter(x=>number(x.leads)),max=Math.max(1,...bars.map(x=>x.leads));\n   return h+card(\'Resultado do período\',partial,actions(go(\'csv\',\'Baixar CSV\')+go(\'print\',\'Imprimir / PDF\')))+(bars.length?card(\'Contatos por período\',bars.map(x=>\'<div class="bar126"><span>\'+E(x.campaign)+\'<small>\'+E(channel(x.channel))+\' · \'+day51(x.from)+\' – \'+day51(x.to)+\'</small></span><meter aria-label="Contatos" min="0" max="\'+max+\'" value="\'+x.leads+\'"></meter><b>\'+fmt(x.leads)+\'</b></div>\').join(\'\')):\'\')+card(\'Detalhamento por campanha\',\'<div class="tbl126" tabindex="0"><table><thead>\'+cells(columns,\'th\')+\'</thead><tbody>\'+records.map(x=>cells(x)).join(\'\')+\'</tbody></table></div>\'+p(\'CPC é o gasto por clique. O custo por contato usa a verba dividida pelos contatos. Um traço indica dado indisponível ou divisão sem base.\'))\n }\n function buy(o){\n   const choices=products.performance.choices;\n   return card(\'Nova contratação\',p(\'Escolha um canal e simule o investimento mensal. O Portal confere os valores antes da confirmação.\')+\'<div class="toolbar126"><label>Canal<select id="net126">\'+options(Object.keys(choices).map(k=>[k,channel(k)]),\'\')+\'</select></label><label>Verba mensal de mídia (R$)<input id="amount126" inputmode="decimal" type="number" step="0.01" min="0.01" max="1000000" value="\'+Object.values(choices)[0][2]/100+\'"></label></div><div id="preview126" aria-live="polite"></div>\'+p(\'A gestão mensal corresponde a 20% da mídia efetiva, com mínimo de R$ 190 por canal. Criação de artes é um serviço adicional.\'))+\n   \'<div class="split126">\'+card(\'Adicionais\',p(\'Peça uma proposta de criação de artes, novas campanhas ou expansão para outro canal.\')+actions(o?go(\'extra\',\'Solicitar adicional\'):link(portal+\'consulta/performance/adicional\',\'Solicitar proposta\')))+card(\'Upgrade\',p(\'Informe o novo orçamento desejado para o plano atual. A equipe revisa o impacto antes de qualquer mudança.\')+actions(o?go(\'up\',\'Solicitar upgrade\'):link(portal+\'consulta/performance/upgrade\',\'Solicitar upgrade\')))+\'</div>\'\n }\n function quote(){\n   if(!$(\'#preview126\'))return;\n   const k=$(\'#net126\').value,[,fee,min]=products.performance.choices[k],el=$(\'#amount126\'),amount=Math.round(el.valueAsNumber*100);\n   const valid=el.validity.valid&&number(amount)&&amount>=min&&amount<=100000000;\n   $(\'#preview126\').innerHTML=(number(amount)&&amount>0&&amount<=100000000?values([[\'Verba de mídia\',br(amount),\'Paga à plataforma\'],[\'Gestão estimada\',br(Math.max(19000,Math.round(amount/5))),\'Por mês\'],[\'Ativação\',br(fee),\'Uma vez por canal\']]):\'\')+(valid?actions(link(portal+\'ampliar/performance/\'+k+\'/\'+amount,\'Revisar no Portal\',\'primary\')):note(\'Informe uma verba a partir de \'+br(min)+\' e até R$ 1.000.000,00 para continuar.\'))\n }\n function render(parts={}){\n   const d=desk49,orders=d.orders||[],r=current49?.row,o=current49?.order;\n   if(selected!==o?.id){selected=o?.id;filter={};if(o)page=\'home\'}\n   const account=()=>card(\'Dados da conta\',line(d.client.name,d.client.company,tag(d.client.username)));\n   if(!o){\n     const h=page===\'account\'?account():page===\'buy\'?buy(null):card(\'Meus pedidos\',orders.length?orders.map(x=>line(x.title,\'Pedido \'+x.ref+\' · \'+x.date,tag(x.label)+btn(\'order49\',\'Abrir campanha\',\'\',x.id))).join(\'\'):p(\'Nenhuma campanha vinculada a esta conta.\')+actions(go(\'buy\',\'Contratar e ampliar\',\'primary\')));\n     shell(h,menu.find(x=>x[0]===page)[1],orders.length?\'Selecione um pedido para consultar a campanha.\':\'Imagine Performance\');quote();return\n   }\n   const ad=o.meta52,plan=ad?.plan,link53=o.link53||{},completed=r.state===\'completed\',blocked=ad?.status===\'blocked_1885183\',linked=link53.state===\'linked\',paused=ad?.status===\'verified\'&&ad.receipt?.status===\'PAUSED\',approved=completed&&(!!plan||r.hasDelivery),briefed=!!o.briefing||r.hasBrief||approved;\n   const a=rows(o),t=totals(a),budgets=o.offer_snapshot?.media_by_channel_cents||{},periods=o.performance_reports||[];\n   const channels=distinct([...Object.keys(budgets),...(ad?[\'meta_ads\']:[]),...a.map(x=>x.channel)]),metas=channels.includes(\'meta_ads\');\n   const current=blocked?\'Aguardando liberação da Meta\':paused?\'Anúncios configurados em pausa\':r.state===\'brief\'?\'Preencha seu briefing\':r.state===\'awaiting_approval\'?\'Seu plano aguarda aprovação\':linked?\'Conta da Meta vinculada\':ad&&link53.enabled?\'Conecte sua conta da Meta\':r.label||\'Acompanhe a campanha\';\n   const help=blocked?\'Seu plano continua aprovado. A Imagine precisa concluir a publicação do aplicativo na Meta. Você não precisa repetir a compra.\':paused?\'A configuração foi conferida. A campanha permanece pausada.\':r.state===\'brief\'?\'Conte o que sua empresa quer alcançar para orientar o plano de mídia.\':r.state===\'awaiting_approval\'?\'Revise a proposta e aprove ou solicite ajustes.\':ad&&!linked?\'Confira as permissões e a conta de anúncios em Conexões.\':o.events?.filter(e=>e.progress?.next).at(-1)?.progress.next||\'Consulte as etapas e acompanhe as atualizações da Imagine.\';\n   const steps=[[\'Briefing\',briefed?\'Recebido\':\'Pendente\',briefed,\'files\'],[\'Plano de mídia\',approved?(plan?.version?\'Versão \'+plan.version+\' aprovada\':\'Aprovado\'):r.state===\'awaiting_approval\'?\'Revisar\':\'Em preparação\',approved,\'plans\'],[\'Conta de anúncios\',linked?\'Vinculada\':link53.state===\'expired\'?\'Reconectar\':metas?\'Conferir vínculo\':\'Verificar canal\',linked,\'connect\'],[\'Anúncios\',blocked?\'Bloqueados\':paused?\'Pausados\':a.length?\'Com registros\':\'Aguardando\',paused||a.length,\'ads\'],[\'Resultados\',a.length?\'Disponíveis\':\'Sem registros\',a.length,\'results\']];\n   const stepper=card(\'Minha jornada\',\'<ol class="steps126">\'+steps.map(([k,v,y],i)=>\'<li class="\'+(y?\'yes126\':i===steps.findIndex(x=>!x[2])?\'now126\':\'\')+\'"><i>\'+(y?\'✓\':i+1)+\'</i><b>\'+k+\'</b><small>\'+E(v)+\'</small></li>\').join(\'\')+\'</ol>\',go(\'journey\',\'Ver etapas\'));\n   const prompt=\'<article class="call126"><img src="\'+picture+\'" alt="Faísca"><div><span class="flag126">Faísca · Próximo passo</span><h2>\'+E(current)+\'</h2>\'+p(help)+actions((r.state===\'brief\'?btn(\'brief49\',\'Preencher briefing\',\'primary\'):go(blocked||paused||r.state===\'awaiting_approval\'?\'plans\':metas&&!linked?\'connect\':\'journey\',blocked||paused||r.state===\'awaiting_approval\'?\'Ver plano de mídia\':metas&&!linked?\'Ver conexões\':\'Acompanhar etapas\',\'primary\'))+go(\'support\',\'Falar com a Imagine\'))+\'</div></article>\';\n   function spend(k){\n     const planned=budgets[k]??(k===\'meta_ads\'?plan?.budget:null),s=totals(a.filter(x=>x.channel===k));\n     const used=s?.cost??(!a.some(x=>x.channel===k)&&blocked&&k===\'meta_ads\'?0:null),percent=ratio(used,planned);\n     return \'<div class="plain126"><b>\'+E(channel(k))+\'</b>\'+values([[\'Verba prevista\',br(planned)],[\'Mídia registrada\',br(used)],[\'Uso da verba\',pct(percent)]])+(percent==null?\'\':\'<progress max="100" value="\'+Math.min(100,percent)+\'" aria-label="Uso da verba"></progress>\')+p(blocked&&k===\'meta_ads\'&&used===0?\'Anúncios bloqueados antes da veiculação. Nenhum gasto de mídia neste pedido.\':used==null?\'Sem apuração consolidada para este canal.\':\'Soma dos intervalos registrados neste pedido. Consulte as datas no relatório.\')+\'</div>\'\n   }\n   const usage=card(\'Consumo de mídia\',channels.length?channels.map(spend).join(\'\'):p(\'O plano ainda não informa a verba por canal.\'),page===\'home\'?go(\'usage\',\'Ver consumo\'):\'\');\n   const media=periods.map(x=>{const v=x.calculation||x.report||x;return card(\'Mídia · \'+(v.period||x.period||\'Apuração\'),Object.entries(v.channels||{}).map(([k,z])=>line(channel(k),\'Previsto \'+br(z.planned_cents)+\' · Realizado \'+br(z.actual_cents))).join(\'\'))}).join(\'\');\n   const views={\n    home:()=>prompt+stepper+card(\'Resultados registrados\',kpis(!a.length&&blocked&&channels.length===1?{cost:0}:t)+(!a.length?p(\'Cliques e contatos aparecem após o primeiro registro de veiculação.\'):!t?note(\'Confira os períodos sobrepostos em Relatórios.\'):p(\'Todos os períodos disponíveis para este pedido.\')),go(\'results\',\'Abrir relatório\'))+usage,\n    journey:()=>card(\'Etapas da campanha\',steps.map(([k,v,y,id],i)=>line((i+1)+\'. \'+k,v,go(id,y?\'Consultar\':\'Ver detalhes\'))).join(\'\'))+card(\'Linha do tempo\',(o.events||[]).filter(x=>x.progress||[\'briefing\',\'brief\',\'deliver\',\'approve\',\'request_changes\'].includes(x.action)).map(x=>line(when49(x.created_at),eventText51(x))).join(\'\')||p(\'Sem movimentações registradas.\')),\n    ads:()=>card(r.title||\'Campanha\',p(current)+p(help)+actions(go(\'plans\',\'Consultar anúncios e plano\')+go(\'results\',\'Ver resultados\')))+(campaign51(o.events||[])||\'\'),\n    results:()=>reports(a,blocked&&channels.length===1,r),\n    usage:()=>usage+media+card(\'Entregas deste pedido\',values([[\'Peças no plano\',fmt(plan?.ads?.length)],[\'Anúncios confirmados\',fmt(ad?.receipt?.ads?.length??(blocked?0:null))],[\'Canais no plano\',channels.length||\'—\']])+actions(go(\'buy\',\'Contratar e ampliar\'))),\n    plans:()=>card(\'Plano de mídia\',p(approved?\'Plano aprovado. A aprovação não ativa a campanha.\':r.label||current)+actions((!o.customer54&&r.state===\'awaiting_approval\'?btn(\'request_changes49\',\'Pedir ajustes\')+btn(\'approve49\',ad?\'Aprovar plano pausado\':\'Aprovar entrega\',\'primary\'):\'\')+btn(\'message49\',\'Escrever mensagem\')))+metaView52(ad)+(parts.delivery||\'\'),\n    files:()=>(parts.brief||card(\'Briefing\',r.state===\'brief\'?btn(\'brief49\',\'Preencher briefing\',\'primary\'):p(\'Nenhum briefing disponível para consulta.\')))+(parts.delivery||\'\')+(plan?card(\'Plano de mídia\',p(\'Versão \'+plan.version)+actions(go(\'plans\',\'Ver plano\'))):\'\'),\n    connect:()=>card53(r,o)||card(\'Canais de anúncios\',p(\'Nenhuma conexão disponível para este pedido.\')),\n    buy:()=>buy(o),support:()=>card(\'Converse com a Imagine\',p(\'A mensagem ficará no histórico deste pedido.\')+actions(btn(\'message49\',\'Escrever mensagem\',\'primary\')))+(parts.history||\'\'),account\n   };\n   shell(views[page](),menu.find(x=>x[0]===page)[1],(r.title||\'Performance\')+\' · Pedido \'+r.ref,actions((orders.length>1?go(\'list\',\'Trocar pedido\'):\'\')+btn(\'order49\',\'Atualizar andamento\',\'\',o.id)));quote()\n }\n function refresh(){if(current49)renderOrder49();else render()}\n root.addEventListener(\'click\',ev=>{\n   const b=ev.target.closest(\'[data-p126]\');if(!b||!client49||!perf52)return;\n   const id=b.dataset.p126;\n   if(id===\'print\')return window.print();\n   if(id===\'csv\'){\n    const text=exportRows.map(a=>a.map(v=>{let s=String(v);if(/^[\\s]*[=+\\-@]/.test(s))s="\'"+s;return \'"\'+s.replaceAll(\'"\',\'""\')+\'"\'}).join(\';\')).join(\'\\r\\n\');\n    return download49(\'relatorio-performance.csv\',\'\\uFEFF\'+text,\'text/csv;charset=utf-8\')\n   }\n   if(id===\'extra\'||id===\'up\')return run(async()=>{await action49(\'message49\');const field=box.querySelector(\'textarea[name=note]\');if(field){field.value=id===\'extra\'?\'Gostaria de uma proposta para o seguinte adicional: \':\'Gostaria de avaliar um upgrade de verba para \';field.focus()}});\n   if(id===\'list\'){current49=null;page=\'home\'}else if(id===\'reset\')filter={};else page=id;\n   refresh();root.querySelector(\'main\').focus({preventScroll:true});window.scrollTo(0,0)\n });\n root.addEventListener(\'change\',e=>{\n   const key=e.target.dataset.filter126;\n   if(key){filter[key]=e.target.value;if(key===\'net\')filter.ad=\'\';refresh();root.querySelector(\'[data-filter126="\'+key+\'"]\')?.focus({preventScroll:true})}\n   if(e.target.id===\'net126\'){$(\'#amount126\').value=products.performance.choices[e.target.value][2]/100;quote()}\n });\n root.addEventListener(\'input\',e=>{if(e.target.id===\'amount126\')quote()});\n return {render}\n})();\n'
    clientjs=clientjs.replace('@@ROOT126@@',root).replace('@@CAT126@@',safe(dict(performance=cat['performance']))).replace('@@BACK126@@',back).replace('@@FAISCA126@@',pic)
    css='.layout.c126{color:#192336;background:#f6f7f9;font:14px/1.5 system-ui,sans-serif}\n.c126 aside{background:#192337;padding:25px 14px;gap:20px;overflow:auto}\n.c126 .mark{padding-left:13px}.c126 aside .tiny{font-size:10px;letter-spacing:.13em;text-transform:uppercase;margin:13px 12px 4px;color:#bcc5d5}\n.c126 aside nav{gap:4px}.c126 nav button{display:flex;font-size:13px;min-height:41px;padding:10px 12px;gap:10px;align-items:center}.c126 nav .ico{width:18px;height:18px;flex:none}\n.c126 main{width:100%;max-width:1310px;padding:30px clamp(16px,3vw,50px);display:grid;grid-template-columns:minmax(0,1fr);gap:18px}\n.c126 h1{font-size:clamp(25px,2.3vw,34px)}.c126 h2{font-size:19px}.c126 h3{font-size:16px}.c126 p,.c126 small{color:#596579}\n.c126 :is(article,button,.btn,select,input){font-size:inherit}.c126 article{box-shadow:none;border-color:#e0e4e9;padding:22px}.c126 :is(button,.btn){font-size:13px}\n.c126 :is(.primary,.selected){background:#f9941d;border-color:#f9941d;color:#1e2330}.c126 :is(button,a):focus-visible{outline:3px solid #b15a00;outline-offset:2px}\n.c126 .flex126,.c126 .toolbar126{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}.c126 .toolbar126{align-items:end;justify-content:start}.c126 :is(.actions,.toolbar126){margin-top:15px;flex-wrap:wrap}\n.c126 .flag126{display:block;font-size:11px;font-weight:750;letter-spacing:.11em;text-transform:uppercase;color:#8d4904;margin-bottom:6px}\n.c126 .call126{background:linear-gradient(104deg,#ffeed5 0,#fff8ec 85%);border-color:#f5dbb8;display:flex;align-items:center;gap:22px}\n.call126 img{width:112px;height:112px;object-fit:contain}.call126 p{max-width:76ch;color:#4d4e54}\n.c126 .steps126{display:flex;list-style:none;padding:0;margin:20px 0 0;gap:0}.steps126 li{flex:1;position:relative;display:grid;gap:6px;align-content:start;padding-right:10px}\n.steps126 li:before{position:absolute;content:"";height:2px;top:15px;left:28px;right:0;background:#dfe3e8}.steps126 li:last-child:before{display:none}\n.steps126 i{width:32px;height:32px;display:grid;place-items:center;background:#edf0f4;border-radius:50%;position:relative;font:700 14px system-ui;font-style:normal;color:#58667b}\n.steps126 .yes126 i,.steps126 .yes126:before{background:#0c7958;color:white}.steps126 .now126 i{background:#f9941d;color:#192336}.steps126 .now126 b{color:#964905}\n.c126 .k126{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(155px,100%),1fr));gap:15px;margin-top:17px}.k126>div{border-left:2px solid #ebedf1;padding:2px 12px}.k126 strong{display:block;font-size:clamp(20px,1.65vw,26px);letter-spacing:-.04em;margin-top:3px}\n.c126 progress{width:100%;accent-color:#f9941d;height:13px;margin:9px 0 2px}.c126 .split126{display:grid;grid-template-columns:1fr 1fr;gap:18px}.split126 article{min-width:0}\n.c126 .toolbar126 label{flex:1;min-width:min(155px,100%);margin:0;max-width:100%}.c126 :is(input,select){min-width:0;width:100%;margin-top:4px}.c126 .tbl126{overflow:auto;max-width:100%;margin-top:14px}.c126 table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}.c126 th,.c126 td{white-space:nowrap;text-align:right;padding:11px 9px;border-bottom:1px solid #e6e9ee;font-size:13px}.c126 th{color:#4c5b70;background:#f6f7f9}.c126 tr>:is(:first-child,:nth-child(2)){text-align:left}\n.c126 .bar126{display:grid;grid-template-columns:minmax(100px,1fr) 3fr 90px;align-items:center;gap:12px;margin:13px 0;font-size:13px}.bar126 b{text-align:right}.bar126 meter{width:100%;height:22px}.bar126 meter::-webkit-meter-optimum-value{background:#f9941d}\n.c126 .calendar126{display:grid;gap:8px;margin:16px 0}.c126 .note126{margin-top:15px;border-left:3px solid #f9941d;padding:10px 13px;background:#fff8ef;color:#62432a}\n.c126 .plain126{margin:15px 0 0;padding-top:13px;border-top:1px solid #e0e4e9}.c126 summary{cursor:pointer;font-weight:650}.c126 .line{flex-wrap:wrap}.c126 .line>*{min-width:0}\n@media(max-width:930px){.c126 .split126{grid-template-columns:1fr}.c126 .steps126{display:grid;gap:12px}.steps126 li{grid-template-columns:auto 1fr;gap:1px 12px;align-items:center}.steps126 i{grid-row:span 2}.steps126 li:before{display:none}.call126 img{width:75px;height:75px}}\n@media(max-width:780px){.c126 aside{padding:7px 14px;gap:4px;max-width:100%;display:block}.c126 aside nav{display:flex;padding:3px 0}.c126 aside :is(.mark,.tiny){display:none}.c126 header .row{flex-wrap:wrap}.c126 header .row .tag{display:none}.c126 main{padding:20px 14px;gap:13px}.c126 article{padding:16px}.c126 .call126{gap:10px;display:block}.call126 img{float:right;margin-left:7px;width:64px;height:64px}.c126 .k126{grid-template-columns:1fr 1fr;gap:12px 4px}.k126>div{padding:0 6px}.k126 strong{font-size:18px}.c126 .bar126{grid-template-columns:1fr 1fr auto;gap:5px}.c126 .toolbar126 label{min-width:min(130px,100%)}}\n@media print{.c126 :is(header,aside,button,.btn,.toolbar126){display:none!important}.layout.c126,.c126 main{display:block;background:white;padding:0}.c126 article{break-inside:avoid;margin-bottom:10px}.c126 .tbl126{overflow:visible}.c126 td,.c126 th{white-space:normal;font-size:10px;padding:4px}}\n'
    h=once(h,'function draw49(html){','function draw49(html){\n if(client49&&perf52)return P126.render();')
    h=once(h,' if(o.customer54){',' if(client49&&perf52)return P126.render({brief,delivery,history});\n if(o.customer54){')
    h=once(h,'run(resume53);',clientjs+'\nrun(resume53);')
    h=h.replace('</style>',css+'</style>',1)
    g['HTML48']=h
    def redact(resp):
        if not isinstance(resp,dict):return resp
        def clean(row):
            if not isinstance(row,dict):return
            for k in ('entry','source','payment','payment_source','payment_status','payment_method','schedule','charges','terms','contract','contracts','invoices','amount_now_cents','total_cents','price_cents','charge','terms_version','pix','invoice','payments','contract_text','balance_cents','management_fee_cents'):
                row.pop(k,None)
        for r in resp.get('orders') or ():clean(r)
        clean(resp.get('row'))
        resp.pop('offers',None)
        o=resp.get('order')
        if not isinstance(o,dict):return resp
        clean(o)
        offer=(o.get('offer_snapshot') or {}).get('media_by_channel_cents') or {}
        o['offer_snapshot']=dict(media_by_channel_cents={k:v for k,v in offer.items() if type(v)==int and v>=0})
        reports=[]
        for r in o.get('performance_reports') or ():
            v=r.get('calculation') or r.get('report') or r
            m={k:{n:x.get(n) for n in ('planned_cents','actual_cents')} for k,x in (v.get('channels') or {}).items() if isinstance(x,dict)}
            reports.append(dict(period=v.get('period') or r.get('period'),channels=m))
        o['performance_reports']=reports
        o['events']=[x for x in o.get('events') or [] if not re.search('payment|charge|contract|simulate|refund|pix|invoice|accept|terms|billing|transaction|paid|asaas|fatura|cobran|entrada|pagamento|contrat|recibo|estorno',str(x.get('action','')),re.I)]
        return resp
    def guard(fn):
        @functools.wraps(fn)
        def view(db,ctx,b,*args,**kwargs):
            if b.get('op') in ('create','simulate'):raise g['Deny48']('Continue pelo Imagine Portal.')
            out=fn(db,ctx,b,*args,**kwargs)
            return redact(out) if b.get('op') in ('init','detail') else out
        return view
    g.update(guard126=guard,redact126=redact,client52=guard(g['client52']))
    # Lê o vínculo preexistente. Nenhum identificador de pedido vem da URL.
    def legacy(h):
        if not g['activePortal74'](h.server.grants,h.headers.get('Cookie','')):return
        with closing(g['db48']()) as d:
            if not d.execute("select 1 from sqlite_master where name='accounts54'").fetchone():return
            it=d.execute('select oid,client from accounts54 where identity=?',(g['person54'](),)).fetchone()
            if not it:return
            oid,owner=it
        req=dict(owner=owner)
        row=next((r for r in g['orders49']('performance',req,True) if r['id']==oid),None)
        if not row:return
        x=g['rpc49']('detail',dict(req,id=oid))
        if x.get('id')!=oid or x.get('product')!='performance':return
        states=dict(CONFIRMED='Confirmado',RECEIVED='Recebido',PENDING='Pendente',OVERDUE='Em atraso',REFUNDED='Estornado',approved='Confirmado')
        return dict(ref=row['ref'],terms=x.get('terms') or 'Sem documento vinculado.',entry=row.get('entry'),rows=[dict(day=t.get('due_date',''),amount=t['amount_cents'],state=states.get(t.get('provider_status') or t.get('state'),'Em conferência')) for t in x.get('charges') or [] if type(t.get('amount_cents'))==int])
    original=g['respond80']
    need=g['need80']
    def exists(d):
        return d.execute("select 1 from sqlite_master where name='requests126'").fetchone()
    def response(h,app,b):
        if b.get('op')!='offers126':
            z,cookie=original(h,app,b)
            if app=='portal' and b.get('op')=='list82' and isinstance(z,dict):
                a=g['member80'](h)
                if a and a.get('sso82') and a['k']==g['owner74']() and a['csrf']==b.get('csrf'):
                    try:z['previous126']=legacy(h)
                    except Exception:z['previous126']=dict(missing=True)
            return z,cookie
        need(app=='portal','Continue no Portal.',403)
        a=g['member80'](h)
        need(a and a['csrf']==b.get('csrf'),'Acesse sua conta novamente.',401)
        k=b.get('k');need(type(k)==str and k in names)
        if 'note' not in b:
            with closing(g['con74']()) as db:
                rows=db.execute('select ref,kind,day,note from requests126 where org=? and product=? order by rowid desc limit 15',(a['k'],k)).fetchall() if exists(db) else []
            return dict(items=[dict(ref=ref,title=kinds[kind],date=day,note=note) for ref,kind,day,note in rows]),None
        kind=b.get('kind');note=b.get('note')
        need(type(kind)==str and kind in kinds and type(note)==str and 4<=len(note.strip())<=380 and not re.search(r'[\x00-\x08\x0b-\x1f]',note.replace('\r','')),'Revise a descrição.')
        g['limit80']('req126'+a['k'],12,3600)
        day=g['day74']()
        key=g['digest'](json.dumps([a['k'],k,kind,note.strip(),day]))
        ref='SOL-'+key[:12].upper()
        with g['transaction80']() as db:
            db.execute('create table if not exists requests126(ref text primary key, org text, name text, product text, kind text, day text, note text)')
            db.execute('insert or ignore into requests126 values(?,?,?,?,?,?,?)',(ref,a['k'],a['name'],k,kind,day,note.strip()))
        return dict(ref=ref),None
    staff=g['staff80']
    def inbox(p,finance):
        rows=staff(p,finance)
        if not finance or p not in ('comercial','portal'):return rows
        with closing(g['con74']()) as d:
            if not exists(d):return rows
            extra=[dict(ref=r,company=n,state='request126',amount=None,brief=note,titles=[names[prod]+' · '+kinds[kind]],day=day) for r,n,prod,kind,day,note in d.execute('select ref,name,product,kind,day,note from requests126 order by rowid desc limit 150')]
        return extra+rows
    g['staff80']=inbox
    g['respond80']=response
    h=g['ADMIN79']
    i=h.index('function sales80(');j=h.index('const state={',i)+len('const state={')
    assert j-i<750
    g['ADMIN79']=h[:j]+"request126:'Solicitação de proposta',"+h[j:]
    portaljs='const req126=@@REQUESTS126@@,types126={adicional:\'Adicional\',upgrade:\'Upgrade\',contratacao:\'Nova contratação\'};\nfunction open126(t){\n const [,k,code,amount]=t.split(\'/\');\n if(!Object.hasOwn(data.catalog,k))return goto(\'aplicativos\');\n const c=data.catalog[k];\n shell(\'<section class="section">\'+head(\'Imagine Portal\',e(c.title),\'Confira a configuração antes de seguir. Nenhuma alteração é feita no seu plano atual.\')+\'<div class="controls82">\'+button(\'config\',\'Configurar pedido\',\'primary\',k)+link(\'#aplicativos\',\'Voltar ao Portal\')+\'</div></section>\');\n config(k);\n if(!code||!Object.hasOwn(c.choices,code)||cart[k])return;\n const fields=dlg.querySelectorAll(\'input[name=choice]\');\n for(const field of fields){\n  field.checked=field.value===code;\n  if(k===\'performance\'){\n   const el=field.closest(\'.choice\').querySelector(\'input[type=number]\');\n   el.disabled=!field.checked;el.parentElement.hidden=!field.checked;\n   if(field.checked&&/^[0-9]{1,9}$/.test(amount)&&+amount>=c.choices[code][2]&&+amount<=100000000)el.value=+amount/100\n  }\n }\n if(k===\'agents\')dlg.querySelector(\'form\').oninput?.()\n}\nasync function request126(t){\n const [,k,kind]=t.split(\'/\');\n if(!Object.hasOwn(req126,k)||!Object.hasOwn(types126,kind))return goto(\'aplicativos\');\n if(!data.account){sessionStorage.setItem(\'resume82\',t);return identify()}\n const l=await api(\'offers126\',{k});\n if(location.hash!==\'#\'+t||!data.account)return;\n const prev=l.items.map(x=>\'<div class="line"><div><strong>\'+e(x.title)+\'</strong><br><small>\'+e(x.date)+\' · \'+e(x.ref)+\'</small><p>\'+e(x.note)+\'</p></div><b>Registrada</b></div>\').join(\'\');\n shell(\'<section class="section">\'+head(\'Imagine Portal\',types126[kind]+\' · \'+e(req126[k]),\'Revise sua solicitação de proposta. O envio não altera o plano, não gera cobrança e não ativa serviços.\')+\'<form class="box" data-form="offers126" data-kind="\'+kind+\'" data-product="\'+k+\'"><label>O que deseja contratar ou mudar?<textarea name="detail" rows="4" maxlength="380" minlength="4" required placeholder="Descreva o serviço e a quantidade que precisa. Não inclua senhas nem dados de pagamento."></textarea></label><div class="controls82"><button type="submit" class="primary">Enviar solicitação</button>\'+link(\'#aplicativos\',\'Voltar ao Portal\')+\'</div></form>\'+(prev?\'<section class="box"><h2>Solicitações registradas</h2>\'+prev+\'</section>\':\'\')+\'</section>\')\n}\nasync function send126(f,b){\n const k=f.dataset.product,kind=f.dataset.kind;\n const out=await api(\'offers126\',{k,kind,note:b.get(\'detail\')});\n if(!f.isConnected)return;\n shell(\'<section class="section">\'+head(\'Imagine Portal\',\'Solicitação registrada\',e(out.ref)+\' · \'+e(req126[k])+\' · \'+types126[kind])+\'<p>A equipe comercial recebeu seu pedido de proposta. Seu plano continua como está.</p><div class="controls82">\'+link(\'#aplicativos\',\'Voltar ao Portal\',\'primary\')+link(\'#pedidos\',\'Meus pedidos\')+\'</div></section>\')\n}\nfunction previous126(x){\n if(!x)return \'\';\n const text=x.missing?\'Histórico temporariamente indisponível. Tente novamente.\':\'Pedido \'+e(x.ref)+\' · Imagine Performance\';\n return \'<section class="box panel82"><h3>\'+text+\'</h3>\'+(x.missing?\'\':\'<details><summary>Condições aceitas e valores do pedido anterior</summary><p style="white-space:pre-wrap">\'+e(x.terms)+\'</p><p>Entrada registrada no pedido · \'+(Number.isInteger(x.entry)?money(x.entry):\'—\')+\'</p>\'+x.rows.map(y=>\'<p>\'+e(y.day)+\' · \'+money(y.amount)+\' · \'+e(y.state)+\'</p>\').join(\'\')+\'</details>\')+\'</section>\'\n}\n'
    h=g['PAGE80']
    h=once(h,'async function routeBody105(){',portaljs.replace('@@REQUESTS126@@',safe(names))+'\nasync function routeBody105(){')
    h=once(h,'\n portal90.mount(t);\n',r"""
 portal90.mount(t);
 if(portal&&/^ampliar\/[a-z]+(?:\/[a-z0-9_]+(?:\/[0-9]{1,9})?)?$/.test(t))return open126(t);
 if(portal&&/^consulta\/[a-z]+\/(adicional|upgrade|contratacao)$/.test(t))return request126(t);
""")
    h=once(h,"if(op==='config')return configure(f,b);","if(op==='offers126')return send126(f,b);if(op==='config')return configure(f,b);")
    h=once(h,"edited();dlg.close();if(location.hash==='#revisao')","edited();dlg.close();if(portal&&location.hash.startsWith('#ampliar/'))return goto('revisao');if(location.hash==='#revisao')")
    h=once(h,"const res=await api('list82');","const res=await api('list82');")
    h=once(h,"res.rows.map(x=>'<section class=\"box panel82\"", "previous126(res.previous126)+res.rows.map(x=>'<section class=\"box panel82\"")
    h=h.replace("let visible=0;for(const t of app.querySelectorAll('[data-c82]'))","let visible=res.previous126?1:0;for(const t of app.querySelectorAll('[data-c82]'))")
    h=h.replace("res.rows.length?'hidden':''","res.rows.length||res.previous126?'hidden':''")
    h=h.replace('/^(inicio|seguranca|',r'/^(consulta\/[a-z]+\/(?:adicional|upgrade|contratacao)|inicio|seguranca|')
    g['PAGE80']=h
def patch126(src,pic):
    import textwrap
    target="    globals()['PAGE74']=entry124(globals()['PAGE74'])\n"
    assert src.count(target)==1 and 'def client126(' not in src
    addition=inspect.getsource(client126).replace("pic='@@PICTURE126@@'","pic="+repr(pic))
    assert '@@PICTURE126@@' not in addition
    return src.replace(target,target+textwrap.indent(addition+'\nclient126(globals())\n','    '),1)
def check126(g):
    import sqlite3,contextlib,tempfile
    from pathlib import Path
    assert g['ENV56']=='dev' and not g['PROD56'] and len(g['PROJECT48'])==10
    assert 'const P126=' in g['HTML48'] and 'const P126=' not in g['ADMIN79']
    assert 'Baixar HTML' not in g['HTML48']
    assert 'function open126' in g['PAGE80'] and 'data-filter126' in g['HTML48']
    sample=dict(row=dict(entry=49000),order=dict(terms='x',charges=[1],offer_snapshot=dict(media_by_channel_cents=dict(meta_ads=70000),total=99000),events=[dict(action='payment'),dict(action='brief')],performance_reports=[dict(calculation=dict(actual_management_fee_cents=19000,channels=dict(meta_ads=dict(actual_cents=5000))))]))
    z=g['redact126'](sample)
    assert len(z['order']['events'])==1 and all(k not in str(z) for k in ['charges','terms','49000','99000','19000']) and '70000' in str(z) and '5000' in str(z)
    print('CHECK Performance · dados operacionais sem extrato OK')
    old=g.copy()
    with tempfile.TemporaryDirectory() as folder:
        def db():
            return sqlite3.connect(Path(folder)/'qa.sqlite')
        @contextlib.contextmanager
        def txn():
            with contextlib.closing(db()) as d,d:yield d
        try:
            g.update(member80=lambda h:dict(csrf='x',k=h,name='QA'),con74=db,transaction80=txn,limit80=lambda *v:None)
            def call(user='A',app='portal',**b):
                return g['respond80'](user,app,dict(op='offers126',k='seo',csrf='x',**b))[0]
            for q in ['A','A']:call(q,note='Proposta de teste',kind='upgrade')
            assert len(call()['items'])==1 and not call('B')['items']
            try:call(app='comercial')
            except g['Invalid80']:pass
            else:raise AssertionError()
        finally:g.update(old)
    assert g['cart80'](dict(performance=dict(meta_ads=70000)),10,g['day74']())['fee']==19000
    print('CHECK Portal · pedido, isolamento e duplicidade OK')
def deploy(mode,version=126,prior=None,patch=patch126,check=check126):
    assert mode in ('plan','apply','verify','back') and __debug__ and os.geteuid()==0 and sys.flags.isolated
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    p=cwd/'r124.py'
    assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='c5793f1eef46c198a82a78db90b12b07bc514f8325d5c8bf69488c4d304fc343'
    v=runpy.run_path(str(p))
    e,(m,paths,domain,get)=v['setup124']()
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    locks=[]
    for q in [cwd/'lock118',Path('/var/lib/imagine-ops/conta107/lock'),Path('/var/lib/imagine-ops/cliente52/qa/lock')]:
        f=private(q).open('a');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
    code=private(Path('/opt/imagine-conta21/api.py'))
    backup=cwd/('conta'+str(version)+'.before')
    base=v['social124'](private(cwd/'api.py.before124').read_text())
    assert hashlib.sha256(base.encode()).hexdigest().startswith('0aeb9c044e8567')
    photos=e['images'](get('conta','/via-conta/entrar/sites')[2])
    assert len(photos)==2 and len(photos[0])>65000 and re.fullmatch(r'data:image/(?:png|webp|jpeg);base64,[A-Za-z0-9+/=]+',photos[0])
    if prior:base=prior(base,photos[0])
    nxt=patch(base,photos[0])
    compile(nxt,'conta','exec')
    before,after,current=base.encode(),nxt.encode(),code.read_bytes()
    print('BASE',*[hashlib.sha256(x).hexdigest()[:16] for x in (before,after,current)])
    assert current in (before,after)
    if mode=='verify':assert current==after
    if mode!='back':
        tests=inspect.getsource(check126)+"\ncheck126(g)\n"
        if version!=126:tests+=inspect.getsource(check)+'\n'+check.__name__+'(g)\n'
        m['run118local']("g={'__name__':'qa'}\nexec(compile("+repr(after)+",'conta','exec'),g)\n"+tests)
    def health(target):
        assert code.read_bytes()==target
        rpc('systemctl','is-active','--quiet','imagine-conta21.service','nginx.service','imagine-graph531.socket')
        for key,url,marker in [('performance','/cliente-performance/',b'const P126='),('sites','/cliente-sites/',b'function draw49'),('portal','/contratar/',b'function open126'),('admin','/imagine-admin/',b'data-dev-patch="118"'),('portal','/social/',b'data-return122'),('agents','/cliente',b'')]:
            c,headers,body=get(key,url)
            assert c==200
            if target==after or version!=126 or key in ('admin','sites','agents','portal') and url!='/contratar/':assert marker in body
            if version==127 and target==after and key in ('sites','portal') and url!='/contratar/':assert b'product127' in body
        print('CHECK rotas HTTPS e servicos OK')
    health(current)
    if mode=='plan':return
    if not backup.exists() and mode=='apply' and current==before:
        with backup.open('xb') as b:b.write(before);b.flush();os.fsync(b.fileno())
    assert private(backup).read_bytes()==before
    print('CHECK backup OK')
    target=before if mode=='back' else after
    if current==target:return
    def restart(want):
        rpc('systemctl','restart','imagine-conta21.service')
        for n in range(12):
            time.sleep(1)
            try:health(want);return
            except Exception:
                if n==11:raise
    try:
        write(code,current,target)
        restart(target)
    except BaseException:
        if code.read_bytes()==target:
            write(code,target,current)
            restart(current)
            print('CHECK restaurado')
        raise
if __name__=='__main__':
    try:deploy(sys.argv[1]);print('R126',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)
