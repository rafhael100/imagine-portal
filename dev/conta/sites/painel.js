// Operação interna do Imagine Sites. Mesmo Admin, mesma sessão e mesma rota de API.
const S109=(()=>{
 const navs=[['fila','Visão geral','grid'],['projetos','Projetos','sites'],['contratos','Implantações','portal'],['revisoes','Revisões','audit'],['ia','Agentes de IA','agents'],['suporte','Manutenção','crm'],['arquivo','Arquivo','security']];
 const steps=[['briefing','Briefing'],['marca','Marca'],['paginas','Páginas'],['busca','SEO'],['previa','Prévia'],['revisao','Revisão'],['entrega','Entrega']];
 const formats={'Onepage':'One Page','Landing page':'Landing Page','Site completo':'Site completo'};
 let turn=0,searchText='',status='',format='',last='',focus='',busy=false,silent=false;
 const url=(view='fila',id='',step='',i='')=>'#sites/'+[view,id,step,String(i)].map(x=>encodeURIComponent(x)).join('/').replace(/\/+$/,'');
 const goto=(title,dest,c='')=>`<a class="s-btn ${c}" href="${E(dest)}">${E(title)}</a>`;
 const action=(title,act,c='',val='')=>`<button class="s-btn ${c}" type="button" data-site="${act}" data-arg="${E(val)}">${E(title)}</button>`;
 const flex=(...items)=>`<div class="s-flex">${items.join('')}</div>`;
 const top=(a,b='')=>`<div class="s-top"><div>${a}</div>${b}</div>`;
 const hint=(s)=>`<p class="s-muted">${E(s)}</p>`;
 const tag=(s,c='')=>`<span class="s-tag ${c}">${E(s)}</span>`;
 const empty=(text,help,cta='')=>`<div class="s-none"><h3>${E(text)}</h3>${hint(help)}${cta}</div>`;
 const info=(label,v)=>`<div class="s-info"><small>${E(label)}</small><p>${E(v||'Ainda não informado')}</p></div>`;
 const guide=(what,copy,links='')=>`<section class="s-guide"><img src="__FACE109__" width="70" height="70" alt="Faísca"><div><small>FAÍSCA  /  PRÓXIMO PASSO</small><h2>${E(what)}</h2>${hint(copy)}</div>${links}</section>`;
 const opt=(all,s)=>Object.entries(all).map(([k,v])=>`<option value="${E(k)}" ${k===s?'selected':''}>${E(v)}</option>`).join('');
 const select=(name,label,list,s='')=>`<label>${E(label)}<select name="${name}">${opt(list,s)}</select></label>`;
 const inp=(name,label,v='',max=130,type='text',optional=false)=>`<label>${E(label)}${optional?' (opcional)':''}${type==='area'?`<textarea rows="${max>1500?6:3}" name="${name}" maxlength="${max}" ${optional?'':'required'}>${E(v)}</textarea>`:`<input name="${name}" type="${type}" maxlength="${max}" value="${E(v)}" ${optional?'':'required'}>`}</label>`;
 const check=(name,label,required=true)=>`<label class="s-check"><input type="checkbox" name="${name}" value="sim" ${required?'required':''}>${E(label)}</label>`;
 const hidden=(k,v)=>`<input type="hidden" name="${k}" value="${E(v)}">`;
 const pair=(a,b)=>`<div class="s-pair">${a+b}</div>`;
 const form=(op,fields,cta,c='s-main',next='')=>`<form data-op109="${op}" data-next="${next}">${fields}<div><button type="submit" class="s-btn ${c}">${E(cta)}</button></div></form>`;
 const card=(title,h)=>`<section class="s-card"><h2>${E(title)}</h2>${h}</section>`;
 const badge=r=>tag(r.arch?'Arquivado':r.ready?'Conferido':r.state,r.state==='Ajustes'?'s-red':r.state==='Aprovado'?'s-green':'');
 const editor=(id,s='',i='')=>url('projeto',id,s,i);
 const row=(title,sub,tools='')=>top(`<h3>${E(title)}</h3>${hint(sub)}`,tools);
 const date=d=>d?d.split('-').reverse().join('/'):'Sem prazo';
 const section=(t,c)=>`<section class="s-card">${t}${c}</section>`;
 function head(label,title,copy,links=''){
   return top(`<span class="s-eyebrow">IMAGINE SITES &nbsp; / &nbsp; ${E(label)}</span><h1 tabindex="-1">${E(title)}</h1>${hint(copy)}`,flex(links,action('Atualizar','refresh')))
 }
 function mount(view,html){
   const selected=view==='projeto'||view==='novo'?'projetos':view==='contrato'?'contratos':view;
   frame('grid',`<div id="s109">${html}</div>`);
   const sidebar=root.querySelector('aside nav');
   if(sidebar){
     sidebar.insertAdjacentHTML('afterbegin',`<div class="s-nav"><b>Imagine Sites</b>${navs.map(([k,t,icon])=>`<a class="btn ${k===selected?'selected':''}" ${k===selected?'aria-current="page"':''} href="${url(k)}">${ico(icon)}${t}</a>`).join('')}<b>Administração</b></div>`);
   }
   const pane=$('#s109');
   pane.addEventListener('submit',ev=>{ev.preventDefault();ev.stopPropagation();run(()=>submitForm(ev.target),ev.submitter)});
   pane.addEventListener('click',ev=>{const b=ev.target.closest('[data-site]');if(b)run(()=>handle(b.dataset.site,b.dataset.arg,b),b)});
   if(!silent)pane.querySelector('h1')?.focus({preventScroll:true});
   if(focus){const text=focus;focus='';notice(text)}
 }
 const panelRights=(r,rights)=>!r.arch&&rights.editar&&r.state!=='Em revisão';
 function list(view,data,contracts){
   const {rows,rights,today}=data;
   const active=rows.filter(r=>!r.arch),review=active.filter(r=>['Em revisão','Ajustes'].includes(r.state)),maint=active.filter(r=>r.opened);
   const delayed=r=>!r.ready&&r.due&&r.due<today;
   const pending=contracts?.rows?.filter(r=>r.stage!=='done')||[];
   const create=rights.criar?goto('+ Novo projeto',url('novo'),'s-main'):'';
   const queue=[...active].sort((a,b)=>{
     const rank=r=>r.ready?9:delayed(r)?0:r.state==='Ajustes'?1:r.priority==='Alta'?2:r.opened?3:r.state==='Em revisão'?5:4;
     return rank(a)-rank(b)||(a.due||'z').localeCompare(b.due||'z')
   });
   const selected=({arquivo:rows.filter(r=>r.arch),suporte:maint,revisoes:review,ia:active,projetos:active})[view]||queue;
   const home=view==='fila',title=navs.find(n=>n[0]===view)?.[1]||'Visão geral';
   const desc=({fila:'Organize as entregas, acompanhe o trabalho da equipe e veja o que pede atenção.',suporte:'Responda às solicitações abertas no painel do cliente. O atendimento oficial continua no Portal.',revisoes:'Confira a prévia enviada ao cliente e trate os ajustes solicitados.',ia:'Acompanhe o treinamento, o orçamento e a conferência automática das prévias fictícias.',arquivo:'Consulte ou reative um projeto sem apagar seu histórico.',projetos:'Projetos da conta vinculada. Os serviços contratados ficam em Implantações.'})[view];
   let h=head('OPERAÇÃO',home?'Produção de sites':title,desc,view==='arquivo'?'':create);
   const first=queue.find(r=>!r.ready||r.opened);
   if(home){
     const metric=(view,t,n,sub)=>`<a class="s-meter" href="${url(view)}"><small>${E(t)} <span aria-hidden="true">→</span></small><strong>${E(n)}</strong>${hint(sub)}</a>`;
     h+=`<div class="s-meters">${metric('projetos','Projetos ativos',active.length,active.filter(delayed).length+' com prazo vencido')+metric('revisoes','Em revisão ou ajuste',review.length,review.filter(r=>r.state==='Ajustes').length+' pedidos de ajuste')+metric('suporte','Manutenção',maint.reduce((a,r)=>a+r.opened,0),'Solicitações em aberto')+metric('contratos','Implantações',contracts?pending.length:'—',contracts?'Contratos em andamento':'Consulta indisponível')}</div>`;
     const pendingAI=first&&['queue','writing','validate','checking','budget'].includes(first.auto);
     h+=pendingAI?guide(first.name,data.labels[first.auto]+'. A redação e a auditoria são automáticas. Acompanhe os resultados da equipe.',goto('Acompanhar agentes →',editor(first.id,'ia'),'s-main')):first?guide(first.name,first.state==='Ajustes'?'Confira o pedido do cliente e prepare outra versão.':first.opened?'Há pedidos de manutenção para responder.':first.state==='Em revisão'?'A prévia está com o cliente. Confira o histórico antes de prosseguir.':'Retome a primeira etapa pendente e confira as verificações de qualidade.',goto('Retomar projeto →',editor(first.id,first.state==='Ajustes'?'revisao':first.opened?'suporte':''),'s-main')):
        pending.length?guide('Há implantações no Portal','Confira o briefing e as ações disponíveis para cada contrato.',goto('Ver implantações →',url('contratos'),'s-main')):
        guide(active.length?'Conferências concluídas':'Comece pelo briefing',active.length?'Confira as versões e os próximos passos no Portal.':'Escolha o formato, defina o público e descreva a oferta. A trilha vai orientar a equipe até a entrega.',goto('Como funciona',url('guia'),'s-main'));
   }
   if(view==='ia')h+=academy(data);
   const matches={todos:'Todos os estados',Rascunho:'Rascunho','Em revisão':'Em revisão',Ajustes:'Ajustes',Aprovado:'Aprovado',atraso:'Prazo vencido'};
   const filtered=selected.map(r=>{
      const step=view==='suporte'?'suporte':view==='revisoes'?'revisao':view==='ia'?'ia':'';
      return `<div class="s-entry" data-id109="${E(r.id)}"><div><a class="s-title" href="${editor(r.id,step)}">${E(r.name)}</a>${hint((formats[r.kind]||r.kind)+' · v'+r.rev+' · '+r.pages+' pág.')}</div><div>${badge(r)}${hint((r.opened?r.opened+' em manutenção':'')+(r.auto?' '+data.labels[r.auto]:''))}</div><div><b>${E(r.owner||'Sem responsável')}</b>${hint(date(r.due)+' · '+r.priority)}${delayed(r)?tag('Prazo vencido','s-red'):''}</div>${goto('Abrir →',editor(r.id,step))}</div>`
   }).join('');
   const tools=`<div class="s-filters"><label>Buscar<input name="q" value="${E(searchText)}" placeholder="Projeto ou responsável" type="search"></label>${select('status','Situação',matches,status)}${select('kind','Formato',{'':'Todos os formatos',...formats},format)}${action('Limpar','clear')}</div>`;
   h+=section(top(`<h2>${home?'Fila da equipe':title}</h2>`,`<span class="s-total" aria-live="polite"></span>`),selected.length?tools+filtered+`<p data-zero hidden>Nenhum projeto corresponde à busca.</p>`:
     empty(home?'Sua fila está livre':'Nenhum projeto nesta seleção',home?'Crie um projeto avulso ou acompanhe uma implantação contratada.':'Acesse todos os projetos para consultar outras etapas.',home?goto('Ver contratos',url('contratos')):goto('Todos os projetos',url('projetos'))));
   if(home)h+=card('Agentes de IA',row('Redação e auditoria',data.school.day?'Treinamento de '+date(data.school.day)+' · '+data.school.cases.filter(x=>x.state==='ok').length+' de '+data.school.cases.length+' exercícios passaram.':'Aguardando o primeiro ciclo de treinamento.',goto('Ver treinamento →',url('ia'))))+legacy();
   mount(view,h);
   const filter=()=>{
     const pane=$('#s109'),tools=pane.querySelector('.s-filters');if(!tools)return;
     searchText=tools.querySelector('[name=q]').value;status=tools.querySelector('[name=status]').value;format=tools.querySelector('[name=kind]').value;
     const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
     let n=0;pane.querySelectorAll('[data-id109]').forEach((node,i)=>{
       const r=selected[i];node.hidden=!norm(r.name+' '+r.owner).includes(norm(searchText))||!!(format&&format!==r.kind)||(status!=='todos'&&!(status==='atraso'?delayed(r):r.state===status));if(!node.hidden)n++
     });pane.querySelector('[data-zero]').hidden=!!n;pane.querySelector('.s-total').textContent=n+' de '+selected.length
   };
   $('#s109 .s-filters')?.addEventListener('input',filter);filter();
 }
 function legacy(){
   return card('Pedidos anteriores e equipe',hint('Acesse os pedidos da operação anterior, os arquivos recebidos e as demandas da equipe.')+flex(...sections49.sites.map((t,i)=>i===4?'':goto(t,url79(t))),goto('Guia da jornada',url('guia'))))
 }
 function brief(c){
  const v=c.privacy||{};
  return pair(inp('name','Nome do projeto',c.name),select('kind','Formato',formats,c.kind))+inp('goal','Objetivo do site',c.goal,250)+inp('brief','Quem é o público e o que procura?',c.brief,900,'area')+inp('offer','Oferta principal',c.offer,600,'area')+pair(inp('region','Região',c.region,130,'text',true),inp('domain','Domínio pretendido',c.domain,253,'text',true))+
    '<h3>Privacidade do site</h3>'+hint('Use dados públicos da empresa. Complete antes da revisão.')+
    inp('priv_owner','Responsável pelo tratamento',v.priv_owner,150,'text',true)+
    inp('priv_email','Canal público de privacidade',v.priv_email,254,'email',true)+
    inp('priv_use','Dados e finalidades',v.priv_use,650,'area',true)+
    inp('priv_keep','Prazos de conservação',v.priv_keep,300,'area',true)+
    inp('priv_share','Compartilhamento',v.priv_share,400,'area',true)+
    select('priv_mode','Recursos previstos',{essenciais:'Somente o necessário',leitura:'Preferências de leitura',outros:'Outras integrações a conferir'},v.priv_mode)

 }
 function workspace(d,step,index){
   const {row:r,config:c,rights,staff}=d,ps=c.pages;
   step=step||d.stages.find(t=>!t.done)?.tab||'entrega';
   if(step!=='historico'&&(!Number.isInteger(index)||index<0||index>ps.length||(!ps[index]&&step!=='paginas')))index=0;
   const p=ps[index]||{},edit=panelRights(r,rights),dest=(s,n='')=>editor(r.id,s,n);
   const jump=(s,t,n='',cls='')=>goto(t,dest(s,n),cls);
   const guard=r.state==='Aprovado'?check('rewrite','Abrir novo rascunho e solicitar outra revisão após a alteração.'):'';
   const save=(op,body,label,next='')=>edit?form(op,body+guard,label,'s-main',next):'';
   const listing=steps.map(([k,t],i)=>`<a href="${dest(k)}" ${step===k?'aria-current="step"':''}><i>${d.stages[i].done?'✓':i+1}</i>${t}</a>`).join('');
   let h=head(formats[r.kind]||'Projeto',r.name,'Versão '+r.rev+' · '+r.state+' · '+d.stages.filter(t=>t.done).length+' de 7 etapas concluídas',goto('← Projetos',url('projetos')));
   h+=`<nav class="s-trail" aria-label="Trilha do site">${listing}</nav>`;
   const extras=[['equipe','Planejamento'],['ia','Agentes de IA'],['qualidade','Qualidade'],['suporte','Manutenção ('+r.opened+')'],['historico','Versões']];
   h+=`<nav class="s-links" aria-label="Ferramentas do projeto">${extras.map(([k,t])=>jump(k,t,'',step===k?'s-dark':'')).join('')}</nav>`;
   if(r.arch)h+=guide('Projeto arquivado','O conteúdo está disponível para consulta.',rights.excluir?action('Reativar','archive'):'');
   else if(r.state==='Em revisão'&&!['revisao','suporte','historico'].includes(step))h+=hint('O conteúdo está em revisão. Para reabrir a edição, solicite ajustes na etapa Revisão.');
   const chosen=d.stages.find(t=>t.tab===step),next=d.stages.find(t=>!t.done);
   const pages=()=>flex(...ps.map((x,i)=>jump(step,x.title,i,index===i?'s-dark':'')),step==='paginas'&&r.kind==='Site completo'&&edit?jump(step,'+ Adicionar página',ps.length):'');
   const pageMissing=empty('Ainda não há páginas','Cadastre o conteúdo da página inicial primeiro.',jump('paginas','Criar página'));
   let content='';
   if(step==='briefing')content=card('Objetivo e público',edit?save('briefing',brief(c),'Salvar e ir para marca','marca'):info('Público',c.brief)+info('Objetivo',c.goal)+info('Oferta',c.offer)+info('Região',c.region)+info('Domínio',c.domain));
   if(step==='marca'){
     content=card('Identidade visual',edit?save('marca',pair(inp('brand','Marca',c.brand),inp('tone','Tom de voz',c.tone))+inp('color','Cor principal',c.color||'#F9941D',7,'color')+inp('directions','Orientações',c.directions,700,'area',true),'Salvar identidade','paginas'):info('Marca',c.brand)+info('Tom',c.tone)+info('Cor',c.color)+info('Orientações',c.directions));
     content+=card('Materiais autorizados',(c.materials||[]).map((x,i)=>row(x.name,x.url+' '+x.note,edit?form('retirar',hidden('pos',i)+guard,'Retirar',''):'')).join('')+
       save('material',inp('asset','Nome do material')+inp('url','Referência HTTPS','',500,'url')+inp('note','Observação','',280,'text',true)+check('rights','O uso deste material foi autorizado.'),'Adicionar referência'))
   }
   if(step==='paginas'){
     let tools='';
     if(index&&p.title&&edit)tools=flex(...[-1,1].map(dir=>index+dir>0&&index+dir<ps.length?form('mover',hidden('pos',index)+hidden('dir',dir)+guard,dir===1?'Mover para baixo':'Mover para cima',''):''),
       form('remover',hidden('pos',index)+check('confirm','Confirmo a remoção desta página.')+guard,'Remover página',''));
     const text=pair(inp('title','Nome no menu',p.title||(!index?'Início':''),90),index?inp('slug','Caminho sem barras',p.slug,90):hint('A página inicial abre na raiz do domínio.'))+
       inp('headline','Chamada principal',p.headline)+inp('copy','Apresentação',p.copy,6000,'area')+inp('benefits','Benefícios, um por linha',p.benefits,900,'area')+
       pair(inp('cta','Texto do botão',p.cta),inp('url','Destino HTTPS',p.url,900,'url'))+inp('extra','Seções adicionais',p.extra,1200,'area',true);
     content=card('Páginas e seções',pages()+(edit?save('pagina',hidden('pos',index)+text,'Salvar e revisar SEO','busca')+tools:p.title?info('Chamada',p.headline)+info('Texto',p.copy)+info('Benefícios',p.benefits)+info('Botão',p.cta+' · '+p.url)+info('Seções',p.extra):pageMissing));
   }
   if(step==='busca')content=card('SEO e conversão',!ps.length?pageMissing:pages()+(edit?save('busca',hidden('pos',index)+inp('term','Tema de busca',p.term,90)+inp('meta','Título na busca',p.meta,90)+inp('description','Descrição na busca',p.description,230,'area')+(r.kind==='Landing page'?inp('form','Campos previstos para o formulário',p.form,260,'area',true):''),'Salvar e visualizar','previa'):
     info('Tema',p.term)+info('Título',p.meta)+info('Descrição',p.description)+info('Formulário',p.form))+(p.meta?`<div class="s-search"><small>${E(c.domain||'Domínio a definir')}/${E(p.slug)}</small><h3>${E(p.meta)}</h3>${hint(p.description)}</div>`:''));
   const review=edit&&d.privacy_ok&&r.state==='Rascunho'&&d.stages.slice(0,4).every(t=>t.done)?form('review',check('preview','Conferi todas as páginas da versão '+r.rev+'. Disponibilizar a prévia no painel do cliente.'),'Enviar para revisão','s-main','revisao'):'';
   if(step==='previa'){
     const color=/^#[a-fA-F0-9]{6}$/.test(c.color)?c.color:'#F9941D';
     const v=c.privacy||{};
     const footer='<footer style="overflow-wrap:anywhere"><details><summary>Política de Privacidade</summary>'+
        (d.privacy_ok?info('Responsável',v.priv_owner)+info('Canal de privacidade',v.priv_email)+info('Dados e finalidades',v.priv_use)+info('Conservação',v.priv_keep)+info('Compartilhamento',v.priv_share):hint('Privacidade pendente no briefing.'))+
        '</details><details><summary>Preferências de cookies</summary>'+hint(v.priv_mode==='leitura'?'Demonstração de leitura disponível no painel do cliente. Esta prévia não grava preferências.':'Prévia sem recursos opcionais ativos.')+'</details></footer>';
     content=card('Prévia editorial',!ps.length?pageMissing:pages()+flex(action('Computador','wide'),action('Celular','narrow'))+
      `<div class="s-preview" style="border-top-color:${color}"><small>${E(c.brand||r.name)}</small><h2>${E(p.headline)}</h2><p>${E(p.copy)}</p><ul>${String(p.benefits||'').split('\n').map(v=>'<li>'+E(v)+'</li>').join('')}</ul><p>${E(p.extra)}</p><b>${E(p.cta)}</b>${p.form?hint('Formulário previsto · '+p.form):''}${footer}</div>`+hint('Prévia sem envio. Destino do botão · '+p.url)+review)
   }
   if(step==='revisao'){
     content=card('Revisão da versão '+r.rev,badge(r)+(d.reason?info('Último ajuste solicitado',d.reason):'')+
       hint('A aprovação da prévia cabe ao cliente. O aceite contratual continua no Portal.')+flex(jump('previa','Conferir prévia'),jump('qualidade','Ver verificações'))+
       (!r.arch&&r.state==='Em revisão'&&rights.aprovar?form('fix',inp('reason','O que deve ser ajustado?',undefined,500,'area')+check('visible','Este motivo ficará visível para o cliente.'),'Solicitar ajustes'):review||
       (r.state==='Ajustes'?jump('paginas','Editar conteúdo'):'')||(!r.arch&&r.state==='Rascunho'?hint('Complete as quatro primeiras etapas para enviar a prévia.'):'') ))
   }
   if(step==='entrega')content=card('Conferência de entrega',info('Domínio pretendido',c.domain)+info('Aprovação da prévia',r.state==='Aprovado'?'Aprovada pelo cliente no Dev':'Aguardando aprovação')+info('Lista do cliente',r.ready?'Conferida':'Pendente')+
     hint('O domínio informado não confirma registro, HTTPS ou publicação. Confira os termos e encaminhe a entrega do contrato pelo Portal.')+
     flex(jump('qualidade','Revisar qualidade'),goto('Ver implantações',url('contratos')),rights.exportar?action('Baixar resumo','export'):'')); 
   if(step==='qualidade'){
     const ok=d.checks.filter(x=>x.ok).length;
     content=card('Qualidade · '+ok+' de '+d.checks.length+' verificações',hint('Análise local sobre os campos salvos. Não consulta o Google, o domínio ou a página publicada.')+
       [...d.checks].sort((a,b)=>Number(a.ok)-Number(b.ok)).map(t=>row(t.label,t.ok?'Preenchimento conferido':t.help,t.ok?tag('OK','s-green'):jump(t.tab,'Revisar',t.page))).join(''))
   }
   if(step==='equipe')content=card('Responsabilidade e prazo',rights.editar&&!r.arch?
     form('planejar',inp('owner','Responsável',r.owner,80,'text',true)+pair(inp('due','Prazo interno',r.due,10,'date',true),select('priority','Prioridade',{Alta:'Alta',Normal:'Normal',Baixa:'Baixa'},r.priority)),'Salvar planejamento'):
     info('Responsável',r.owner)+info('Prazo interno',date(r.due))+info('Prioridade',r.priority))+
     card('Notas internas',hint('Visíveis apenas para a equipe de Sites.')+(rights.editar&&!r.arch?form('nota',inp('note','Registrar uma nota','',440,'area'),'Adicionar nota'):'')+
     [...staff.notes].reverse().map(m=>info(m.author+' · '+date(m.at),m.note)).join(''))+
     (rights.excluir?card('Organização',action(r.arch?'Reativar':'Arquivar projeto','archive')):'');
   if(step==='suporte')content=card('Pedidos de manutenção',d.tickets.length?d.tickets.map((t,i)=>section(row(t.topic,date(t.date)+' · v'+t.rev,tag(t.closed?'Encerrado':'Aberto')),
     info('Solicitação do cliente',t.detail)+(t.responses109||[]).map(a=>info('Equipe · '+date(a.at),a.text)).join('')+
     (r.arch||!rights.editar?'':t.closed?form('reabrir',hidden('pos',i),'Reabrir',''):
       form('resposta',hidden('pos',i)+inp('answer','Resposta para o cliente','',600,'area')+check('confirm','Exibir no painel do cliente.')+check('close','Encerrar após responder',false),'Registrar resposta')))).reverse().join(''):empty('Nenhum pedido','Novas solicitações do cliente aparecerão aqui.'));
   if(step==='historico'){
     const diff=d.prior?[...new Set([...Object.keys(c),...Object.keys(d.prior)])].filter(key=>JSON.stringify(d.prior[key])!==JSON.stringify(c[key])):[];
     content=(d.prior?card('Comparar registro '+index+' com o atual',(diff.length?diff.map(key=>pair(info('Antes · '+fieldName(key),describe(d.prior[key])),info('Agora · '+fieldName(key),describe(c[key])))).join(''):hint('Não houve alteração de conteúdo.'))+
      save('restore',hidden('rev',index)+check('confirm','Restaurar o conteúdo como novo rascunho.'),'Restaurar versão','previa')):'')+
      card('Histórico do projeto',d.history.map(t=>row(t.event,t.at,t.version===r.v?tag('Atual','s-green'):jump('historico','Comparar registro '+t.version,t.version))).join(''))
   }
   if(step==='ia')content=agents(d);
   if(!content)content=card('Etapa indisponível',jump('briefing','Abrir projeto'));
   const progress=next?jump(next.tab,'Continuar →','','s-main'):jump('entrega','Ver entrega');
   const sidebar=guide(chosen?.title||next?.title||'Conferir a entrega',chosen?.note||next?.note||'Consulte a entrega oficial no Portal.',next?.tab===step?'':progress)+card('Neste projeto',info('Responsável',r.owner)+info('Prazo interno',date(r.due))+info('Prioridade',r.priority)+jump('equipe','Ver planejamento'))+card('Revisão local',hint(d.checks.filter(x=>!x.ok).length+' pontos para conferir.')+jump('qualidade','Conferir agora'));
   h+=`<div class="s-split"><div>${content}</div><div>${sidebar}</div></div>`;
   mount('projeto',h);
   if(step==='ia'&&['queue','writing','validate','checking'].includes(r.auto))poll();
 }
 const fieldName=k=>({pages:'Páginas',brand:'Marca',brief:'Público',name:'Projeto',kind:'Formato',color:'Cor',goal:'Objetivo',offer:'Oferta',region:'Região',domain:'Domínio',materials:'Materiais',directions:'Orientações',tone:'Tom',headline:'Chamada',cta:'Botão',url:'Destino',benefits:'Benefícios',copy:'Texto',meta:'Título de busca',description:'Descrição',term:'Tema',extra:'Seções',form:'Formulário',title:'Título',slug:'Caminho'})[k]||k;
 function describe(v){
   if(Array.isArray(v))return v.map(describe).join('\n\n');
   if(v&&typeof v==='object')return Object.entries(v).map(([k,t])=>fieldName(k)+' — '+describe(t)).join('\n');
   return String(v??'')
 }

 function academy(d){
   const s=d.school, usd=n=>'US$ '+(n/1e9).toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:5});
   const passed=s.cases.filter(c=>c.state==='ok').length;
   const state={fila:'Na fila',curso:'Em execução',ok:'Passou',falha:'Reprovado',incerto:'Sem confirmação',limite:'Sem reserva'};
   const report=(area,name,desc)=>{
     const done=s.stats[area].reduce((a,z)=>a+z.n,0),ok=s.stats[area].reduce((a,z)=>a+z.ok,0);
     return card(name,hint(desc)+info('Diretriz em uso',s.guides[area])+tag(ok+' de '+done+' exercícios com êxito',done&&ok===done?'s-green':''))
   };
   return guide('Faísca coordena a produção','Todos os dias, o redator e o auditor praticam com casos fictícios. Só as pontuações orientam a escolha das instruções. A produção de prévias por IA aguarda os controles de qualidade.',tag(s.ready?'Etapa liberada':s.cases.some(x=>['fila','curso'].includes(x.state))?'Etapa em avaliação':s.day?'Produção em espera':'Aguardando treino',s.ready?'s-green':''))+
    pair(report('redacao','01  ·  Redator','Escreve chamadas, benefícios, botão e conteúdo para a busca.'),report('auditoria','02  ·  Auditor','Confere a oferta, o público e as promessas. Uma reprovação aciona até uma nova redação.'))+
    card('Treinamento de '+(s.day?date(s.day):'hoje'),hint('Ciclo '+s.round+' · '+passed+' de '+s.cases.length+' testes passaram. A memória preserva resultados e estratégias, sem textos de clientes nem ajuste de pesos do modelo.')+
      s.cases.map(c=>row(s.lessons[c.area],d.scenarios[c.scenario][0]+' · '+formats[c.kind]+' · '+(c.cost?usd(c.cost):'Sem custo confirmado')+(c.tip?' · '+c.tip:''),tag(state[c.state],c.state==='ok'?'s-green':['incerto','falha'].includes(c.state)?'s-red':''))).join('')+
      (s.recent.length?'<details><summary>Ciclos anteriores</summary>'+s.recent.map(c=>info(date(c.day),c.ok+' de '+c.n+' testes passaram')).join('')+'</details>':''))+
    card('Conhecimento por segmento',hint('Cada acerto ou erro atualiza as próximas orientações. Apenas instruções definidas pelo sistema entram no trabalho.')+Object.entries(s.skills).map(([k,t])=>info(d.scenarios[k][0],t.join(' '))).join(''))+
    card('Consumo do Sites Dev',top('<h3>'+usd(d.budget.used)+' reservados de '+usd(d.budget.limit)+'</h3>',tag(d.budget.count+' chamadas reservadas'))+
     '<progress max="'+d.budget.limit+'" value="'+d.budget.used+'"></progress>'+hint('Reserva de US$ 0,01 por tentativa, inclusive se a resposta for incerta. O saldo da Central pode limitar o uso antes do teto diário. Reinício à meia-noite de Brasília.'))
 }
 function agents(d){
    const j=d.staff.jobs[0];
    if(!j)return card('Agentes de IA',hint('Este projeto não foi enviado ao provedor. Consulte os novos exercícios na área de agentes.')+goto('Ver treinamento',url('ia')));
    return card('Execução automática',tag(d.labels[j.status],j.status==='applied'?'s-green':'')+
      info('Origem',j.scenario?'Cenário fictício · '+d.scenarios[j.scenario][0]:'Briefing próprio · processamento local')+
      hint(j.scenario?'O Faísca envia somente o cenário fechado. O redator gera o conteúdo, o auditor confere a versão e a montagem verifica os campos. Uma resposta incerta fica bloqueada.':'Esta versão usa regras locais. Nenhum campo do briefing foi enviado a um modelo externo.')+
      (!d.school.ready&&j.status==='queue'?hint('O projeto fica na fila até a equipe passar nos exercícios. O próximo ciclo é automático.'):'')+info('Uso confirmado',j.tokens+' tokens · US$ '+(j.cost/1e9).toFixed(6).replace('.',','))+
      flex(goto('Ver treinamento',url('ia')),goto('Ver qualidade',editor(d.row.id,'qualidade')),d.row.pages?goto('Abrir prévia',editor(d.row.id,'previa'),'s-main'):''))+
      card('Trilha de produção',[['Entrada','O Faísca separa exemplos fictícios de briefings privados.'],['Estrutura','O formato define as páginas e as seções.'],['Redação e SEO','O agente prepara o texto e os dados da busca para exemplos fictícios.'],['Auditoria','Outro agente confere o conteúdo. Os campos são verificados localmente.'],['Prévia','A montagem aprovada fica disponível no Dev, sem publicar o site.']].map(([k,t],i)=>row((i+1)+' · '+k,t)).join(''))
 }
 function novo(d){
    const test=d.rights.ia?card('Produção com IA · teste fictício',hint('A criação inicia a redação e a auditoria automáticas quando o treinamento liberar a equipe. Até quatro chamadas com reserva de US$ 0,01 cada. O projeto ficará visível na conta Dev vinculada.')+form('novo',pair(select('scenario','Caso de teste',Object.fromEntries(Object.entries(d.scenarios).map(([k,v])=>[k,v[0]]))),select('kind','Formato',formats)),'Criar e iniciar agentes','s-main','ia')):'';
    mount('novo',head('PROJETOS','Novo projeto','Escolha um exemplo fechado ou descreva um projeto para uso local.',goto('Voltar',url('projetos')))+(d.rights.criar?test+card('Briefing próprio · sem envio externo',hint('Com domínio e dados de privacidade completos, a automação monta uma prévia local para avaliação do cliente.')+form('novo',brief({}),'Criar rascunho','s-main','marca')):hint('Acesso de consulta.')))
 }
 function portal(z,id){
   let h=head('PORTAL',id?z.title:'Implantações por contrato',id?z.company+' · '+z.num:'Acompanhe o serviço contratado desde o briefing até a entrega.',id?goto('← Implantações',url('contratos')):'');
   if(!id){
     h+=card('Contratos',z.rows.length?inp('filtrar','Buscar empresa ou contrato','',100,'search',true)+z.rows.map(x=>'<div data-delivery>'+row(x.company+' · '+x.title,x.num+' · '+x.access+' · '+x.label,goto('Acompanhar',url('contrato',x.num)))+'</div>').join(''):empty('Nenhuma implantação','Os contratos aparecem aqui quando disponibilizados pelo Portal.'));
     mount('contratos',h);
     $('#s109 [name=filtrar]')?.addEventListener('input',e=>document.querySelectorAll('[data-delivery]').forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(e.target.value.toLowerCase().trim())));return
   }
   h+=card(z.label,info(z.access,z.detail)+(z.cycles?hint('Dia de vencimento · '+z.day)+z.cycles.map(c=>info(c.future?'Início em '+c.start:'Em vigor',cash82(c.amount)+'/mês')).join('')+z.changes.map(t=>hint('Alteração do dia '+t.old+' para '+t.day)).join(''):'')+(typeof briefCard89==='function'?briefCard89(z,true):''))+
    card('Briefing',z.brief.map((t,i)=>info(z.fields[i],t)).join('')||hint('O briefing ainda não foi enviado.'))+
    Object.entries(z.moves).map(([k,t])=>card(t,form('portal:'+k,inp('note','Orientação ou entrega para o cliente','',700,'area')+check('visible','Confirmo o registro no Portal Dev.'),t))).join('')+
    card('Histórico',z.events.map(t=>info(new Date(t.at*1000).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo'})+' · '+t.actor,t.note)).join(''));
   mount('contrato',h)
 }
 const hashParts=()=>location.hash.split('/').slice(1).map(s=>decodeURIComponent(s));
 function poll(){
    const at=turn,hash=location.hash;
    setTimeout(()=>{if(at===turn&&hash===location.hash&&!busy&&!document.hidden&&$('#s109')&&!$('#s109').contains(document.activeElement?.closest('input,select,textarea')||null))run(()=>open(true))},6500)
 }
 async function open(polling=false){
   const at=++turn,hash=location.hash;
   let [view,id='',step='',ix='']=hash.startsWith('#sites/')?hashParts():[];
   if(!view)view='fila';
   const i=/^\d{1,7}$/.test(ix)?Number(ix):0;
   const isPortal=['contrato','contratos'].includes(view);
   const d=await (isPortal?c49('delivery83',{action:id?'detail':'list',num:id}):c49('sites109',{action:'get',id:view==='projeto'?id:'',snapshot:step==='historico'?i:0}));
   const contracts=view==='fila'?await c49('delivery83',{action:'list'}).catch(()=>null):null;
   if(at!==turn||hash!==location.hash)return;
   last=d;silent=polling;
   const y=window.scrollY;
   if(isPortal)portal(d,id);
   else if(view==='novo')novo(d);
   else if(view==='projeto'&&id)workspace(d,step,i);
   else if(view==='guia')mount(view,head('GUIA','Da ideia à entrega','Conheça a jornada de cada projeto.',goto('Voltar',url()))+card('Trilha do site',steps.map(([k,t],i)=>row((i+1)+' · '+t,['Descreva a oferta e para quem ela foi criada.','Defina cores, linguagem e referências autorizadas.','Organize o menu e o conteúdo.','Confira como a página será apresentada nas buscas.','Veja a versão para computador e celular.','O cliente pode acompanhar cada versão e sugerir ajustes.','Confira o domínio e acompanhe o contrato no Portal.'][i])).join(''))+legacy());
   else {list(view,d,contracts);if(view==='ia'&&d.school.cases.some(c=>['curso','fila'].includes(c.state)))poll()}
   silent=false;if(polling)window.scrollTo(0,y)
 }
 async function write(op,fields,next){
   if(busy)return;
   const hash=location.hash,[view,id,step,idx]=hashParts(),r=last.row||{};
   busy=true;
   try{
     let dest=hash;
     if(op.startsWith('portal:')){
       await c49('delivery83',{action:op.slice(7),rev:last.rev,num:last.num,note:fields.note})
     }else{
       const z=await c49('sites109',{action:op,fields,id:r.id||'',v:r.v||0,sv:r.sv||0});
       dest=editor(z.id,next||step||'briefing',next==='busca'||next==='previa'&&op==='busca'?fields.pos:next||['remover','restore','mover'].includes(op)?'':idx)
     }
     if(hash!==location.hash)return;
     focus='Alteração registrada no Dev.';
     if(dest===hash)await open();else location.hash=dest
   }finally{busy=false}
 }
 function submitForm(f){return write(f.dataset.op109,Object.fromEntries(new FormData(f)),f.dataset.next)}
 function handle(act,val,button){
   if(act==='refresh')return open();
   if(act==='clear'){searchText=status=format='';return open()}
   if(act==='wide'||act==='narrow')$('#s109 .s-preview').classList.toggle('mobile',act==='narrow');
   if(act==='archive'&&confirm(last.row.arch?'Reativar este projeto?':'Arquivar este projeto sem apagar o histórico?'))return write('archive',{},'equipe');
   if(act==='export'&&last.rights.exportar)download49('resumo-sites-dev.txt',[last.row.name,'Versão '+last.row.rev,last.row.state,last.config.domain,...last.checks.map(x=>(x.ok?'OK · ':'Pendente · ')+x.label)].join('\n'))
 }
 return {open,editor,url}
})();
