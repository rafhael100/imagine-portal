function project139(x){
 const p=x.site137, rev=x.stage==='review', finished=x.stage==='done', pending=['fila','publicar'].includes(p.flow);
 const fields=p.labels.map(([label,cap],i)=>{
   const props='name="answer" '+([1,4].includes(i)?'':'required ')+'maxlength="'+cap+'"';
   const value=e(p.values[i]||'');
   const item=[2,3,8].includes(i)?'<textarea '+props+' rows="4">'+value+'</textarea>':
     '<input type="'+([5,7].includes(i)?'email':'text')+'" '+props+' value="'+value+'">';
   return '<label>'+e(label)+item+'</label>';
 }).join('');
 const form=(act,inside,btn)=>'<form data-form="service83" data-site137="1" data-act83="'+act+'" data-num="'+e(x.num)+'" data-rev="'+x.rev+'" data-ver="'+p.ver+'" data-hash="'+e(p.hash||'')+'" data-manifest="'+e(p.manifest||'')+'">'+inside+'<button class="dark">'+e(btn)+'</button></form>';
 const check='<label class="check"><input name="ai139" type="checkbox" '+(p.useAI?'checked':'')+'>Autorizo a IA a redigir e revisar o exemplo fictício com a marca, a apresentação e os serviços. O título e o botão serão sugeridos pela IA.</label>';
 const demo='<p>Use o exemplo para testar os agentes de IA ou preencha seus próprios dados para montar uma prévia local. Dados livres ficam no Dev.</p><button type="button" class="btn" data-sample139>Usar exemplo fictício</button>'+check;
 const domain='<label>Domínio de teste (opcional)<input type="text" maxlength="253" name="host139" placeholder="minhaloja.test" value="'+e(p.host||'')+'"></label><p>Use a terminação .test para simular a publicação. Deixe em branco para entrega privada. Nenhum registro de DNS será alterado.</p>';
 const build=form(rev?'revise':'brief',demo+fields+domain,rev?'Gerar versão ajustada':'Gerar meu site');
 const pages=p.pages?'<div class="btns">'+Object.entries(p.pages).map(([key,url])=>'<a class="btn dark" href="'+e(url)+'" target="_blank" rel="noopener noreferrer">'+({inicio:'Abrir site',servicos:'Serviços',contato:'Contato'})[key]+' ↗</a>').join('')+'</div>':'';
 const status={aprovado:'Texto redigido e revisado pela IA.',local:'Prévia montada localmente.',limite:'Limite de IA atingido. Prévia local sem nova cobrança.',reserva:'Consumo de IA pendente de confirmação. Prévia local sem repetir a chamada.',ajustar:'O texto da IA não passou na revisão. Mantivemos o conteúdo da ficha.',indisponivel:'IA indisponível. Mantivemos o conteúdo da ficha.'};
 const approval=p.host?'<input type="hidden" name="host139" value="'+e(p.host)+'"><label class="check"><input required name="publish139" type="checkbox">Autorizo a simulação de publicação da versão '+p.ver+' em <strong style="overflow-wrap:anywhere">'+e(p.host)+'</strong>.</label>':'';
 const approve=form('approve','<label class="check"><input required name="agree" type="checkbox">Revisei as páginas e aprovo a versão '+p.ver+' para entrega privada no Portal Dev.</label>'+approval,p.host?'Aprovar e simular publicação':'Aprovar esta versão');
 const next=pending?'<p role="status">O Faísca está '+(finished?'conferindo a versão aprovada.':'preparando e revisando o texto.')+' Esta tela será atualizada automaticamente.</p>':
   finished?(p.flow==='simulado'?'<p>Simulação concluída em <strong>'+e(p.host)+'</strong>. O site continua privado. Nenhum domínio externo foi alterado.</p>':'<p>Seu site está disponível apenas nesta conta.</p>'):
   rev?'<p>Confira as páginas antes da aprovação. Você pode alterar as informações e gerar uma nova versão.</p>'+approve+'<details><summary>Solicitar ajustes</summary>'+build+'</details>':build;
 const title=pending?'Processando o projeto':finished?'Site entregue no Dev':rev?'Sua prévia está pronta':'Vamos preparar o seu site';
 const history=x.events.map(t=>'<div class="step83"><small>'+stamp83(t.at)+' · '+e(t.actor)+'</small>'+e(t.note)+'</div>').join('');
 shell('<div class="section">'+back83()+head(e(x.num)+' · '+p.kind,title,p.ver?'Versão '+p.ver:'Briefing do projeto')+
  '<div class="cols"><div class="stack">'+panel83('<div class="cap83">Imagine Sites · Faísca</div><p>'+e(status[p.ai]||'')+'</p>'+pages+next)+'</div><div class="stack">'+panel83('<h2>Seu contrato</h2>'+link('#contrato/'+x.num,'Consultar contrato')+link('/financeiro/','Financeiro'))+panel83('<h2>Histórico do projeto</h2>'+history)+'</div></div></div>');
 const sample=document.querySelector('[data-sample139]');
 if(sample)sample.addEventListener('click',()=>{
   const f=sample.form,[marca,apresentacao,servicos]=p.fixture;
   const values=[marca,'',apresentacao,servicos,'','contato@example.test',marca,'dados@example.test','Pedidos de contato por e-mail por trinta dias, sem repasse para publicidade.','#B35924'];
   f.querySelectorAll('[name=answer]').forEach((el,i)=>el.value=values[i]);
   f.elements.host139.value=p.testDomain;
   f.elements.ai139.checked=false;
   f.elements.ai139.focus();
 });
 if(pending){
   const token=serial,loc=location.hash;
   const checkState=async()=>{
     if(token!==serial||location.hash!==loc)return;
     try{const y=await rpc83('detail',{num:x.num});if(token===serial&&location.hash===loc)service83(y)}
     catch{if(token===serial&&location.hash===loc)setTimeout(checkState,12000)}
   };
   setTimeout(checkState,5500);
 }
}
async function submit139(f,b){
 const a=f.dataset,s=serial;
 const res=await rpc83(a.act83,{num:a.num,rev:Number(a.rev),ver137:Number(a.ver),hash137:a.hash,
    manifest139:a.manifest,host139:b.get('host139')||'',publish139:b.has('publish139'),ai139:b.has('ai139'),
    values:b.getAll('answer'),confirmed:b.has('agree')});
 if(s===serial)service83(res);
}
