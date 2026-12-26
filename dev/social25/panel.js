;function imagineInbox(parent,api,valid,toMeta,demo=false){
 if(!parent || parent.querySelector('im-central'))return;
 const host=document.createElement('im-central'),root=host.attachShadow({mode:'open'});
 parent.prepend(host);
 const style=document.createElement('style');style.nonce=document.querySelector('style[nonce]')?.nonce||'';
 style.textContent=@@CSS@@;root.append(style);
 const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const paths={
  bell:'M5 10a7 7 0 0 1 14 0v4l2 3H3l2-3z M10 20q2 3 4 0',
  urgent:'M12 3 2 21h20z M12 10v4m0 3v.2',doing:'M12 2a10 10 0 1 1-10 10 M12 7v5l3 2 M3 8h.1M5 5h.1M8 3h.1',
  done:'M21 11v1a9 9 0 1 1-5-8 M9 11l3 3 9-10',open:'M3 13l3-9h12l3 9v7H3z M3 13h6l1 3h4l1-3h6',
  refresh:'M20 10a8 8 0 1 0-1 7M20 4v6h-6',close:'M5 5l14 14M19 5 5 19',
  search:'M15 15l6 6 M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0',plus:'M5 12h14M12 5v14',
  arrow:'M4 12h16m-6-6 6 6-6 6',pulse:'M2 12h5l3-8 4 16 3-8h5',
  info:'M12 21a9 9 0 1 1 0-18 9 9 0 1 1 0 18M12 11v5m0-9v.2',back:'M20 12H4l6-6M4 12l6 6'
 };
 const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[k]+'"/></svg>';
 const nowDate=(t)=>new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Sao_Paulo'}).format(t*1000);
 const fmt=(t,day=false)=>!t?'Sem registro':new Date(t*1000).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo',day:'2-digit',month:'short',year:'numeric',...(day?{}:{hour:'2-digit',minute:'2-digit'})});
 const statuses={open:'A tratar',doing:'Em andamento',done:'Concluído',info:'Informativo'};
 const origins={email:'E-mail a confirmar',manual:'Registro interno',local:'Cadastro do Social',team:'Equipe da Imagine',hook:'Evento da Meta'};
 const labels={review:'Consulte a análise no portal do desenvolvedor. Registre o resultado somente depois de confirmar a decisão.',docs:'Confira a solicitação no portal oficial antes de encaminhar documentos. Não use links recebidos por e-mail.',change:'Confira a data de vigência e quais integrações precisam de ajuste. Teste a mudança no Dev.',support:'Abra o chamado no suporte oficial. Confira a resposta e se ainda falta alguma ação.',account:'Revise o acesso no painel oficial da plataforma. Confirme com o titular antes de fazer alterações.',notice:'Leia o comunicado na fonte oficial e verifique se há alguma ação para a Imagine.'};
 const social={
   requested:['Conexão solicitada','Confira o destino e a disponibilidade do canal no Social antes de liberar a conexão.'],
   correction:['Pedido de conexão em ajuste','Verifique qual informação precisa ser corrigida no cadastro da marca.'],
   checking:['Conexão em análise','Confira o andamento da homologação no Social.'],
   soon:['Autorização perto de vencer','Oriente o titular a revisar a conexão em Redes sociais no Portal.'],
   invalid:['Vínculo precisa de conferência','Confira os dados do canal e a necessidade de reconexão no Social.'],
   expired:['Autorização vencida','Confira a conexão em Redes sociais no Portal. Só o titular deve autorizar uma renovação.']
 };
 const history={manual:'Acompanhamento criado',email:'Aviso identificado na pasta dedicada',take:'Acompanhamento assumido',finish:'Acompanhamento concluído',reopen:'Acompanhamento reaberto',TAKE:'A equipe assumiu',FINISH:'A equipe concluiu',HELP:'Pedido de ajuda'};
 const health={ok:'Consulta realizada',local:'Leitura local',partial:'Consulta parcial',error:'Falha na consulta',manual:'Manual',off:'Sem configuração',stale:'Consulta em atraso'};
 const sourcesWarn=['partial','error','stale','off'];
 const origin=r=>r.origin==='wa'?(r.source==='local'?'Cadastro do WhatsApp':origins[r.source]||'Central do WhatsApp'):origins[r.origin];
 const waKinds={account_alerts:'Aviso da conta',account_update:'Situação da conta',account_review_update:'Análise da conta',security:'Segurança do número',business_capability_update:'Limites da empresa',phone_number_quality_update:'Capacidade de envio',support:'Chamado da Meta',review:'Análise do aplicativo',unmapped:'Vínculo a conferir',channel:'Conexão do WhatsApp'};
 const waStates={EXPIRED:'autorização vencida',REJECTED:'recusado',SOON:'autorização perto de vencer',LOW:'qualidade baixa',APPROVED:'aprovado',REVIEWING:'em análise',PAUSED:'pausado',DISABLED:'desativado',LOCAL_OK:'cadastro regular',ACCOUNT_RESTRICTION:'restrição na conta',RETURN:'resposta recebida',TEST_OK:'teste confirmado',STOPPED:'canal pausado',MISSING:'conexão incompleta'};
 function title(r){
   if(r.origin==='local')return social[r.kind]?.[0]||'Verificar conexão';
   if(r.origin==='wa')return (waKinds[r.kind]||(r.kind.includes('template')?'Modelo de mensagem':'Atualização da Meta'))+(waStates[r.state]?' · '+waStates[r.state]:'');
   return data.kinds[r.kind]||'Conferir aviso';
 }
 function hint(r){return r.origin==='local'?social[r.kind]?.[1]:r.origin==='wa'?'Abra o sino do WhatsApp e confira o aviso e seu histórico. A equipe assume ou conclui o acompanhamento na fila original.':labels[r.kind]}
 const urgent=r=>r.level==='red'&&['open','doing'].includes(r.status);
 const fold=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
 const tag=(text,cls='')=>'<span class="tag '+cls+'">'+E(text)+'</span>';
 const btn=(text,cmd,cls='',ic='')=>'<button type="button" class="'+cls+'" data-cmd="'+cmd+'">'+(ic?icon(ic):'')+E(text)+'</button>';
 const options=(pairs,sel='')=>pairs.map(([v,k])=>'<option value="'+E(v)+'" '+(sel===v?'selected':'')+'>'+E(k)+'</option>').join('');
 const logo=p=>'<span class="logo '+({LinkedIn:'li',Meta:'meta',Google:'gg',Microsoft:'ms'}[p]||'')+'">'+({LinkedIn:'in',Meta:'∞',Google:'G',Microsoft:'⊞'}[p]||E(p.slice(0,1)))+'</span>';
 const choose=(name,label,pairs,sel)=>'<label><span>'+label+'</span><select name="'+name+'">'+options(pairs,sel)+'</select></label>';
 const wrap=document.createElement('div');root.append(wrap);
 wrap.innerHTML=demo?'<div class="brand"><strong>imagine<b>.</b> <small>ADMIN</small></strong><span>Demonstração · dados fictícios</span></div><main></main>':'<button class="launch" type="button" data-cmd="launch">'+icon('bell')+'Central de avisos</button><dialog aria-label="Central de avisos"><main></main></dialog>';
 const $=q=>root.querySelector(q),dialog=$('dialog'),main=$('main');
 let data,section='queue',filter='all',project='',provider='',search='',id=null,busy=false,mobile=false,seq=0;
 function badge(x){
  if(demo||!valid()||!host.isConnected)return;
  const todo=x.rows.filter(r=>['open','doing'].includes(r.status)).length;
  const warning=x.sources.some(s=>sourcesWarn.includes(s.state));
  const badge=$('.launch');
  badge.innerHTML=icon('bell')+'Central de avisos'+(todo?tag(todo,x.rows.some(urgent)?'red':'amber'):warning?icon('info'):'');
  badge.title=todo+' pendências na última consulta'+(warning?' · confira as fontes':'');
 }
 const visible=()=>host.isConnected&&valid()&&(demo||dialog.open);
 function close(){seq++;busy=false;data=null;main.replaceChildren();if(dialog.open)dialog.close()}
 dialog?.addEventListener('close',()=>{if(!dialog.open)close()});
 function reset(){filter='all';project=provider=search='';id=null;mobile=false}
 async function load(payload={action:'list'}){
  if(busy||!visible())return;
  busy=true;
  const run=++seq;
  main.innerHTML='<p class="loading" role="status">'+(payload.action==='list'?'Consultando as fontes…':'Registrando acompanhamento…')+'</p>';
  try{
   if(payload.action!=='list'){
     const result=await api(payload);
     if(!visible()||run!==seq)return;
     reset();id=result.saved;mobile=true;section='queue';
   }
   const next=await api({action:'list'});
   if(!visible()||run!==seq)return;
   data=next;badge(next);render();
  }catch(ex){
   if(run===seq&&visible())main.innerHTML='<div class="loading" role="alert">Não foi possível confirmar a operação. Atualize a lista para conferir os registros. '+btn('Atualizar','refresh')+(demo?'':btn('Fechar','close'))+'</div>';
  }finally{if(run===seq)busy=false}
 }
 function render(){
   const warnings=data.sources.filter(x=>sourcesWarn.includes(x.state)).length;
   main.innerHTML='<div class="top"><div><h1>Central de avisos</h1><p>Projetos e contas de clientes · '+E(fmt(data.now))+' · Brasília</p></div><div class="tools">'+btn('Atualizar','refresh','','refresh')+(data.writable.length?btn('Acompanhar prazo','new','primary','plus'):'')+(demo?'':'<button type="button" aria-label="Fechar" data-cmd="close">'+icon('close')+'</button>')+'</div></div>'+
    '<nav>'+btn('Avisos','queue',section==='queue'?'active':'','open')+btn('Fontes e cobertura','sources',section==='sources'?'active':'','pulse')+(warnings?tag(warnings+' a conferir','amber'):'')+'</nav><section id="content"></section>';
   if(section==='sources')return coverage();
   if(section==='new')return create();
   $('#content').innerHTML='<div class="summary"></div><div class="filters"><label class="search"><span>Buscar</span><div>'+icon('search')+'<input placeholder="Cliente, projeto ou assunto" type="search" value="'+E(search)+'"></div></label>'+
      choose('project','Projeto',[['','Todos'],...Object.entries(data.projects)],project)+choose('provider','Plataforma',[['','Todas'],...data.providers.map(x=>[x,x])],provider)+btn('Limpar','reset','flat')+'</div><div class="split"><div class="list"></div><div class="detail"></div></div>';
   if(warnings)$('#content').insertAdjacentHTML('beforeend','<footer>'+icon('info')+'Os totais incluem só os registros consultados. '+btn('Ver cobertura','sources','flat')+'</footer>');
   draw();
 }
 function draw(){
   const matching=data.rows.filter(r=>(!project||project===r.project)&&(!provider||provider===r.provider)&&fold([r.company,r.provider,data.projects[r.project],title(r),origin(r)].join(' ')).includes(fold(search.trim())));
   const groups={all:'Todos',urgent:'Urgentes',open:'A tratar',doing:'Em andamento',done:'Concluídos'};
   const matches=(r,key)=>key==='all'||(key==='urgent'?urgent(r):r.status===key);
   $('.summary').innerHTML=Object.entries(groups).map(([k,v])=>'<button data-cmd="filter" data-key="'+k+'" aria-pressed="'+(filter===k)+'" class="score '+k+'">'+icon(k==='all'?'bell':k)+'<span>'+v+'</span><strong>'+matching.filter(r=>matches(r,k)).length+'</strong></button>').join('');
   const rank=r=>urgent(r)?0:({open:1,doing:2,info:3,done:4}[r.status]);
   const list=matching.filter(r=>matches(r,filter)).sort((a,b)=>rank(a)-rank(b)||(a.due||1e12)-(b.due||1e12)||b.at-a.at);
   const current=list.find(r=>r.ref===id)||list[0];id=current?.ref;
   $('.split').className='split'+(current&&mobile?' reading':'')+(!current?' empty':'');
   $('.list').innerHTML='<div class="count"><b aria-live="polite">'+list.length+(list.length===1?' aviso':' avisos')+'</b><span>Prioridade e prazo</span></div>'+
     (list.map(r=>'<button class="item" aria-pressed="'+(r===current)+'" data-cmd="row" data-ref="'+E(r.ref)+'">'+logo(r.provider)+'<span class="itembody"><span class="line"><b>'+E(r.provider)+'</b>'+tag(urgent(r)?'Urgente':statuses[r.status],urgent(r)?'red':r.status)+'</span><strong>'+E(title(r))+'</strong><small>'+E(data.projects[r.project])+' · '+E(r.company)+'</small><small>'+E(origin(r))+(r.due?' · '+E(fmt(r.due,true)):'')+'</small></span></button>').join('')||'<p class="loading">Nenhum aviso neste filtro. '+btn('Ver todos','reset')+'</p>');
   $('.detail').innerHTML=current?detail(current):'';
 }
 function detail(r){
   let action='';
   if(r.edit){
     if(r.status==='open')action=btn('Assumir acompanhamento','take','primary');
     if(r.status==='doing'&&r.mine)action=btn('Concluir acompanhamento','finish','primary','done');
     if(r.status==='done')action=btn('Reabrir','reopen');
   }else if(r.origin==='wa'&&!demo)action=btn('Abrir avisos do WhatsApp','meta','primary','arrow');
   const meta=[['Projeto',data.projects[r.project]],['Conta de referência',r.company],['Origem',origin(r)],['Situação',statuses[r.status]]];
   if(r.at)meta.push([r.origin==='email'?'Identificado em':'Último registro',fmt(r.at)]);
   if(r.due)meta.push([r.origin==='local'?'Validade local':r.due<data.now?'Prazo interno vencido':'Prazo interno',fmt(r.due,r.origin!=='local')]);
   if(r.status==='doing')meta.push(['Responsável',r.mine?'Você':r.origin==='local'?'Equipe do Social':'Equipe responsável']);
   return btn('Voltar à lista','back','back','back')+'<div class="line"><span class="identity">'+logo(r.provider)+E(r.provider)+'</span>'+tag(urgent(r)?'Urgente':statuses[r.status],urgent(r)?'red':r.status)+'</div><h2>'+E(title(r))+'</h2>'+
     (r.origin==='email'?'<p class="caution">Este sinal veio do cabeçalho de um e-mail. A decisão do provedor ainda precisa ser confirmada.</p>':'')+
     '<dl>'+meta.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+E(v)+'</dd></div>').join('')+'</dl><aside>'+icon('arrow')+'<div><b>Próximo passo</b><p>'+E(r.status==='done'?'A equipe encerrou este acompanhamento interno. Verifique o resultado no provedor se precisar de confirmação.':hint(r))+'</p></div></aside>'+
     (action?'<div class="actions">'+action+'</div>':'')+(r.edit?'<small>O registro é interno. Nenhuma mensagem será enviada.</small>':'')+
     (r.history.length?'<h3>Histórico</h3><ul>'+r.history.map(([t,k])=>'<li>'+E(history[k]||waStates[k]||'Atualização no WhatsApp')+'<small>'+E(fmt(t))+'</small></li>').join('')+'</ul>':'');
 }
 function coverage(){
  $('#content').innerHTML='<h2>O que está sendo acompanhado</h2><p>A data indica a última consulta bem-sucedida. Uma consulta local não confirma que a plataforma enviou todos os avisos.</p><div class="sources">'+
   data.sources.map(x=>'<article><div><h3>'+E(x.name)+'</h3><p>'+E(x.text)+'</p><small>'+E(x.project?data.projects[x.project]+' · ':'')+E(x.at?fmt(x.at):'Sem consulta confirmada')+'</small></div>'+tag(health[x.state],sourcesWarn.includes(x.state)?'amber':x.state==='ok'?'done':'')+'</article>').join('')+
   '</div><h3>Cobertura por projeto</h3><div class="map">'+Object.entries(data.projects).map(([p,v])=>'<div><b>'+E(v)+'</b><p>'+E(data.sources.filter(x=>x.project===p).map(x=>x.name+' ('+health[x.state]+')').join(' · ')||'Sem coletor específico')+'</p></div>').join('')+'</div>';
 }
 function create(){
   $('#content').innerHTML='<form><h2>Acompanhar um prazo</h2><p>Defina quando a equipe deve conferir uma resposta ou atualização. Esse prazo é interno e não altera o prazo do provedor.</p>'+
    choose('project','Projeto',data.writable.map(p=>[p,data.projects[p]]),project||'social')+choose('provider','Plataforma',data.providers.map(p=>[p,p]),provider)+choose('kind','O que acompanhar',Object.entries(data.kinds))+'<label><span>Conferir até o fim do dia · Brasília</span><input type="date" name="day" required min="'+nowDate(data.now)+'" max="'+nowDate(data.now+730*86400)+'"></label><small>Registros iguais no mesmo dia aparecem uma única vez.</small><div class="tools"><button type="submit" class="primary">Salvar prazo</button>'+btn('Cancelar','queue')+'</div></form>';
   $('form').onsubmit=e=>{e.preventDefault();load({action:'create',...Object.fromEntries(new FormData(e.target))})};
 }
 wrap.addEventListener('input',e=>{
   if(section!=='queue'||!e.target.closest('.filters'))return;
   search=$('.filters input').value;project=$('[name=project]').value;provider=$('[name=provider]').value;mobile=false;id=null;draw();
 });
 wrap.addEventListener('click',e=>{
   const b=e.target.closest('[data-cmd]');if(!b||!host.isConnected)return;
   const {cmd,key,ref}=b.dataset;
   if(cmd==='close')return close();
   if(!valid()||busy)return;
   if(cmd==='launch'){reset();section='queue';dialog.showModal();return load()}
   if(cmd==='refresh')return load();
   if(['queue','sources','new'].includes(cmd)){section=cmd;mobile=false;render();return}
   if(cmd==='reset'){reset();render();return}
   if(cmd==='filter'){filter=key;mobile=false;id=null;draw();return}
   if(cmd==='back'){mobile=false;draw();$('.item[aria-pressed=true]')?.focus();return}
   if(cmd==='row'){id=ref;mobile=true;draw();$('.detail').scrollTop=0;$('.item[aria-pressed=true]')?.focus({preventScroll:true});if(matchMedia('(max-width:720px)').matches){$('.back').focus();$('.detail').scrollIntoView({block:'start'})}return}
   if(cmd==='meta'){close();toMeta();return}
   if(['take','finish','reopen'].includes(cmd)){
    const r=data.rows.find(x=>x.ref===id);
    if(r?.edit)load({action:cmd,ref:id,rev:r.rev});
   }
 });
 if(demo)load();
 // Apenas na montagem da navegação. Não manter a sessão conectada por polling.
 else if(valid()&&host.isConnected){
   api({action:'summary'}).then(x=>{
      if(seq||!valid()||!host.isConnected)return;
      $('.launch').innerHTML=icon('bell')+'Central de avisos'+(x.pending?tag(x.pending,'amber'):x.warning?icon('info'):'');
      $('.launch').title=x.pending+' pendências na última consulta'+(x.warning?' · confira as fontes':'');
   }).catch(()=>{if(!seq&&valid()&&host.isConnected)$('.launch').title='Abra para consultar as fontes'});
 }
}
