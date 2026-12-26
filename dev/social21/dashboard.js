// Social Dev. Usa o mês e as mesmas permissões do aplicativo.
let pick21='Todas',status21='Todas',term21='';
const month21=m=>new Intl.DateTimeFormat('pt-BR',{month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(m+'-01T12:00Z'));
const monthField21=()=>'<label class="m21">Período<input type="month" id="month" aria-label="Mês" value="'+E(month)+'"></label>';
const net21=p=>p.channel==='Ambos'?['Instagram','Facebook']:[p.channel];
const row21=(p,n)=>w.valor.agenda[p.id+'-'+p.rev+'-'+n];
function url21(r){
 if(!r||r.state!=='live'||!r.published||!r.url)return '';
 if(r.network==='Facebook'&&/^https:\/\/www\.facebook\.com\/permalink\.php\?story_fbid=(?:pfbid[A-Za-z0-9]{8,200}|\d{5,30})&id=\d{5,30}$/.test(r.url))return r.url;
 if(r.archived&&r.network==='Instagram'&&/^https:\/\/business\.facebook\.com\/latest\/insights\/object_insights\/\?content_id=\d{5,30}$/.test(r.url))return r.url;
 const patterns={Instagram:/^https:\/\/(?:www\.)?instagram\.com\/(?:(?:p|reel|tv)\/[A-Za-z0-9_-]+|stories\/[\w.]+\/\d+)\/?$/,Facebook:/^https:\/\/(?:www\.)?facebook\.com\/(?:[\w.-]+\/)*(?:posts|reel|videos|share|stories|photos)\/[\w.-]+(?:\/[\w.-]+)*\/?$/};
 return patterns[r.network]?.test(r.url)&&!r.url.includes('..')?r.url:''
}
function external21(r){
 const href=url21(r);
 if(href&&r.archived)return '<a class="open21" target="_blank" rel="noopener noreferrer" href="'+E(href)+'">Story arquivado · Ver na Meta ↗</a>';
 return href?'<a class="open21" target="_blank" rel="noopener noreferrer" href="'+E(href)+'" aria-label="Abrir publicação no '+E(r.network)+' em nova aba">'+E(r.network)+' ↗</a>':''
}
function destinations21(p){
 return '<div class="dest21">'+net21(p).map(n=>{
  const r=row21(p,n);
  return external21(r)||'<small>'+E(n)+' · '+E(r?r.state==='live'?'Link indisponível':svState(r):'Sem comprovante')+'</small>'
 }).join('')+'</div>'
}
function entry21(p){
 return '<div class="entry21"><div class="mini21">'+(media(file(p.media[0]))||icon('media'))+'</div><div><small>'+E(short(p.at))+' · '+E(p.format)+' · v'+p.rev+'</small><a class="title21" href="#post-'+E(p.id)+'">'+E(p.title)+'</a>'+destinations21(p)+'</div><div>'+state(p)+'</div></div>'
}
function band21(xs){
 return '<div class="band21">'+xs.map(([iconName,label,n,detail,href])=>'<a href="'+href+'"><span>'+icon(iconName)+E(label)+'</span><strong>'+E(n)+'</strong><small>'+E(detail)+'</small></a>').join('')+'</div>'
}
function home(){
 const z=svSummary(month),active=w.posts.filter(p=>p.at.startsWith(month)&&p.status!=='Recusado');
 const due=w.posts.filter(p=>p.status==='Em aprovação'),change=w.posts.filter(p=>p.status==='Ajustes');
 const failed=z.rows.filter(([,r])=>r.state==='failed').length;
 const [_,feed,story,reel]=plans[w.plan]||[];
 const confirmed=z.rows.filter(([,r])=>r.state==='live'&&r.published?.startsWith(month)).map(([,r])=>r.post);
 const published=w.posts.filter(p=>confirmed.includes(p.id)).sort((a,b)=>b.when-a.when);
 const next=active.filter(p=>p.at>now()&&!['Publicada','Rascunho','Em aprovação','Ajustes'].includes(p.status)).sort((a,b)=>a.when-b.when);
 const priority=due.length?['Conteúdo em aprovação',admin?'Acompanhe a decisão do cliente em cada versão.':'Confira as artes, as legendas e os horários antes de decidir.','review','Ver aprovações']:change.length?['Há ajustes em aberto','A nova versão precisará de outra aprovação.','review','Ver ajustes']:failed+z.pending?['Falta conferir a entrega',failed+' falhas registradas e '+z.pending+' agendamentos vencidos sem comprovante. Confira cada rede antes de repetir qualquer ação.','report','Ver entregas']:next.length?['Próxima publicação',next[0].title+' · '+short(next[0].at)+' (Brasília)','post-'+next[0].id,'Ver detalhes']:['Confira seu mês',z.live?'Consulte os resultados por publicação e por rede.':'Veja o calendário e combine os próximos conteúdos com a equipe.','cal','Ver calendário'];
 const menu=band21([['review','Em aprovação',due.length,change.length+' em ajustes · todos os meses','#review'],['cal','Agendamentos',z.scheduled,'Futuros na Meta · por rede','#cal'],['nets','Publicações',z.live,z.confirmed+' peças com comprovação','#report'],['chat','Conversas',svNum(z.total),z.total?svNum(z.won)+' vendas registradas':'Sem origem registrada','#report']]);
 const agenda=(title,arr,empty)=>'<section class="block21"><div class="split"><h2>'+title+'</h2>'+link('#cal','Calendário '+icon('arrow'))+'</div>'+list(arr.slice(0,4),entry21,empty)+'</section>';
 return '<div class="lead21"><div><small>EM FOCO　 /　 '+E(month21(month))+'</small><h2>'+E(priority[0])+'</h2><p>'+E(priority[1])+'</p></div>'+link('#'+priority[2],priority[3]+' '+icon('arrow'),'main')+'</div>'+menu+
 '<div class="layout21"><div>'+agenda(due.length?'Para revisar':'A seguir',due.length?due:next,'Não há outras peças previstas neste mês.')+agenda('Publicadas no mês',published,'As peças aparecem aqui após a confirmação em cada rede. Uma simulação não conta como publicação.')+'</div><div>'+
 panel('Seu plano · '+w.plan,'<small>Uso no mês de '+E(month21(month))+'</small>'+[[feed,'Feed e carrossel',['Feed','Carrossel']],[story,'Stories',['Story']],[reel,'Reels',['Reel']]].map(([q,n,f])=>{
 const used=active.filter(p=>f.includes(p.format)).length;
 return '<div class="quota21"><div class="split"><b>'+n+'</b><span>'+used+' de '+(q??'—')+'</span></div><progress aria-label="'+n+'" max="'+(q||1)+'" value="'+used+'"></progress></div>'
 }).join('')+'<small>Inclui rascunhos e peças em revisão. Cada peça conta uma vez, mesmo em duas redes. Vigência até a véspera de '+date(w.end)+'.</small>')+
 panel('Sua marca','<p>'+E(w.brand.goal||'Preencha o briefing para orientar a criação.')+'</p>'+item('Briefing',w.brand.name?'Preenchido':'Pendente',link('#brand','Consultar'))+item('Redes',w.target?'Página selecionada':'Sem página',link('#nets','Conexões'))+item('Biblioteca',w.media.length+' arquivos',link('#media','Abrir')))+'</div></div>'
}
function result21(n){
 const z=svSummary(month),old=svSummary(svPrev(month));
 const slots=z.rows.filter(([,r])=>r.network===n);
 const live=slots.filter(([,r])=>r.state==='live'&&r.published?.startsWith(month));
 const prev=old.rows.filter(([,r])=>r.network===n&&r.state==='live'&&r.published?.startsWith(old.date)).length;
 const meta=w.insights.filter(i=>i.network===n&&i.date.startsWith(month));
 const metric=k=>{const xs=meta.filter(i=>Number.isFinite(i[k]));return xs.length?xs.reduce((s,i)=>s+i[k],0):'—'};
 const leads=slots.map(([k])=>w.valor.sums[month]?.[k]).filter(Boolean);
 const total=k=>leads.length?leads.reduce((s,i)=>s+i[k],0):null;
 const row=(t,d)=>'<div class="split line"><span>'+E(t)+'</span><b>'+E(d)+'</b></div>';
 return panel(n,'<strong class="big21">'+live.length+'</strong> entregas confirmadas<small>'+(prev?'Mês anterior · '+prev+' entregas':'Sem comprovantes no mês anterior')+'</small>'+
 row('Conversas atribuídas',svNum(total('total')))+row('Vendas',svNum(total('won')))+row('Conversão',svPercent(total('won'),total('total')))+
 (w.valor.cash?row('Receita bruta',total('won')?money(total('revenue')):'—'):'')+
 '<details><summary>Interações lidas na Meta</summary>'+row('Curtidas',metric('likes'))+row('Comentários',metric('comments'))+'<small>'+meta.length+' publicações na leitura deste período. Dados disponíveis podem ser parciais.</small></details>')
}
function list21(){
 const rows=svSummary(month).rows.filter(([,r])=>(pick21==='Todas'||r.network===pick21)&&(status21==='Todas'||svState(r)===status21)&&r.title.toLocaleLowerCase('pt-BR').includes(term21.trim().toLocaleLowerCase('pt-BR'))).sort((a,b)=>a[1].at.localeCompare(b[1].at));
 return '<small role="status">'+rows.length+' resultados por rede</small>'+list(rows,([k,r])=>svSlot(k,r,month),'Nenhuma entrega encontrada. Confira o mês e os filtros.')
}
function filters21(){
 return '<div class="tools21"><label>Buscar peça<input id="term21" type="search" placeholder="Título ou código" value="'+E(term21)+'"></label>'+select('channel21','Rede',['Todas','Instagram','Facebook'],pick21)+select('status21','Situação',['Todas','Publicação confirmada','Falha informada','Conferir entrega','Agendamento confirmado'],status21)+btn('clear21','Limpar')+'</div><div id="list21">'+list21()+'</div>'
}
function guide21(){
 const z=svSummary(month),g=z.goal,old=svSummary(svPrev(month));
 const rel=(n,d)=>d?svPercent(n,d):'—';
 const counts=[['Conversas',z.total,'Contatos com origem vinculada à peça.'],['Qualificadas',z.qualified,'A equipe confirmou interesse e perfil.'],['Propostas',z.proposal,'Uma oferta foi feita ao contato.'],['Vendas',z.won,'O fechamento e o valor foram conferidos.']];
 const delta=z.total!=null&&old.total!=null?((z.total-old.total)>0?'+':'')+(z.total-old.total)+' conversas frente ao mês anterior.':'Ainda não há dois meses com conversas para comparar.';
 const headline=z.total?rel(z.won,z.total)+' das conversas viraram vendas':'De onde vêm os resultados?';
 const explanation=z.total?delta+' '+svNum(z.lost)+' perdidas.':'Vincule cada conversa a uma publicação confirmada. Sem essa ligação, curtidas e comentários ficam apenas como interações.';
 return '<section class="funnel21"><div><small>RESULTADO COMERCIAL　 /　 '+E(month21(month))+'</small><h2>'+E(headline)+'</h2><p>'+E(explanation)+'</p><small>O mês é o da primeira conversa. O CRM de teste fica separado.</small></div><div>'+counts.map(([n,x,h])=>'<div class="step21"><span>'+E(n)+'</span><progress aria-label="'+E(n)+'" value="'+(x??0)+'" max="'+(z.total||1)+'"></progress><b>'+svNum(x)+'</b><small>'+E(h)+'</small></div>').join('')+'</div></section>'+
 '<div class="split"><h2>Resultados por rede</h2>'+link('#nets','Consultar conexão')+'</div><small>Última leitura da Meta · '+(w.syncTime?stamp(w.syncTime):'sem registro')+'. O traço indica dado ausente ou sem base de cálculo.</small><div class="two">'+result21('Instagram')+result21('Facebook')+'</div>'
}
function labGuide21(){
 const f=w.labV2;if(!f)return '';
 const rows=Object.entries(f.stats[month]||{});
 const explain=[['Nova','A primeira mensagem válida identifica a peça e a rede.'],['Qualificada','A equipe avaliou o interesse no CRM.'],['Proposta','O valor está em negociação e ainda não entra nas vendas.'],['Ganha','Somente vendas ganhas entram no valor fictício.'],['Perdida','Uma negociação encerrada sem venda não gera receita.']];
 return '<details class="lesson21"><summary>Como a conversa chegou à venda?</summary><p>Um código por peça, versão e rede. O primeiro código válido recebido ganha a origem. Repetições na mesma conversa preservam a oportunidade. Um empate no mesmo segundo fica sem atribuição.</p>'+explain.map(([n,t])=>item(n,t)).join('')+'<small>As etapas refletem o Kanban do CRM. Atualizar o relatório não avança nem duplica oportunidades.</small></details>'
}
document.addEventListener('input',e=>{if(e.target.id==='term21'){term21=e.target.value;$('#list21').innerHTML=list21()}});
document.addEventListener('change',e=>{
 if(e.target.name==='company'){term21='';pick21=status21='Todas'}
 if(e.target.name==='channel21'||e.target.name==='status21'){
  if(e.target.name==='channel21')pick21=e.target.value;else status21=e.target.value;
  $('#list21').innerHTML=list21()
 }
});
