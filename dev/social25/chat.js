// Atendimento usa exclusivamente a conversa já autorizada para o espaço atual.
let state25;
function reset25(){state25={owner:'',draft:'',term:'',plan:-1}}
reset25();
const send25=()=>!admin||can('editar');
const norm25=s=>String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const months25='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(' ');
const threads25=()=>w.threads||[];
const who25=m=>(m.who==='Imagine')===admin?'Você':admin?'Cliente':'Equipe Imagine';
const when25=t=>new Date(t*1000).toLocaleTimeString('pt-BR',{timeZone:'America/Sao_Paulo',hour:'2-digit',minute:'2-digit'});
const date25=t=>new Date(t*1000).toLocaleDateString('pt-BR',{timeZone:'America/Sao_Paulo',day:'numeric',month:'long',year:'numeric'});
const btn25=(key,t,i='',c='')=>'<button type="button" data-chat25="'+key+'" data-n="'+i+'" class="'+c+'">'+t+'</button>';
const svg25=(p)=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+p+'"/></svg>';
const find25=()=>svg25('M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6');
function parse25(m){
 if(!m||m.who!=='Imagine'||!m.text||!/planejamento|calendário editorial|pauta do ciclo/i.test(m.text.slice(0,180)))return;
 const lines=m.text.split(/\r?\n/).map(v=>v.trim());
 const period=m.text.match(/\d\d\/\d\d\/\d{4}\s*(?:a|até|–|-)\s*\d\d\/\d\d\/\d{4}/i)?.[0]||'';
 const goal=(lines.find(v=>/^objetivo (do ciclo|do mês)/i.test(v))||'').replace(/^objetivo (do ciclo|do mês)\s*[:—–-]?\s*/i,'');
 const rows=[];let monthName='';
 for(const line of lines){
  const mi=months25.indexOf(line.toLowerCase().replace(/\s+(?:de )?\d{4}$/,''));
  if(mi>=0){monthName=months25[mi];continue}
  const match=line.match(/^(\d{1,2})\s*[·•|—–-]\s*(.{1,64}?)\s*[·•|—–-]\s*(.+)$/);
  if(!match||!monthName||+match[1]<1||+match[1]>31)continue;
  const codes=match[2].match(/\b[FSR]\d{1,3}\b/gi);
  if(!codes?.length)continue;
  rows.push({day:match[1].padStart(2,'0'),month:monthName,codes:codes.map(c=>c.toUpperCase()),theme:match[3]});
 }
 if(rows.length)return {period,goal,rows};
}
function log25(){
 const arr=threads25(),term=norm25(state25.term.trim());
 let prev='',out='',matches=0;
 arr.forEach((m,i)=>{
  if(term&&!norm25([m.text,who25(m),m.who,stamp(m.at)].join(' ')).includes(term))return;
  matches++;
  const d=date25(m.at),mine=(m.who==='Imagine')===admin,plan=parse25(m);
  if(d!==prev)out+='<div class="day25">'+E(d)+'</div>';
  prev=d;
  let text='<div class="words25">'+E(m.text)+'</div>';
  if(plan){
   text='<div class="doc25"><b>'+icon('cal')+' Planejamento editorial</b><span>'+E(plan.rows.length===1?'1 data identificada':plan.rows.length+' datas identificadas')+'</span>'+(plan.goal?'<p>'+E(plan.goal)+'</p>':'')+
     btn25('plan','Ver pauta '+icon('arrow'),i)+'</div>';
  }else if(m.text.length>360||m.text.split('\n').length>6){
   text='<details '+(term?'open':'')+'><summary>'+E(m.text.slice(0,88))+'… <b>Ler mensagem</b></summary>'+text+'</details>';
  }
  out+='<div class="message25 '+(mine?'own25':'')+'"><div class="bubble25"><div class="who25"><b>'+E(who25(m))+'</b><time>'+E(when25(m.at))+'</time></div>'+text+'</div></div>';
 });
 if(!matches)out='<div class="empty25">'+(term?'Nenhuma mensagem encontrada. '+btn25('clear','Limpar busca'):'<b>Como podemos ajudar?</b><p>Use a conversa para tirar dúvidas sobre entregas ou pedir uma mudança na pauta.</p>')+'</div>';
 return out;
}
function compose25(){
 if(!send25())return '<p class="read25">Seu perfil permite consultar esta conversa.</p>';
 const actions=admin?['Confirmar uma data','Pedir um material']:['Perguntar sobre o prazo','Sugerir uma pauta','Pedir um ajuste'];
 return '<form data-op="thread" data-id="" class="compose25"><div class="ideas25">'+actions.map((s,i)=>btn25('idea',s,i)).join('')+
  '</div><div class="write25"><textarea name="text" rows="2" maxlength="1800" required aria-label="Sua mensagem" placeholder="Escreva uma mensagem…">'+E(state25.draft)+'</textarea>'+
  '<button class="main" type="submit">Enviar '+svg25('M3 4l18 8-18 8 3-8z M6 12h14')+'</button></div>'+
  '<div class="hint25"><small>Esta conversa fica no Portal. Mensagens não aprovam publicações.</small><small id="size25"></small></div></form>';
}
function nextChat25(){
 const upcoming=dates22().filter(x=>x.reply>=now()&&!sent22(x)).sort((a,b)=>a.request.localeCompare(b.request));
 const s=upcoming[0],late=dates22().some(x=>x.planned&&x.request<now()&&!sent22(x));
 const dates=s?phases22(s).map(([k,t])=>{
  const past=s[k]<now();
  const detail=k==='preview'&&s.shown?'Apresentação registrada':past?(s.planned?'Sem registro completo':'Previsão anterior'):'';
  return '<div class="step25"><div><small>'+E(t)+'</small><b>'+E(time22(s[k]))+'</b>'+(detail?'<small>'+detail+'</small>':'')+'</div></div>';
 }).join(''):'';
 return '<section class="next25"><div class="head25">'+icon('cal')+'<h2>Próximo lote</h2></div>'+
 (s?tag(s.planned?'Datas confirmadas':'Previsão a confirmar',s.planned?'green':'orange')+
 '<h3>'+E(s.title)+'</h3>'+(s.scope?'<p>'+E(s.scope)+'</p>':'')+'<div class="steps25">'+dates+'</div><small>Horários de Brasília</small>':
 '<p>Não há um próximo lote com datas disponíveis. Consulte a trilha ou pergunte à equipe.</p>')+
 (late?'<p class="attention25">Há um lote sem registro completo de envio no prazo previsto.</p>':'')+
 link('#trail','Ver trilha do serviço '+icon('arrow'))+'</section>';
}
function chat25(){
 const owner=JSON.stringify([data.k,admin,a.actor,a.csrf]);
 if(state25.owner!==owner){reset25();state25.owner=owner}
 const arr=threads25();let pi=arr.length-1;while(pi>=0&&!parse25(arr[pi]))pi--;const plan=pi>=0?parse25(arr[pi]):null;
 const pending=w.posts.filter(p=>p.status==='Em aprovação').length;
 const pin=plan?'<div class="pin25"><div class="pinTitle25"><span class="paper25">'+icon('cal')+'</span><div><b>Planejamento do ciclo</b><small>'+E(plan.period||plan.rows.length+' dias identificados')+'</small></div></div>'+
 btn25('plan','Explorar pauta '+icon('arrow'),pi,'see25')+'</div>':'';
 return '<div class="support25"><div class="talk25"><div class="head25"><span class="mark25">'+icon('chat')+'</span><div><h2>'+(admin?'Conversa com o cliente':'Conversa com a equipe')+'</h2><small>'+(arr.length?'Última mensagem em '+E(stamp(arr.at(-1).at)):'Atendimento pelo Portal')+'</small></div>'+
 btn25('search',find25()+' Buscar','','look25')+'</div>'+pin+
 '<div class="query25" '+(state25.term?'':'hidden')+'><input type="search" value="'+E(state25.term)+'" aria-label="Buscar na conversa" placeholder="Buscar mensagem, tema ou código">'+btn25('clear','Fechar')+'</div>'+
 '<div class="log25" tabindex="0" role="region" aria-label="Histórico da conversa">'+log25()+'</div>'+compose25()+'</div>'+
 '<div class="right25">'+nextChat25()+'<section class="quick25"><div class="tip25"><span aria-hidden="true"></span><div><h3>Dica do Faísca</h3><p>Para pedir um ajuste, indique o código da peça e o que gostaria de mudar.</p></div></div>'+
 [['review','Aprovações',pending?pending+' para revisar':''],['cal','Calendário',''],['media','Biblioteca','']].map(([n,l,s])=>'<a href="#'+n+'">'+icon(n)+l+(s?tag(s,'orange'):'')+icon('arrow')+'</a>').join('')+'</section></div></div>';
}
function counter25(){
 const box=$('.compose25 textarea');if(!box)return;
 state25.draft=box.value;$('#size25').textContent=box.value.length+' / 1.800';
 $('.compose25 button[type=submit]').disabled=!box.value.trim();
}
function scroll25(){
 const pane=$('.log25');if(pane)pane.scrollTop=state25.term?0:pane.scrollHeight;
}
function mount25(){
 if(!$('.support25'))return;
 counter25();scroll25();
 $('.compose25 textarea')?.addEventListener('input',counter25);
 $('.query25 input').oninput=e=>{state25.term=e.target.value;$('.log25').innerHTML=log25();scroll25()};
}
function insert25(text){
 const box=$('.compose25 textarea');
 if(!box||busy)return;
 const next=box.value.trim()?box.value+'\n'+text:text;
 if(next.length>1800)return info('O rascunho está cheio. Reduza o texto para incluir a sugestão.');
 box.value=next;counter25();box.focus();box.setSelectionRange(next.length,next.length);
}
function openPlan25(index){
 const m=threads25()[index],p=parse25(m);if(!p)return;
 state25.plan=index;
 const months=[...new Set(p.rows.map(x=>x.month))];
 modal('Planejamento editorial','<div class="plan25"><b>'+E(p.period||stamp(m.at))+'</b>'+
 (p.goal?'<p><strong>Objetivo do ciclo</strong> · '+E(p.goal)+'</p>':'')+
 '<p>Esta pauta reúne ideias enviadas na conversa. Consulte o calendário para verificar agendamentos e publicações.</p>'+
 '<div class="filter25"><label>Buscar na pauta<input id="term25" type="search" placeholder="Tema ou código"></label>'+
 '<label>Mês<select id="month25"><option value="">Todos</option>'+months.map(v=>'<option value="'+E(v)+'">'+E(v[0].toUpperCase()+v.slice(1))+'</option>').join('')+'</select></label>'+
 '<label>Formato<select id="type25"><option value="">Todos</option><option value="F">Feed ou carrossel</option><option value="S">Story</option><option value="R">Reel</option></select></label></div>'+
 '<small role="status" id="total25"></small><div class="days25"></div><details><summary>Ver mensagem original completa</summary><div class="words25">'+E(m.text)+'</div></details></div>');
 const refresh=()=>{
  const t=norm25($('#term25').value.trim()),mo=$('#month25').value,f=$('#type25').value;
  let count=0;
  $('.days25').innerHTML=p.rows.map((r,i)=>{
    if(mo&&r.month!==mo||f&&!r.codes.some(k=>k[0]===f)||!norm25([r.day,r.month,r.theme,...r.codes].join(' ')).includes(t))return '';
    count++;
    return '<div class="part25"><div class="date25"><b>'+r.day+'</b>'+E(r.month.slice(0,3))+'</div><div><b>'+E(r.theme)+'</b><small>'+r.codes.map(k=>'<span>'+E(k)+' · '+({F:'Feed',S:'Story',R:'Reel'}[k[0]])+'</span>').join(' ')+'</small></div>'+
    (send25()?btn25('ask','Perguntar',i):'')+'</div>';
  }).join('')||'<p>Nenhuma data encontrada. Tente outro termo ou formato.</p>';
  $('#total25').textContent=count+(count===1?' item da pauta':' itens da pauta');
 };
 $('.plan25').oninput=refresh;refresh();
}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-chat25]');if(!b||!a||busy||tab!=='chat'||!w.active)return;
 const i=Number(b.dataset.n);
 switch(b.dataset.chat25){
 case 'search':$('.query25').hidden=false;$('.query25 input').focus();break;
 case 'clear':state25.term='';$('.query25 input').value='';$('.query25').hidden=true;$('.log25').innerHTML=log25();scroll25();$('.look25').focus();break;
 case 'plan':openPlan25(i);break;
 case 'idea':insert25((admin?['Podemos confirmar a apresentação para ','Para preparar o próximo lote, precisamos de ']:['Quando o próximo lote será enviado para aprovação?','Gostaria de sugerir um tema para a próxima pauta. ','Gostaria de ajustar a peça '])[i]);break;
 case 'ask':{
  const r=parse25(threads25()[state25.plan])?.rows[i];if(!r||!send25())return;
  dlg.close();insert25('Sobre a pauta de '+r.day+' de '+r.month+' ('+r.codes.join(', ')+'), “'+r.theme.slice(0,160)+'”. ');break;
 }
 }
});
async function sendThread25(f,x){
 if(!send25()||!x.text.trim()||x.text.length>1800)throw Error('Confira a mensagem antes de enviar.');
 const box=f.querySelector('textarea');box.readOnly=true;
 try{
   await api('thread',{text:x.text.trim()});
   reset25();finish('Mensagem registrada na conversa do Portal.');
 }catch(e){
   if(!a)throw e;
   throw Error('Envio não confirmado. Atualize a conversa e confira o histórico antes de tentar de novo. Seu rascunho foi mantido.');
 }finally{box.readOnly=false}
}
