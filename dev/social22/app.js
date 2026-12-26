// The Social client and studio share the same read model and Brasília clock.
function login22(){
 const url=admin?'/imagine-admin/?abrir=social':'/via-conta/entrar?social=1';
 root.innerHTML=`<main class="auth22"><div class="welcome22">
 <section class="dark">${logo}<div class="art22" aria-hidden="true"><div>${icon('cal')}<span>Calendário editorial</span></div><div>${icon('review')}<span>Aprovações</span></div><div>${icon('report')}<span>Resultados</span></div></div></section>
 <section>${tag('Homologação · Social 2.2','orange')}<h1>Imagine Social</h1>
 <p>${admin?'Organize as entregas por marca e acompanhe cada aprovação.':'Veja quando chegam as próximas artes, aprove cada versão e acompanhe os resultados.'}</p>
 ${link(url,(admin?'Entrar com Imagine Admin':'Entrar com Imagine Conta')+icon('arrow'),'main')}
 <small>Use seu acesso Imagine com verificação em duas etapas.</small></section></div>
 <small>Ambiente de testes. Esta área não publica nas redes nem faz cobranças reais.</small></main>`;
}
let leaving22=false;
async function exit22(){
 if(leaving22||!a||admin||fin)return;
 const r=await fetch('/social/api',{method:'POST',headers:{'Content-Type':'application/json'},
  cache:'no-store',credentials:'same-origin',redirect:'error',signal:AbortSignal.timeout(15000),
  body:JSON.stringify({op:'exitProof22',csrf:a.csrf})});
 if([401,403].includes(r.status)){
  dlg.close();dlg.replaceChildren();clearMedia();reset22();data={};w={};a=null;render();
  return info('A sessão mudou ou expirou. Confira sua conta ao entrar novamente.');
 }
 const proof=r.ok?(await r.json()).proof:'';
 if(!/^[0-9a-f]{64}$/.test(proof))throw Error('Não foi possível confirmar a saída. Atualize a página e tente novamente.');
 const f=document.createElement('form'),i=document.createElement('input');
 f.action='/via-conta/sair';f.method='post';i.type='hidden';i.name='csrf';i.value=proof;
 f.append(i);document.body.append(f);leaving22=true;f.requestSubmit();f.remove();
}
const dates22=()=>w.timeline22||[];
const dow22=s=>['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'][new Date(s.slice(0,10)+'T12:00Z').getUTCDay()];
const day22=s=>dow22(s)+', '+s.slice(8,10)+'/'+s.slice(5,7);
const time22=s=>day22(s)+' · '+s.slice(11,16);
const plus22=(s,n)=>new Date(Date.parse(s+'T12:00Z')+86400000*n).toISOString().slice(0,10);
const active22=s=>s.posts.map(get).filter(Boolean);
const reviewed22=p=>p.review22?.rev===p.rev;
const sent22=s=>s.count>0 && active22(s).filter(reviewed22).length===s.count;
const week22=s=>'Semana de '+s.key.slice(8,10)+'/'+s.key.slice(5,7);
function phases22(s){
 const pending=active22(s).some(p=>p.status==='Em aprovação');
 const late=t=>s.planned&&t<now();
 return [
  ['preview','Apresentação',s.shown?'Registrada pela equipe':late(s.preview)?'Sem registro de apresentação':'Imagine apresenta a pauta'],
  ['request','Envio para aprovação',sent22(s)?'Disponível no Portal':late(s.request)?'Envio completo não registrado':'Imagine libera as versões'],
  ['reply','Retorno sugerido',pending?'Há versões para revisar':'Cliente aprova ou pede ajustes']
 ];
}
function steps22(s){
 return '<div class="steps22">'+phases22(s).map(([k,label,text],i)=>`<div><span>${i+1}</span><div><small>${label}</small><b>${time22(s[k])}</b><small>${text}</small></div></div>`).join('')+'</div>';
}
function next22(){
 const slots=dates22();
 const upcoming=slots.filter(s=>s.reply>=now()&&!sent22(s));
 const due=w.posts.filter(p=>p.status==='Em aprovação');
 const late=slots.filter(s=>s.planned&&s.request<now()&&!sent22(s));
 const s=upcoming[0],alert=due.length?link('#review',due.length+' em aprovação '+icon('arrow'),'main'):'';
 return `<section class="next22"><div class="split"><div class="row"><h2>${s?'Próximo lote':'Próximas entregas'}</h2>
 ${s?tag(s.planned?'Datas confirmadas pela equipe':'Previsão · a confirmar',s.planned?'green':'orange'):''}</div>
 <div class="row">${alert}${link('#trail','Trilha do serviço '+icon('arrow'))}</div></div>
 ${s?'<p>'+E(week22(s))+' · '+E(s.title)+(s.scope?' — '+E(s.scope):'')+'</p>'+steps22(s):'<p>Nenhum novo lote previsto nesta vigência. Consulte a equipe em Atendimento.</p>'}
 ${s&&!s.planned?'<small>Horários sugeridos em Brasília. A equipe ainda precisa confirmar as datas e o conteúdo.</small>':''}
 ${late.length?'<a class="warn22" href="#trail">Envio sem registro completo em '+late.length+' lote(s). Conferir com a equipe →</a>':''}</section>`;
}
function plan22(key){
 const s=dates22().find(x=>x.key===key);
 if(!s||!can('aprovar')||s.shown)return;
 const choices=w.posts.filter(p=>['Rascunho','Pausado','Ajustes'].includes(p.status)&&!dates22().some(t=>t.key!==key&&t.posts.includes(p.id)));
 modal('Planejar lote · '+week22(s),form('plan22',
  '<p>Use horários de Brasília até '+date(plus22([plus22(key,7),w.end].sort()[0],-1))+'. O título, as entregas e as datas ficarão visíveis ao cliente.</p>'+
  field('title','Tema do lote',s.planned?s.title:'','text',80)+
  field('scope','Quais peças e quantidades o cliente vai receber?',s.scope,'area',320)+
  phases22(s).map(([k,l])=>field(k,l,s[k],'datetime-local')).join('')+
  (choices.length?'<h3>Vincular peças em preparação</h3><small>Os rascunhos continuam privados até o envio. A publicação prevista deve ser posterior ao retorno.</small>'+choices.map(p=>check('posts22',p.id,E(p.title)+' · v'+p.rev+' · '+short(p.at),s.posts.includes(p.id))).join(''):'')+
  '<input type="hidden" name="revision" value="'+s.revision+'"><p>Salvar só confirma a agenda. A equipe ainda precisa apresentar a pauta e enviar cada versão para aprovação.</p>',
  'Confirmar datas no Portal',key));
}
function shown22(key){
 const s=dates22().find(x=>x.key===key);
 if(!s?.planned||s.shown||!can('aprovar'))return;
 modal('Registrar apresentação',form('shown22','<p>'+E(s.title)+' · '+E(s.scope)+'</p><input type="hidden" name="revision" value="'+s.revision+'">'+
 check('confirm','yes','Confirmo que a pauta foi apresentada ao cliente. As datas ficarão no histórico. Este registro não aprova as peças.'),'Registrar apresentação',key));
}
function slot22(s){
 const pieces=active22(s);
 const actions=can('aprovar')&&!s.shown?btn('plan22',s.planned?'Editar datas e peças':'Definir este lote',s.key,s.planned?'':'main')+(s.planned?btn('shown22','Registrar apresentação',s.key):''):'';
 const progress=s.planned?'<div class="trace22"><small>Agenda v'+s.revision+' · Atualizada em '+stamp(s.updated)+(s.shown?' · Apresentação registrada em '+stamp(s.shown):'')+'</small>'+
 (s.count?'<strong>'+pieces.filter(reviewed22).length+' de '+s.count+' versões com envio registrado no Portal</strong>':'<small>Peças individuais ainda sem vínculo.</small>')+
 pieces.map(p=>'<a class="title21" href="#post-'+p.id+'">'+E(p.title)+' · v'+p.rev+' · '+E(p.status)+(reviewed22(p)?' · Envio ao Portal em '+stamp(p.review22.at):'')+' ↗</a>').join('')+'</div>':'';
 return `<article class="batch22"><div class="split"><div><div class="row"><b>${week22(s)}</b>${tag(s.planned?'Agenda confirmada':'Previsão semanal',s.planned?'green':'orange')}</div>
 <h3>${E(s.title)}</h3></div><div class="row">${actions}</div></div>
 ${s.scope?'<p>'+E(s.scope)+'</p>':''}${steps22(s)}${progress}</article>`;
}
function pipeline22(){
 const xs=w.posts.filter(p=>p.at>=now()||['Em aprovação','Ajustes'].includes(p.status)).sort((a,b)=>a.at.localeCompare(b.at));
 const pending=xs.filter(p=>p.status==='Em aprovação').length;
 const changed=xs.filter(p=>p.status==='Ajustes').length;
 const tip=pending?'Revise as versões pendentes antes do horário planejado.':changed?'Aguarde a revisão da equipe e confira a nova versão.':'Nenhuma decisão pendente. Acompanhe aqui as próximas versões.';
 return '<article class="pipeline22"><div class="split"><h2>Peças em andamento</h2>'+link('#review','Abrir aprovações '+icon('arrow'))+'</div><p>'+tip+'</p>'+
 xs.map(p=>{
  const lot=dates22().find(s=>s.posts.includes(p.id));
  const state=net21(p).map(n=>E(n)+' · '+E(netStatus22(p,n))).join(' / ');
  const receipt=reviewed22(p)?'Envio ao Portal em '+stamp(p.review22.at):p.status==='Em aprovação'?'Versão disponível para revisão':lot?'Envio previsto para '+short(lot.request):'';
  return '<div class="work22"><div class="thumb22">'+(file(p.media[0])?.typ?.startsWith('video')?icon('media'):media(file(p.media[0]))||icon('media'))+'</div><div><small>Publicação prevista · '+short(p.at)+'</small><a href="#post-'+p.id+'" class="title21">'+E(p.title)+' · v'+p.rev+' ↗</a><small>'+state+'</small>'+(receipt?'<small>'+receipt+'</small>':'')+'</div></div>';
 }).join('')+'</article>';
}
function trail22(){
 const due=w.posts.filter(p=>p.status==='Em aprovação'),changes=w.posts.filter(p=>p.status==='Ajustes');
 const actual=w.posts.filter(p=>net21(p).some(n=>row21(p,n)?.state==='live'));
 const slots=dates22(),planned=slots.filter(s=>s.planned);
 const stages=[
  ['brand','Briefing',w.brand.name?'Marca cadastrada. Revise os objetivos e os materiais.':'Preencha o perfil da marca para orientar a equipe.','brand'],
  ['studio','Planejamento',planned.length+' lotes com datas confirmadas. A pauta e a quantidade aparecem após a definição da equipe.','cal'],
  ['review','Sua decisão',due.length+' em aprovação e '+changes.length+' em ajustes. Só o aceite expresso vale para a versão revisada.','review'],
  ['nets','Publicação',actual.length+' peças com confirmação em pelo menos uma rede. Consulte cada destino.','cal'],
  ['report','Resultados','Acompanhe entregas, conversas e resultados do período.','report']
 ];
 return `<div class="service22"><section>${pipeline22()}<div class="split"><h2>Agenda de entregas</h2>${link('#cal',icon('cal')+' Calendário')}</div>
 <p>Vigência até ${date(plus22(w.end,-1))} · Horários de Brasília</p>
 <p>A previsão semanal ajuda a organizar sua agenda. Só os lotes confirmados pela equipe têm datas combinadas. O prazo de retorno é uma sugestão. Sem resposta, a publicação continua sem autorização.</p>
 ${slots.map(slot22).join('')||'<article>Não há novas datas nesta vigência. Fale com a equipe para revisar o plano.</article>'}
 </section><section><article class="rail22"><h2>Do briefing aos resultados</h2>${stages.map(([i,t,d,u])=>'<a href="#'+u+'">'+icon(i)+'<span><b>'+t+' ↗</b><small>'+E(d)+'</small></span></a>').join('')}
 ${link('#chat','Falar com a equipe '+icon('chat'))}</article>
 <article><h3>O que conferir ao aprovar?</h3><p>Veja a arte, a legenda, a versão, os canais e os horários. Peça ajustes se necessário. Mudanças fora do aceite exigem nova aprovação.</p><small>Um envio registrado no Portal não comprova recebimento por WhatsApp. O agendamento também exige conferência da publicação em cada rede.</small></article></section></div>`;
}
let cal22;
function reset22(){cal22={mode:'list',type:'all',term:'',network:'',format:'',status:'',day:'',expanded:false}}
reset22();
const normalize22=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function netStatus22(p,n){
 const r=row21(p,n);
 if(r)return r.state==='live'?'Publicada':r.state==='failed'?'Falha na rede':r.at<=now()?'Verificar na Meta':'Agendada na Meta';
 if(p.status==='Agendado'||p.status==='Simulado')return 'Simulação do Portal';
 return ['Publicada','Agendada na Meta','Entrega parcial'].includes(p.status)?'Sem confirmação':p.status;
}
function tone22(status){
 return status==='Publicada'?'ok':status==='Agendada na Meta'?'scheduled':['Falha na rede','Verificar na Meta','Ajustes','Recusado'].includes(status)?'alert':status==='Em aprovação'?'review':'other';
}
function entries22(){
 const f=cal22,has=t=>normalize22(t).includes(normalize22(f.term.trim()));
 const items=[];
 for(const p of w.posts){
  if(!p.at.startsWith(month)||f.type==='batches'||(f.type==='review'&&!['Em aprovação','Ajustes'].includes(p.status)))continue;
  if(!has(p.title+' '+p.format+' '+p.text)||(f.format&&p.format!==f.format))continue;
  const nets=net21(p).filter(n=>(!f.network||n===f.network)&&(!f.status||netStatus22(p,n)===f.status));
  if(!nets.length)continue;
  const states=[...new Set(nets.map(n=>netStatus22(p,n)))];
  const status=states.length===1?states[0]:'Por rede';
  items.push({p,nets,status,at:p.at,title:p.title,tone:tone22(status)});
 }
 if(!f.format&&!f.status&&!f.network&&['all','batches'].includes(f.type)){
  for(const s of dates22())for(const [k,label,detail] of phases22(s)){
   if(!s[k].startsWith(month)||!has(label+' '+detail+' '+s.title+' '+s.scope))continue;
   items.push({s,k,at:s[k],title:label,detail,tone:'milestone'});
  }
 }
 return items.sort((a,b)=>a.at.localeCompare(b.at));
}
function line22(x){
 const {p,s,title,nets,status}=x;
 const thumb=p?(file(p.media[0])?.typ?.startsWith('video')?icon('media'):media(file(p.media[0]))||icon('media')):icon(x.k==='reply'?'review':'studio');
 const about=p?p.format+' · v'+p.rev+' · '+nets.join(' e '):week22(s)+' · '+s.title;
 const url=p?'#post-'+p.id:'#trail';
 const info=p?nets.map(n=>{
  const row=row21(p,n);
  return external21(row)||'<small>'+E(n)+' · '+E(netStatus22(p,n))+'</small>';
 }).join(''):'<small>'+E(x.detail)+'</small>';
 return `<div class="line22 ${x.tone}"><time datetime="${x.at}">${x.at.slice(11)}</time><div class="thumb22">${thumb}</div>
 <div><small>${E(about)}</small><a class="title21" href="${url}">${E(title)}</a><div class="dest21">${info}</div></div>
 <div class="end22"><span class="pill22">${p?E(status):s.planned?'Agenda confirmada':'Previsão'}</span>
 <a href="${url}">${p?p.status==='Em aprovação'?'Revisar versão':'Ver detalhes':'Ver lote'} →</a></div></div>`;
}
function calendarGrid22(xs){
 const [y,m]=month.split('-').map(Number),n=new Date(Date.UTC(y,m,0)).getUTCDate();
 const offset=new Date(month+'-01T12:00Z').getUTCDay();
 let grid=['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'].map(d=>'<strong>'+d+'</strong>').join('')+'<div></div>'.repeat(offset);
 for(let i=1;i<=n;i++){
  const id=month+'-'+String(i).padStart(2,'0'),events=xs.filter(x=>x.at.startsWith(id));
  const contents=events.slice(0,3).map(x=>'<span class="'+x.tone+'"><em>'+x.at.slice(11)+' '+E(x.title)+'</em></span>').join('');
  grid+='<button type="button" data-day22="'+id+'" aria-pressed="'+(cal22.day===id)+'" aria-label="'+date(id)+', '+events.length+' eventos" '+(id===today?'aria-current="date"':'')+'><b>'+i+'</b><div>'+contents+(events.length>3?'<small>+'+(events.length-3)+'</small>':'')+'</div></button>';
 }
 return '<div class="grid22">'+grid+'</div><small>Selecione um dia para ver os detalhes abaixo. Clique de novo para ver o mês inteiro.</small>';
}
const count22=(n,a,b)=>n+' '+(n===1?a:b);
function results22(){
 const f=cal22,xs=entries22(),items=f.day?xs.filter(x=>x.at.startsWith(f.day)):xs;
 const groups=new Map();
 for(const x of items){const d=x.at.slice(0,10);if(!groups.has(d))groups.set(d,[]);groups.get(d).push(x)}
 const posts=items.filter(x=>x.p).length;
 const limited=f.format||f.status||f.network;
 const totals=count22(posts,'peça','peças')+' · '+count22(items.length-posts,'etapa de lote','etapas de lote');
 const header=`<div class="split totals22"><strong role="status">${f.day?day22(f.day)+' · ':''}${totals}</strong>
 ${f.day?'<button data-day22="">Ver mês inteiro ×</button>':'<small>Horários de Brasília</small>'}</div>`;
 const list=Array.from(groups,([d,rows])=>'<section class="agenda22"><h3>'+day22(d)+(d===today?' · Hoje':'')+'</h3>'+rows.map(line22).join('')+'</section>').join('');
 return (limited&&f.type==='all'?'<small>Filtros de rede, formato ou situação mostram apenas peças individuais.</small>':'')+
 (f.mode==='grid'?calendarGrid22(xs):'')+header+
 (list||'<section class="empty22"><h3>Nada encontrado neste período</h3><p>Confira o mês, remova os filtros ou consulte as próximas entregas na trilha.</p><div class="row"><button data-cmd22="reset">Limpar filtros</button>'+link('#trail','Ver trilha')+'</div></section>');
}
function monthControls22(){
 const [yy,mm]=month.split('-');
 const options=Array.from({length:12},(_,i)=>{const n=String(i+1).padStart(2,'0');return [n,month21(yy+'-'+n).split(' ')[0]]});
 const years=[...new Set([yy,...w.posts.map(p=>p.at.slice(0,4)),...dates22().map(s=>s.preview.slice(0,4)),...[-1,0,1].map(n=>String(Number(today.slice(0,4))+n))])].sort();
 const picker=(label,id,values,current)=>'<select aria-label="'+label+'" data-time22="'+id+'">'+values.map(([k,v])=>'<option value="'+k+'" '+(current===k?'selected':'')+'>'+E(v)+'</option>').join('')+'</select>';
 return '<div class="month22"><button data-cmd22="prev" aria-label="Mês anterior">‹</button>'+picker('Mês','mm',options,mm)+picker('Ano','yy',years.map(y=>[y,y]),yy)+'<button data-cmd22="next" aria-label="Próximo mês">›</button><button data-cmd22="today">Hoje</button></div>';
}
function tools22(){
 const f=cal22;
 const toggles=(key,items)=>'<div class="toggle22">'+items.map(([k,l])=>'<button type="button" aria-pressed="'+(k===f[key])+'" data-key22="'+key+'" data-val22="'+k+'">'+l+'</button>').join('')+'</div>';
 const statuses=[...new Set(w.posts.flatMap(p=>net21(p).map(n=>netStatus22(p,n))).concat(f.status?[f.status]:[]))].sort();
 const active=[f.term,f.network,f.format,f.status].filter(Boolean).length;
 return `<div class="split">${monthControls22()}${toggles('mode',[['list',icon('review')+' Agenda'],['grid',icon('cal')+' Mês']])}</div>
 <div class="split kind22">${toggles('type',[['all','Tudo'],['posts','Publicações'],['batches','Entregas'],['review','Aprovações e ajustes']])}<button class="expand22" data-cmd22="expand" aria-expanded="${f.expanded}" aria-controls="fields22">${f.expanded?'Fechar filtros':'Buscar e filtrar'}<span id="count22">${active?' ('+active+')':''}</span></button><button data-cmd22="reset">Limpar filtros</button></div>
 <div id="fields22" class="fields22 ${f.expanded?'expanded22':''}"><label>Buscar<input type="search" id="term22" placeholder="Código, título ou tema" value="${E(f.term)}"></label>
 ${f.type==='batches'?'<p>Apresentação, envio para aprovação e retorno sugerido para cada lote.</p>':
 select('network22','Rede',[['','Todas as redes'],'Instagram','Facebook'],f.network)+
 select('format22','Formato',[['','Todos os formatos'],'Feed','Carrossel','Story','Reel'],f.format)+
 select('status22','Situação',[['','Todas as situações'],...statuses],f.status)}</div>`;
}
function calendar(){
 return next22()+'<section class="filters22"><div id="tools22">'+tools22()+'</div><div id="results22">'+results22()+'</div></section>';
}
function refresh22(full=false,focus=''){
 if(!$('#results22'))return;
 if(full)$('#tools22').innerHTML=tools22();
 const num=[cal22.term,cal22.network,cal22.format,cal22.status].filter(Boolean).length;
 if($('#count22'))$('#count22').textContent=num?' ('+num+')':'';
 $('#results22').innerHTML=results22();hydrate();
 if(focus)$(focus)?.focus({preventScroll:true});
}
document.addEventListener('input',e=>{
 if(e.target.id==='term22'){cal22.term=e.target.value;cal22.day='';refresh22()}
});
document.addEventListener('change',e=>{
 const el=e.target;
 if(!el.closest('#tools22'))return;
 if(el.dataset.time22){
  month=el.dataset.time22==='mm'?month.slice(0,5)+el.value:el.value+month.slice(4);
  cal22.day='';return refresh22(true,'[data-time22="'+el.dataset.time22+'"]');
 }
 if(['network22','format22','status22'].includes(el.name)){
  cal22[el.name.slice(0,-2)]=el.value;cal22.day='';refresh22();
 }
});
document.addEventListener('click',e=>{
 const el=e.target.closest('.filters22 button');if(!el)return;
 const {cmd22:cmd,key22:key,val22:val,day22:d}=el.dataset;
 if(d!==undefined){
  cal22.day=cal22.day===d?'':d;
  refresh22(false,'[data-day22="'+(d||cal22.day)+'"]');
  if(cal22.day) $('.totals22')?.scrollIntoView({block:'nearest'});
  return;
 }
 if(cmd==='expand'){cal22.expanded=!cal22.expanded;return refresh22(true,'[data-cmd22=expand]')}
 cal22.day='';
 if(key){
  if(key==='type'){
   if(val==='batches')cal22.network=cal22.format=cal22.status='';
   if(val==='review')cal22.status='';
  }
  cal22[key]=val;
 }else if(cmd==='reset'){const mode=cal22.mode;reset22();cal22.mode=mode}
 else if(cmd==='today')month=today.slice(0,7);
 else if(cmd==='prev'||cmd==='next'){
  const [y,m]=month.split('-').map(Number);
  if((y>1900||cmd==='next')&&(y<9999||cmd==='prev'))month=new Date(Date.UTC(y,m+(cmd==='next'?0:-2),1)).toISOString().slice(0,7);
 }
 refresh22(true,key?'[data-key22="'+key+'"][data-val22="'+val+'"]':'[data-cmd22="'+cmd+'"]');
});
