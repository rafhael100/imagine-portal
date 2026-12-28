// Integrado ao escopo do Portal do cliente. Acesso sempre depende do servidor.
const conhecer = (()=>{
 /* ROTEIROS */
 const face=()=>'<img alt="" src="'+e($('face84').src)+'">';
 const stepIcon=k=>icon(k==='growth'?'idea':k);
 const b=(cmd,label,cl='',more='')=>`<button type="button" class="${cl}" data-tour="${cmd}" ${more}>${label}</button>`;
 const access=(m,k)=>{
   const native=m.links[k==='site'?'sites':k];
   const rows=m.rows.filter(x=>x.offer===k&&x.access!=='Encerrado');
   const done=rows.find(x=>['Ativo','Cancelamento solicitado'].includes(x.access)&&x.stage==='done');
   const work=rows.find(x=>['Ativo','Cancelamento solicitado'].includes(x.access));
   const blocked=rows.find(x=>x.access==='Suspenso');
   const detail=x=>'#servico/'+x.num;
   const impl=k==='agents'&&m.implants.find(x=>['open','doing'].includes(x.stage));
   if(done)return ['Ativo','Acessar sistema',native||detail(done)];
   if(work||impl)return ['Em implantação','Acompanhar implantação',work?detail(work):impl.url];
   if(blocked)return ['Suspenso','Regularizar acesso','/financeiro/#bills'];
   const pending=(m.tourPending||[]).find(x=>x.offer===k);
   if(rows.length||pending)return ['Em andamento',pending?.review?'Revisar contrato':'Acompanhar pedido',pending?.review?'#contratos':'#pedidos'];
   if(native&&!m.rows.some(x=>x.offer===k))return ['Acesso liberado','Acessar sistema',native];
   return ['Demonstração','Conhecer por dentro',''];
 };
 const suggest=m=>{
   const owns=k=>access(m,k)[1]==='Acessar sistema', available=k=>!access(m,k)[2];
   const choices=[
    [owns('whatsapp'),'crm','Você já atende pelo WhatsApp. Veja como levar o pedido da Ana para o funil e agendar o retorno do Bruno.'],
    [owns('site')||owns('onepage'),'seo','Seu site já está no ar? Veja como ajudar quem pesquisa na sua região a encontrar suas páginas.'],
    [owns('performance'),'crm','Quais anúncios viraram vendas? Acompanhe cada conversa até o fechamento no CRM.'],
    [owns('social')||owns('site')||owns('landing'),'performance','Descubra como atrair visitas para sua oferta e comparar o custo por contato.'],
    [owns('whatsapp'),'agents','Veja como um agente pode responder às primeiras perguntas e passar a conversa para a equipe.'],
    [owns('crm'),'whatsapp','Veja como organizar os atendimentos da equipe e dar continuidade às negociações.'],
    [Object.keys(guias).filter(owns).length>=2,'growth','Veja como conectar os serviços da empresa e acompanhar o caminho até a venda.']
   ];
   return choices.filter(([ok,k])=>ok&&available(k));
 };
 function tile(m,k){
   const [name,desc]=guias[k],[status,action,url]=access(m,k);
   const inner=`<span class="flex90">${stepIcon(k)}<span class="fcTag ${status==='Suspenso'?'fcSusp':status==='Em implantação'?'fcImpl':url?'fcHas':''}">${status}</span></span><strong>${e(name)}</strong><span class="fcDesc">${e(desc)}</span><span class="fcAction">${action} ${i('arrow',16)}</span>`;
   return `<section class="tile90 fcTile" data-product="${k}">${url?a(url,inner,'fcMain')+b('open-'+k,'Ver demonstração','fcSecondary','aria-label="Ver demonstração de '+e(name)+'"'):b('open-'+k,inner,'fcMain')}</section>`;
 }
 function catalogo(m,all){
   const keys=Object.keys(guias),groups=[...keys.filter(k=>access(m,k)[2]),...keys.filter(k=>!access(m,k)[2])];
   const rec=suggest(m)[0];
   const pitch=rec?rec[2]:'Explore os painéis com dados fictícios. Eu mostro o que cada recurso pode fazer pela sua empresa.';
   const k=rec?rec[1]:groups.find(x=>!access(m,x)[2])||'crm';
   return `<div class="fcIntro">${face()}<div><h2>Conheça com o Faísca</h2><p>${e(pitch)}</p></div>${b('open-'+k,'Conhecer '+e(guias[k][0])+i('arrow',16),'go90')}</div>
    ${all?'<div class="filters90"><label>'+i('search',18)+'<input type="search" id="filter90" aria-label="Buscar aplicativo ou contrato" placeholder="Buscar aplicativo ou contrato"></label><div>'+btn('grid',i('grid',18),'selected90','Exibir em grade')+btn('list',i('list',18),'','Exibir em lista')+'</div></div>':''}
    <div id="items90"><div class="grid90">${groups.map(k=>tile(m,k)).join('')}</div>
    ${all&&m.rows.length?'<div class="heading90"><h2>Serviços por contrato</h2></div><div class="grid90">'+cards(m).filter(x=>!x.app).map(appCard).join('')+'</div>':''}</div>
    ${all?'<p id="empty90" hidden>Nenhum resultado. Confira o nome ou o número do contrato.</p>':a('#aplicativos','Ver aplicativos e contratos'+i('arrow',16),'link90 fcAll')}`;
 }
 let reviewed;
 let tour,origin,key,idx,mode,results,visited,session,voiceOn=false,volume=.85,utter,paused=false,automatic=false,caption=true,timer,checkout;
 let queue=Promise.resolve();
 const log=(event,step=-1,ctx={key,session})=>{
   if(!ctx?.key||!ctx.session||!data.account)return;
   const account=data.account,body={product:ctx.key,visit:ctx.session,event,step};
   if(event==='cart')body.orderRef=nonce;
   queue=queue.then(()=>data.account===account&&api('tourFaisca',body)).catch(()=>{});
 };
 const voice=()=>window.speechSynthesis?.getVoices().filter(v=>v.localService&&/^pt[-_]BR$/i.test(v.lang)&&!/espeak|festival|flite|mbrola|pico/i.test(v.name)).sort((l,r)=>Number(/natural|premium|enhanced/i.test(r.name))-Number(/natural|premium|enhanced/i.test(l.name)))[0];
 function stop(){
   clearTimeout(timer);paused=false;
   if(utter){utter=null;window.speechSynthesis.cancel();if(window.speechSynthesis.paused)window.speechSynthesis.resume()}
 }
 function end(){
   stop();automatic=false;voiceOn=false;
   if(tour){tour.close();tour.remove();tour=null}
   if(tour===null&&origin?.isConnected)origin.focus({preventScroll:true});origin=null;
 }
 function narrate(){
   stop();
   const v=voice(),text=tour.querySelector('.fcScript')?.textContent;
   if(!text)return;
   const fail=()=>{
     automatic=false;voiceOn=false;utter=null;caption=true;
     if(!tour)return;
     tour.querySelector('.fcScript').hidden=false;
     tour.querySelector('.fcHint').textContent='Voz local em português indisponível. Acompanhe pelo texto.';
     controls()
   };
   if(!v||!window.SpeechSynthesisUtterance)return fail();
   const msg=utter=new SpeechSynthesisUtterance(text);msg.lang='pt-BR';msg.voice=v;msg.volume=volume;
   msg.onend=()=>{if(utter!==msg)return;utter=null;controls();if(automatic&&!paused)timer=setTimeout(()=>step(idx+1),1600)};
   msg.onerror=()=>{if(utter===msg)fail()};
   try{window.speechSynthesis.speak(msg);controls()}catch{fail()}
 }
 function controls(){
   const box=tour?.querySelector('.fcAudio');if(!box)return;
   const say=utter?(paused?'Retomar':'Pausar'):'Ouvir';
   box.innerHTML=b('speak',say,'','aria-label="'+say+' o Faísca"')+
     '<label>Volume<input type="range" min="0" max="100" value="'+Math.round(volume*100)+'" aria-label="Volume da voz"></label>'+
     b('captions','CC','','aria-label="Legendas" aria-pressed="'+caption+'"')+
     (mode==='guide'?b('auto',automatic?'Parar automático':'Auto','','aria-label="Avanço com narração" aria-pressed="'+automatic+'"'):'');
   box.querySelector('input').onchange=ev=>{volume=Number(ev.target.value)/100;if(utter)narrate()};
 }
 function step(n){
   const items=guias[key][2];
   if(n>=items.length){
     if(visited.size===items.length)log('complete');
     automatic=false;mode='end';idx=items.length-1;
   }else{
     idx=Math.max(0,n);visited.add(idx);log('step',idx);
   }
   draw()
 }
 const examples={
  'crm:1':['Hoje · Revisar proposta da loja','Amanhã · 10h','Bruno · Horário livre'],
  'crm:2':['Contato · Ana Ribeiro','Canal de entrada · WhatsApp','Campanha de origem · A identificar'],
  'crm:3':['Proposta enviada','Aguardar 2 dias','Se não houver resposta, criar tarefa'],
  'whatsapp:1':['Ana Ribeiro','Vocês fazem entrega em Fortaleza?','Atalhos · Entrega, pagamento e montagem'],
  'whatsapp:2':['Ana Ribeiro','Conseguem me dizer o prazo para o Meireles?','Em atendimento · Bruno'],
  'whatsapp:3':['Sexta · 14h','Confirmar entrega com Ana','Responsável · Bruno'],
  'agents:0':['Lia · Atendimento','Leo · Vendas','Bia · Agendamento'],
  'agents:1':['Ana Ribeiro','Vocês fazem entrega?','Base da loja · Entrega em Fortaleza'],
  'agents:2':['Ana Ribeiro','Tem desconto à vista?','Lia · Autorização humana necessária'],
  'performance:0':['Alcance local','Visitas à página da coleção','Solicitações de orçamento'],
  'performance:2':['Anúncio de pesquisa','Mesa Ipê com entrega imediata','Rascunho · Em revisão'],
  'social:0':['Segunda · Bastidores','Quarta · Horário disponível','Sexta · Lançamento da coleção'],
  'social:1':['Publicação · Instagram','Mesa Ipê em madeira natural.','Legenda em revisão'],
  'social:2':['Foto selecionada','Legenda ajustada','Aguardando seu parecer'],
  'site:0':['Casa Ipê · Mapa do site','Início · Sobre a loja · Contato','3 páginas em revisão'],
  'site:1':['Página de produto','Mesa Ipê para seis lugares','Madeira natural · 1,80 m'],
  'site:2':['Mesa Ipê · Ficha do produto','Largura cadastrada · 1,60 m','Medida correta · 1,80 m'],
  'site:3':['Conteúdo · Revisado','Formulário · Testado','Publicação · Aguardando autorização'],
  'onepage:0':['Casa Ipê · Ordem atual','Apresentação, clientes, produtos e contato','4 seções'],
  'onepage:1':['Menu no topo','Nossa história · Produtos · Contato','Destino do atalho · Fim da página'],
  'onepage:2':['Ana Ribeiro','E a montagem, como funciona?','Depoimentos de clientes'],
  'landing:0':['Campanha · Coleção Ipê','Bem-vindo à nossa loja.','Página de destino · Rascunho'],
  'landing:1':['Formulário de orçamento','10 campos para preencher','Nome, endereço, telefone, profissão e outros'],
  'landing:2':['Coleção Ipê · Pedido de orçamento','Canal · Anúncio de dezembro','Destino · Funil de vendas'],
  'seo:0':['Busca · Mesa de jantar em Fortaleza','Página encontrada · Produtos','Título sem indicação da cidade'],
  'seo:1':['Prévia de busca','Produtos | Casa Ipê','Móveis para a sua casa'],
  'seo:2':['Casa Ipê · Fortaleza','Horários de atendimento','Última revisão · Pendente'],
  'universidade:1':['Exercício da Aula 1','Por onde Ana pode pedir um orçamento?','Verifique a primeira tela do seu site.'],
  'universidade:2':['Trilha de marketing','Próximo passo do cliente','Atividade prática em aberto'],
  'growth:1':['Entrada · 36 contatos','Retornos pendentes · 8','Responsável · A definir'],
  'growth:2':['Ana Ribeiro · Mesa Ipê','Venda registrada no CRM','Primeiro contato · A identificar']
 };
 function example(item,done){
   const kind=item[5],v=examples[key+':'+idx]||sample[kind];
   if(!done)return v;
   if(kind==='pagina'||kind==='aula')return [v[0],item[4],'Prévia atualizada'];
   if(kind==='chat')return [v[0],v[1],'Atendimento atualizado'];
   if(kind==='origem'||kind==='fluxo'){
     const items=item[4].split(' → ');if(items.length>=3)return [items[0],items.slice(1,-1).join(' → '),items.at(-1)]
   }
   return [v[0],v[1],item[4]]
 }
 const sample={
   chat:['Ana Ribeiro','Vocês entregam no meu bairro?','Aguardando atendimento'],
   agenda:['Hoje · 09h30','Revisar proposta da loja','Amanhã · Horário livre'],
   fluxo:['Entrada','Análise da equipe','Próxima ação'],
   origem:['Primeiro contato','Campanha de dezembro','Pedido de orçamento'],
   pagina:['Casa Ipê','Móveis para reunir quem você ama.','Coleção de verão'],
   aula:['Marketing Digital na Prática','Estratégia e Resultados','Primeiro módulo'],
   grafico:['Semana 1','Semana 2','Semana 3']
 };
 function screen(item,done){
   const [title,,,act,out,kind]=item;
   let view='';
   if(kind==='kanban'){
     view=`<div class="fcBoard">${['Entrada','Negociação','Proposta'].map((t,n)=>`<div><small>${t}</small>${Number(done)===n?'<div class="fcLead"><b>Ana Ribeiro</b><span>Mesa Ipê</span><strong>R$ 2.400</strong><em>WhatsApp</em></div>':''}<div><b>${['Caio Lima','Laura Reis','Nina Melo'][n]}</b><span>${['Aparador','Poltrona','Estante'][n]}</span><strong>${['R$ 920','R$ 1.250','R$ 1.840'][n]}</strong></div></div>`).join('')}</div>`;
   }else{
     const [x,y,z]=example(item,done);
     if(kind==='grafico'){
       const stats=key==='crm'?[['Google',8],['Instagram',5],['Indicações',3]]:key==='seo'?[['Antes',120],['Depois',156]]:key==='growth'?[['Visitas',240],['Conversas',36],['Vendas',9]]:key==='social'?[['Bastidores',14],['Catálogo',8]]:key==='agents'?[['Consumo',80],['Limite',100]]:idx===1?[['Google',20],['Meta',12]]:[['Google',3],['Meta',4]];
       view='<div class="fcChart"><small>'+({crm:'Vendas por canal',performance:idx===1?'Contatos por canal · R$ 300 em cada':'Vendas por canal',social:'Conversas iniciadas',seo:'Cliques orgânicos',agents:'Consumo em porcentagem',growth:'Etapas da jornada'}[key]||title)+'</small>'+stats.map(([label,v])=>`<div><b>${label}</b><progress max="${Math.max(...stats.map(s=>s[1]))}" value="${v}"></progress><strong>${v}</strong></div>`).join('')+'</div>'
     }else if(kind==='chat')view=`<div class="fcChat"><b>${x}</b><p>${key==='crm'?'Gostei da mesa de seis lugares. Vocês entregam em Fortaleza?':y}</p><span>${z}</span></div>`;
     else if(kind==='pagina'||kind==='aula')view=`<div class="fcPage"><span>${x}</span><strong>${y}</strong><small>${z}</small>${kind==='aula'?'<progress aria-label="Progresso da aula" value="'+(done?1:0)+'" max="3"></progress>':''}</div>`;
     else view=`<div class="fcFlow">${[x,y,z].map((v,n)=>`<div>${i(kind==='agenda'?'calendar':n===2?'task':'check',19)} ${v}</div>`).join('')}</div>`;
   }
   return `<section class="fcScreen"><div class="fcLine"><h3>${title}</h3><small>Casa Ipê</small></div>${view}
    <div class="fcResult" role="status">${done?i('check',19)+'<b>'+out+'</b>'+b('try','Desfazer'):b('try',act+i('arrow',16),'fcTry')}</div></section>`;
 }
 function draw(){
   stop();const [name,desc,steps]=guias[key],item=steps[idx],intro=mode==='intro',final=mode==='end',guided=mode==='guide';
   const related=suggest(model).find(([,k])=>k===key);
   const text=intro?'Olá! Eu sou o Faísca. '+(related?.[2]||desc)+' Em menos de dois minutos, vou mostrar como isso funciona na Casa Ipê, uma empresa fictícia.':
      final?'Você explorou '+visited.size+' de '+steps.length+' recursos. '+desc+' Seus testes ficam só nesta demonstração.':item[1];
   const target=access(model,key);if(target[0]==='Acesso liberado')target[2]='';
   const cta=target[2]?target[1]:'Contratar agora';
   const side=steps.map(([title],j)=>b('step-'+j,`<span>${results.has(j)?'✓':j+1}</span>${title}`,'',j===idx?'aria-current="step"':'')).join('');
   const detail=mode==='free'?b('guide','Chamar o Faísca','fcDark'):`<div class="fcNarrator"><div>${face()}<strong>Faísca</strong></div><div class="fcAudio"></div></div><p class="fcScript" ${caption?'':'hidden'}>${e(text)}${guided?' <strong>'+e(item[2])+'</strong>':''}</p><span class="fcHint" role="status"></span>`;
   tour.innerHTML=`<div class="fcHeader"><div>${stepIcon(key)}<div><b id="fcName">Imagine ${e(name)}</b><small>Demonstração · Dados fictícios</small></div></div>
      <div>${b('plans',cta,'fcBuy')}${b('close',i('close'),'fcX','aria-label="Fechar demonstração"')}</div></div>
     <div class="fcScroll">
      ${intro||final?`<div class="fcWelcome">${face()}<span>Conheça com o Faísca</span><h2>${final?'O que faz sentido para sua empresa?':'Por dentro do '+e(name)}</h2>${detail}</div>`:
      `<div class="fcWorkspace"><div class="fcSteps" role="group" aria-label="Recursos do produto">${side}</div>${screen(item,results.has(idx))}</div><div class="fcGuide">${detail}</div>`}
     </div>
     <div class="fcFoot">${intro||final?b('free','Explorar livremente')+b('start',final?'Rever tour':'Iniciar tour'+i('arrow',16),'fcDark'):
        b('back','Voltar')+'<span>'+ (idx+1)+' de '+steps.length+'</span>'+(guided?b('free','Explorar'):'')+b('next',idx+1===steps.length?'Concluir':'Próximo'+i('arrow',15),'fcDark')}</div>`;
   controls();
   const focus=tour.querySelector('[data-tour="start"],[data-tour="next"]');
   focus?.focus({preventScroll:true});tour.querySelector('.fcScroll').scrollTop=0;
   const active=tour.querySelector('.fcSteps [aria-current]');
   if(active)active.parentElement.scrollLeft=active.offsetLeft-active.parentElement.offsetLeft-15;
   if(voiceOn&&mode!=='free')narrate()
 }
 function plans(){
   const target=access(model,key);if(target[0]==='Acesso liberado')target[2]='';
   if(target[2]){end();location.href=target[2];return}
   log('plans');stop();automatic=false;
   const can=data.account.canBuy!==false&&!['reader','viewer','operador','operator'].includes(data.account.role);
   const offer=data.catalog?.[key];
   const price=offer&&Object.values(offer.choices||{}).length;
   let next=can&&price?b('continue','Escolher plano e revisar','fcBuy'):can?a(data.sales+'/#solucoes','Ver soluções no Comercial','fcBuy'):'';
   const info=!can?'Peça ao responsável pela empresa para revisar os planos e fazer a contratação.':
    price?'Ao continuar, você sai da demonstração e abre as opções do pedido. Confira valores, vencimento e condições antes de assinar.':
    'Esta solução ainda não tem contratação direta no Portal Dev. Consulte a disponibilidade no Comercial.';
   tour.innerHTML=`<div class="fcHeader"><b id="fcName">Imagine ${e(guias[key][0])}</b>${b('close',i('close'),'fcX','aria-label="Fechar demonstração"')}</div>
   <div class="fcScroll"><div class="fcOffer"><span>Contratação · Ambiente de teste</span><h2>${price?'Opções para sua empresa':'Disponibilidade'}</h2><p>${info}</p>
   ${price?Object.values(offer.choices).map(([label,value])=>`<div class="fcLine"><b>${e(label)}</b><strong>${money(value)}${offer.type==='projeto'?' pelo projeto':key==='performance'?' de ativação':'/mês'}</strong></div>`).join('')+
   '<p>Mensalidades vigentes de '+money(model.current)+' · Dia '+e(model.day)+'. Projetos e ativações têm cobrança separada. A revisão detalha os valores adicionais e o primeiro pagamento.</p>':''}</div></div>
   <div class="fcFoot">${b('return','Voltar ao tour')}${next}</div>`;
   tour.querySelector('[data-tour="return"]').focus()
 }
 function runTour(ev){
   const button=ev.target.closest('[data-tour]');if(!button)return;
   ev.preventDefault();ev.stopPropagation();
   const cmd=button.dataset.tour;
   if(cmd==='close')return end();
   if(cmd==='start'){mode='guide';visited.clear();results.clear();log('start');return step(0)}
   if(cmd==='free'){automatic=false;mode='free';log('explore');return step(idx)}
   if(cmd==='guide'){mode='guide';log('start');return step(idx)}
   if(cmd==='return')return draw();
   if(cmd==='next')return step(idx+1);
   if(cmd==='back'){if(idx)return step(idx-1);mode='intro';automatic=false;return draw()}
   if(cmd.startsWith('step-'))return step(Number(cmd.slice(5)));
   if(cmd==='try'){
     if(results.has(idx))results.delete(idx);else{results.add(idx);log('interact',idx)}
     const area=tour.querySelector('.fcScreen');
     area.outerHTML=screen(guias[key][2][idx],results.has(idx));
     tour.querySelector('.fcSteps [aria-current] span').textContent=results.has(idx)?'✓':idx+1;
     tour.querySelector('[data-tour=try]').focus();return
   }
   if(cmd==='speak'){
     if(!utter){voiceOn=true;return narrate()}
     if(paused)window.speechSynthesis.resume();else window.speechSynthesis.pause();
     paused=!paused;return controls()
   }
   if(cmd==='auto'){automatic=!automatic;if(automatic){voiceOn=true;return narrate()}clearTimeout(timer);return controls()}
   if(cmd==='captions'){if(caption&&!voice()){tour.querySelector('.fcHint').textContent='Sem voz local, mantenho o texto visível.';return}caption=!caption;tour.querySelector('.fcScript').hidden=!caption;return controls()}
   if(cmd==='plans')return plans();
   if(cmd==='continue'){
     checkout={key,session};end();config(key);
     dlg.addEventListener('close',()=>{checkout=null},{once:true})
   }
 }
 document.addEventListener('click',ev=>{
   const t=ev.target.closest('[data-tour^="open-"]');if(!t||!model||tour||!portal||!data.account)return;
   key=t.dataset.tour.slice(5);if(!Object.hasOwn(guias,key))return;
   ev.preventDefault();close();origin=t;idx=0;visited=new Set();results=new Set();mode='intro';caption=true;voiceOn=false;
   session=crypto.randomUUID().replaceAll('-','');
   tour=document.createElement('dialog');tour.id='fcTour';tour.setAttribute('aria-labelledby','fcName');document.body.append(tour);
   tour.addEventListener('cancel',ev=>{ev.preventDefault();end()});
   tour.onclick=runTour;draw();tour.showModal();log('open')
 });
 window.addEventListener('pagehide',end);
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&tour){automatic=false;voiceOn=false;stop();controls()}});
 function search(m){
   return Object.keys(guias).filter(k=>!access(m,k)[2]).map(k=>b('open-'+k,stepIcon(k)+'<span><strong>'+e(guias[k][0])+'</strong><small>Conheça com o Faísca</small></span>'+i('right',18),'lineItem90')).join('')
 }
 function estimate(z){
   if(!reviewed||reviewed.account!==data.account||!Object.hasOwn(z.cart||{},reviewed.product)||!z.monthly)return '';
   const total=reviewed.current+z.monthly;
   return '<div class="line"><span>Mensalidades da empresa após a contratação<br><small>Atuais de '+money(reviewed.current)+' mais este pedido · Dia '+e(z.day)+'. Estimativa sem mídia, ativações, parcelas, valores variáveis ou serviços futuros.</small></span><strong>'+money(total)+'</strong></div>';
 }
 return {catalogo,end,search,estimate,open:()=>!!tour,added:k=>{if(checkout?.key!==k)return false;log('cart',-1,checkout);reviewed={account:data.account,current:model.current,product:k};checkout=null;return true}};
})();
