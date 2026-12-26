// Canais do Social. Public approval and account access are deliberately independent.
const names24={facebook:'Facebook',instagram:'Instagram',linkedin:'LinkedIn empresarial',google:'Perfil da Empresa no Google'};
const stages24={requested:'Pedido registrado',checking:'Em análise',correction:'Revisar dados'};
function icon24(net){
 const art={
 facebook:'<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#fff" d="M18 30V18h4l1-5h-5V9q0-2 2-2h3V3q-2-.4-4-.4Q13 2.6 13 9v4H9v5h4v12z"/></svg>',
 instagram:'<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="white" stroke-width="2.5"><rect x="4" y="4" width="24" height="24" rx="7"/><circle cx="16" cy="16" r="5.7"/></g><circle fill="#fff" cx="23.3" cy="8.8" r="1.6"/></svg>',
 linkedin:'<b>in</b>',
 google:'<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke-width="5.6"><path stroke="#4285f4" d="M16 16h12q0 7-5 10"/><path stroke="#34a853" d="M24 25a12 12 0 0 1-19-4"/><path stroke="#fbbc04" d="M5 21a12 12 0 0 1 0-10"/><path stroke="#ea4335" d="M5 11a12 12 0 0 1 19-4"/></g></svg>'
 };
 return '<span aria-hidden="true" class="symbol24 '+net+'">'+art[net]+'</span>';
}
function meta24(){
 const m=w.meta||{},time=Date.now()/1000;
 const pages=m.pages||[],chosen=pages.find(p=>p.id===w.target);
 const until=chosen?.aux?Math.min(m.exp,m.extraExp||0):m.exp;
 const valid=m.exp>time,linked=!!chosen&&until>time;
 return {m,pages,chosen,valid,linked,until,soon:linked&&until-time<3*86400,
   lock:w.posts.some(p=>['Em aprovação','Agendado'].includes(p.portalState||p.status))};
}
const stamp24=v=>v?stamp(v):'Ainda não realizada';
const label24=(text,tone='')=>'<span class="status24 '+tone+'"><i aria-hidden="true"></i>'+E(text)+'</span>';
const details24=rows=>'<dl class="facts24">'+rows.map(([k,v])=>'<div><dt>'+E(k)+'</dt><dd>'+E(v)+'</dd></div>').join('')+'</dl>';
const card24=(key,status,desc,body,actions,foot)=>`<section class="tile24"><div class="heading24">${icon24(key)}<div><h3>${names24[key]}</h3>${status}</div></div><p>${E(desc)}</p>${body}<div class="actions24">${actions}</div><small>${E(foot)}</small></section>`;
function metaCard24(net,x){
 const ig=net==='instagram',p=x.chosen,linked=x.linked&&(!ig||p.ig);
 const flag=linked?label24('Conectado para leitura','ok'):label24(x.m.exp&&!x.valid?'Acesso expirado':x.valid&&!p?'Escolher página':x.linked&&ig?'Sem perfil vinculado':p?'Verificar acesso':'Não conectado','wait');
 const description=ig?'O perfil profissional acompanha a página do Facebook escolhida na Meta.':'A página da empresa é a referência para ler publicações, comentários e interações.';
 const facts=p?details24([['Página',p.name],[ig?'ID do Instagram':'ID do Facebook',ig?p.ig||'Não informado':p.id],['Última leitura',ig&&!p.ig?'Indisponível':stamp24(w.syncTime)]]):
  '<div class="help24">'+(x.valid?'Escolha a página que representa esta marca.':'Autorize o Imagine Marketing e escolha a página da empresa.')+'</div>';
 let action=linked?btn('results24',icon('report')+' Ver resultados',net):'';
 if(!admin&&!linked){
  if(x.valid)action+=btn('pages24',x.linked?'Conferir vínculo':'Escolher página');
  else if(x.m.exp)action+=btn('drop','Revisar desconexão');
  else action+=btn('connectMeta24','Conectar pela Meta','','main');
 }
 return card24(net,flag,description,facts,action+btn('help24','Como funciona',net,'text24'),'Conexão compartilhada pela Meta · somente leitura');
}
function providerCard24(net){
 const s=w.channels24?.[net]||{},google=net==='google',r=s.request,b=s.bound;
 const linked=s.linked&&b&&b.exp>Date.now()/1000;
 const status=linked?label24('Acesso verificado','ok'):s.choices?label24('Escolher destino','wait'):
 b?label24(s.ready?'Reconexão necessária':'Acesso suspenso','wait'):s.ready?label24('Pronto para conectar','wait'):r?label24(stages24[r.stage],'wait'):label24('Aguardando liberação');
 const desc=google?'Mostre novidades da sua unidade para quem encontra a empresa na Busca e no Maps.':'Apresente a experiência da empresa, projetos e novidades ao público profissional.';
 const body=b?details24([[google?'Unidade':'Página',b.name],['Identificador',b.key],['Acesso até',stamp24(b.exp)],['Verificado em',stamp24(b.verified)]]):
 r?details24([[google?'Unidade':'Página',r.name+(r.place?' · '+r.place:'')],['Atualizado em',stamp24(r.at)],['Próximo passo',s.ready?'Autorizar acesso':r.note||(admin?'Conferir o destino solicitado':'Aguardar a análise da Imagine')]]):
 '<div class="help24"><b>'+ (google?'Unidade da empresa':'Página de organização')+'</b><span>'+(s.ready?'A conta responsável precisa autorizar o vínculo.':google?'Informe o nome e a cidade da unidade. Acesso ao Google Ads é separado.':'Use a página empresarial. Perfis pessoais ficam fora desta integração.')+'</span></div>';
 let buttons='';
 if(!admin){
  if(s.choices)buttons+=btn('choose24','Escolher destino',net,'main');
  else if(s.ready)buttons+=linked?btn('check24','Verificar acesso',net):btn('begin24',(b?'Reconectar':'Conectar')+(google?' Google':' LinkedIn'),net,'main');
  else if(!b&&(!r||r.stage==='correction'))buttons+=btn('request24',r?'Corrigir pedido':'Solicitar ativação',net);
  if(b||s.choices)buttons+=btn('unlink24','Desconectar',net,'text24');
  if(r&&!b&&!s.choices)buttons+=btn('withdraw24','Retirar pedido',net,'text24');
 }else if(can('aprovar')&&r&&!s.ready)buttons+=btn('triage24','Analisar pedido',net);
 return card24(net,status,desc,body,buttons+btn('help24','Como funciona',net,'text24'),
 linked?'Destino selecionado · publicação desativada no Dev':s.ready?'A conexão não aprova conteúdos.':'Disponibilidade conforme o plano e a liberação técnica.');
}
function pagePicker24(x){
 const {m,pages,valid,chosen,lock}=x;
 if(!m.exp)return '';
 return '<section class="picker24" id="pages24"><div class="split"><h2>Páginas disponíveis na Meta</h2>'+label24(pages.length===1?'1 página':pages.length+' páginas')+'</div>'+
 '<p>Se os nomes forem iguais, compare o ID da página e confira se o Instagram está associado.</p>'+
 (lock?note('A troca de página está pausada porque há peças em aprovação ou agendadas no Portal. A leitura continua disponível enquanto houver acesso.'):'')+
 (pages.length?pages.slice().sort((p,q)=>Number(q.id===w.target)-Number(p.id===w.target)).map(p=>{
  const current=p.id===w.target,available=valid&&(!p.aux||m.extraExp>Date.now()/1000);
  return '<div class="dest24 '+(current?'current24':'')+'">'+icon24('facebook')+'<div><b>'+E(p.name)+'</b><small>ID '+E(p.id)+'</small></div><div class="ig24">'+icon24('instagram')+'<span>'+(p.ig?'Vinculado<small>ID '+E(p.ig)+'</small>':'Sem Instagram vinculado')+'</span></div><div class="tail24">'+
   (current?label24('Página selecionada','ok'):!available?label24('Acesso expirado','wait'):admin?'':lock?label24('Troca pausada'):btn('target','Selecionar página',p.id))+'</div></div>';
 }).join(''):'<p>A Meta ainda não devolveu páginas disponíveis.</p>')+
 '<div class="actions24">'+(!admin&&valid&&!m.extraExp?btn('expand','Conferir outros ativos'):'')+(!admin?btn('drop','Desconectar Meta','','warn24'):'')+'</div></section>';
}
function network(){
 const x=meta24(),ready=x.linked;
 const extra=Object.values(w.channels24||{}).filter(s=>s.linked&&s.bound?.exp>Date.now()/1000).length;
 const count=(ready?1+Number(!!x.chosen.ig):0)+extra;
 let heading=ready?'Sua página está selecionada':x.valid?'Escolha a página da marca':'Comece pela conexão com a Meta';
 let tip=ready?'Consulte os resultados ou atualize a leitura para buscar novas publicações e interações.':x.valid?'A escolha da página também define qual Instagram profissional será consultado.':'Entre pela conta que administra a página da sua empresa.';
 if(ready&&x.soon){heading='Revise o acesso à Meta';tip='O acesso vence em breve. Depois do vencimento, autorize a Meta novamente para continuar consultando os dados.'}
 if(x.valid&&x.chosen&&!ready){heading='Confira o acesso à página';tip='A autorização desta página venceu. Verifique as páginas disponíveis antes de fazer uma nova leitura.'}
 if(ready&&!x.chosen.ig){heading='Falta vincular o Instagram';tip='Confira se outra página já está associada ao perfil profissional correto.'}
 if(x.m.exp&&!x.valid){heading='O acesso à Meta expirou';tip='Revise a conexão anterior para autorizar novamente as leituras.'}
 const pending=Object.keys(w.channels24||{}).filter(n=>w.channels24[n].request&&!w.channels24[n].ready);
 const needs=pending.find(n=>w.channels24[n].request.stage===(admin?'requested':'correction'));
 if(needs){
  heading=admin?'Há um pedido de ativação':'Confira os dados do pedido';
  tip=names24[needs]+(admin?' · Confira se o destino pertence à marca e registre a orientação para o cliente.':' · A equipe pediu uma correção. Veja a orientação e atualize os dados para continuar.');
 }
 const next=needs?btn(admin?'triage24':'request24',admin?'Analisar pedido':'Corrigir pedido',needs,'main'):admin?'':ready?btn('sync','Atualizar leitura da Meta','','main'):x.valid?btn('pages24','Ver páginas','','main'):x.m.exp?btn('drop','Revisar conexão','','main'):btn('connectMeta24','Conectar pela Meta','','main');
 return `<div class="net24"><section class="top24"><div class="guide24"><span class="face24" aria-hidden="true"></span><div><small>ORIENTAÇÃO DO FAÍSCA</small><h2>${heading}</h2><p>${E(tip)}</p></div></div>
 <div class="metrics24"><div><b>${count} de 4</b><small>Canais com acesso</small></div><div><b>${x.until?stamp24(x.until):'Sem acesso ativo'}</b><small>Validade na Meta · Brasília</small></div></div>
 <div class="actions24">${next}${btn('help24','Entender acessos','meta','text24')}</div></section>
 ${(w.notices||[]).map(note).join('')}
 <div class="bar24"><h2>Canais da marca</h2><small>Horários de Brasília · Homologação</small></div>
 <div class="tiles24">${metaCard24('facebook',x)}${metaCard24('instagram',x)}${providerCard24('linkedin')}${providerCard24('google')}</div>
 ${pagePicker24(x)}
 <details class="rules24"><summary>O que acontece depois de conectar uma conta?</summary><ol>
 <li><b>Escolha o destino.</b> Confira a empresa e a página ou unidade que deseja acompanhar.</li>
 <li><b>Revise cada versão.</b> Arte, legenda, canal e data precisam do seu aceite. Uma aprovação em uma rede não vale para as demais.</li>
 <li><b>Acompanhe a entrega.</b> Em Relatórios, confira o resultado de cada rede. Uma simulação ou um agendamento não comprova publicação.</li></ol>
 <p>Este ambiente não publica, não responde comentários, não solicita mensagens privadas nem altera seus perfis.</p>${link('#trail','Ver trilha do serviço '+icon('arrow'))}</details></div>`;
}
function help24(net){
 const meta=['facebook','instagram','meta'].includes(net),google=net==='google';
 const guidance=meta?[
  ['Use o Imagine Marketing','Autorize a leitura com uma conta que gerencie a página da empresa. O Instagram profissional precisa estar associado à página selecionada.'],
  ['Confira a página e o ID','O Social consulta posts, interações e comentários somente dos ativos selecionados. Atualizar a página do Portal não faz nova leitura na Meta.'],
  ['Acompanhe a validade','O acesso fica protegido por até sete dias. Desconectar interrompe as leituras locais. Para revogar as permissões na plataforma, revise o aplicativo no Facebook.']]:[
  ['Confira o plano','Registre o destino desejado para avaliação da Imagine. O pedido não gera cobrança, não altera seu plano e não libera publicação.'],
  ['Autorize a conta correta',google?'Use uma conta com acesso à unidade. A permissão business.manage é ampla e pode permitir gerenciar outros perfis. O Social restringe a operação à unidade autorizada.':'Use a conta que administra a página da organização. O LinkedIn solicitará permissões de administração e de publicação empresarial. O Social verifica a página e suas permissões, sem publicar.'],
  ['Escolha o destino',google?'Confira a cidade e o identificador da unidade no Google. Acesso ao Google Ads não substitui o Perfil da Empresa.':'Confira o nome e o identificador da página empresarial. O perfil pessoal não é um destino.']
 ];
 return '<ol class="guideList24">'+guidance.map(([h,d])=>'<li><b>'+h+'</b><p>'+d+'</p></li>').join('')+'</ol><p>As autorizações acontecem na plataforma oficial. Nunca informe sua senha ou código ao Faísca. A publicação permanece desativada no Dev.</p>';
}
function results24(id){
 const name=names24[id],period=today.slice(0,7);
 const entries=Object.values(w.valor?.agenda||{}).filter(r=>r.target===w.target&&r.network===name&&(r.published||r.at||'').startsWith(period));
 const live=entries.filter(r=>r.state==='live'&&r.published).sort((a,b)=>b.published.localeCompare(a.published)||b.at.localeCompare(a.at));
 const scheduled=entries.filter(r=>r.state==='planned'&&r.at>now()).length;
 const check=entries.length-live.length-scheduled;
 const summary=details24([['Publicações confirmadas',live.length],['Agendadas',scheduled],['A conferir ou com falha',check]]);
 const links=list(live.slice(0,5),r=>item(r.title,date(r.published)+' · v'+r.version,external21(r)||tag('Sem link')),'Ainda não há publicações confirmadas para esta página no mês.');
 return modal(name+' · '+month21(period),'<div class="net24">'+summary+'<h3 class="recent24">Últimas publicações confirmadas</h3>'+links+
 '<p>Somente os registros desta página entram no resumo. O relatório mensal também mostra os demais canais da marca.</p><div class="actions24">'+btn('seeReport24','Abrir relatório mensal',id,'main')+'</div></div>');
}
function manage24(op,id){
 if(op==='results24'&&['facebook','instagram'].includes(id))return results24(id);
 if(op==='seeReport24'&&['facebook','instagram'].includes(id)){
  month=today.slice(0,7);pick21=names24[id];status21='Todas';term21='';dlg.close();return go('report');
 }
 const s=w.channels24?.[id]||{},name=names24[id]||'Meta',google=id==='google';
 if(op==='pages24'){
  const el=$('#pages24');if(el){el.tabIndex=-1;el.focus({preventScroll:true});el.scrollIntoView({block:'start'})}return;
 }
 if(op==='help24')return modal(name+' · Como funciona',help24(id)+link('#chat','Atendimento '+icon('arrow')));
 if(op==='connectMeta24'&&!admin)return modal('Conectar pela Meta',help24('meta')+btn('begin','Continuar no Facebook','','main'));
 if(!['linkedin','google'].includes(id))return;
 if(op==='triage24'&&can('aprovar')&&s.request){
  const r=s.request;
  return modal('Avaliar pedido · '+name,form(op,'<p>'+E(r.name)+' '+E(r.place)+'</p>'+
   select('stage','Próximo passo',[['checking','Em análise'],['correction','Solicitar correção']].filter(x=>x[0]!==r.stage))+
   field('note','Orientação visível ao cliente','','area',240)+note('O acompanhamento não habilita o canal nem altera o contrato.'),'Atualizar pedido',id));
 }
 if(admin)return;
 if(op==='request24')return modal((s.request?'Corrigir pedido':'Solicitar ativação')+' · '+name,form(op,
  (s.request?.note?note(s.request.note):'')+
  '<p>Identifique a '+(google?'unidade que representa a marca no Google.':'página da empresa no LinkedIn.')+' O pedido ficará disponível à equipe no Social.</p>'+
  field('destination',google?'Nome da unidade':'Nome da página empresarial',s.request?.name||w.brand.name||'','text',110)+
  (google?field('location','Cidade e estado',s.request?.place||'','text',100):'')+
  '<small>Informe somente os nomes. Não inclua links, credenciais ou informações privadas.</small>'+
  check('confirm','yes','Quero solicitar uma avaliação, sem contratação ou cobrança.')+note('A conexão exige confirmação do plano, liberação da plataforma e sua autorização. Nenhum perfil será alterado.'),'Registrar pedido',id));
 if(op==='withdraw24')return modal('Retirar pedido · '+name,form(op,check('confirm','yes','Retirar esta solicitação do painel. O contrato e os demais canais serão preservados.'),'Retirar pedido',id));
 if(op==='begin24')return modal(name+' · Autorizar acesso',form(op,help24(id)+check('confirm','yes','Tenho autorização para representar a marca e quero continuar na plataforma oficial.'),'Continuar no '+(google?'Google':'LinkedIn'),id));
 if(op==='choose24'&&s.choices)return modal('Escolher destino · '+name,form(op,
  (s.bound?note('Ao confirmar, o Social substituirá o acesso anterior somente para o mesmo destino. Para mudar de destino, desconecte o anterior primeiro.'):'')+'<p>Marque um destino de '+E(w.brand.name)+'. A lista é válida até '+stamp24(s.limit)+'.</p>'+
  select('destination',google?'Unidade':'Página',[['','Escolha uma opção'],...s.choices.map(t=>[t.key,[t.name,t.place,'ID '+t.key].filter(Boolean).join(' · ')])])+
  check('confirm','yes','Conferi a marca e o destino. Autorizo somente este vínculo, sem publicar conteúdos.'),'Verificar e vincular',id));
 if(op==='unlink24')return modal('Desconectar · '+name,form(op,check('confirm','yes','Remover a autorização local deste canal. A revogação externa deve ser feita na plataforma.'),'Desconectar no Social',id));
}
async function return24(q){
 const id=q.get('canal24'),state=q.get('state')||'';
 if(!['linkedin','google'].includes(id)||!state.startsWith('s24-'+id+'-')||q.getAll('state').length!==1||q.getAll('canal24').length!==1)throw Error('Retorno inválido. Inicie a conexão no canal correto.');
 await api('callback24',{id,state,code:q.get('code')||'',cancelled:q.has('error')||q.getAll('code').length!==1});
 finish('Confira os destinos autorizados.','nets');manage24('choose24',id);
}
