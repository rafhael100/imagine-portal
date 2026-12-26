// Minha marca · all user-provided copy goes through E(), including the text preview.
let section23=0;
const sections23=[
 ['Estratégia','studio',['offer','public','goal'],'O ponto de partida de cada pauta','Uma situação real do cliente ajuda a transformar a oferta em uma história útil.'],
 ['Voz e cuidados','chat',['tone','avoid'],'Como a marca deve soar','Um exemplo de frase e uma lista do que evitar orientam as legendas e as chamadas para ação.'],
 ['Identidade','brand',['name','color','site'],'Como a marca se apresenta','Confira a grafia, a cor principal e o endereço que podem aparecer nas artes.'],
 ['Referências','media',['notes'],'Materiais que inspiram a criação','Reúna trechos de materiais autorizados. Para fotos, vídeos e logotipos, use a Biblioteca.']
];
const fields23={
 offer:['O que oferecemos','O que você vende e que problema resolve?','Fazemos móveis sob medida para aproveitar espaços pequenos, da medição à instalação.','brand'],
 public:['Com quem falamos','Quem decide a compra? Em qual situação essa pessoa procura sua empresa?','Famílias que acabaram de receber as chaves e precisam mobiliar o primeiro apartamento.','nets'],
 goal:['Próximo passo do público','Que ação você quer que a pessoa tome depois de ver o post?','Enviar uma foto do ambiente pelo WhatsApp e pedir um orçamento.','arrow'],
 tone:['Tom de voz','Como é a conversa com seus clientes? Escreva uma frase do jeito que você falaria.','Fale de forma próxima, sem termos técnicos. “Sua cozinha tem um canto que ninguém consegue usar?”','chat'],
 avoid:['Temas e termos a evitar','Quais promessas, expressões ou assuntos você prefere evitar?','Não prometer entrega em sete dias. Confirmar prazos antes de divulgar.','review'],
 name:['Nome da marca','Como a marca deve ser escrita nas artes e nas legendas?','Estúdio Horizonte','brand'],
 color:['Cor principal','Escolha a cor de referência para a criação das artes.','Use o seletor ou digite o código com seis números ou letras de A a F.','studio'],
 site:['Site de referência','Qual é o endereço oficial da marca? Use o endereço completo com https://.','https://exemplo.com.br','nets'],
 notes:['Referências e trechos do site','Que informações a equipe deve consultar ao preparar o conteúdo?','Trecho do catálogo, perguntas frequentes ou detalhes de uma campanha.','media']
};
const essential23=['name','offer','public','goal','tone','color'];
const validColor23=v=>/^#[a-f0-9]{6}$/i.test(v||'');
const validSite23=s=>{
 try{const u=new URL(s);return /^https:\/\//.test(s)&&!!u.hostname&&!u.username&&!u.password&&!/\s/.test(s)}catch{return false}
};
function state23(b){
 const missing=essential23.filter(n=>n==='color'?!validColor23(b[n]):!b[n]?.trim());
 const done=essential23.length-missing.length;
 return {missing,done,label:done===6?'Essenciais completos':done+' de 6 essenciais'};
}
const sectionOf23=n=>sections23.findIndex(t=>t[2].includes(n));
const pencil23='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l4-1L20 7a2.8 2.8 0 0 0-4-4L4 15Zm10-15 5 5M13 20h7"/></svg>';
const action23=(key,caption,cls='')=>'<button type="button" data-brand23="'+key+'" class="'+cls+'">'+caption+'</button>';
function answer23(b,n){
 const val=b[n]?.trim();
 if(!val)return '<span class="muted23">'+(essential23.includes(n)?'Ainda falta preencher.':'Opcional · sem informação.')+'</span>';
 if(n==='color'&&validColor23(val))return '<span class="paint23"><i style="background:'+val+'"></i>'+E(val.toUpperCase())+'</span>';
 if(n==='site'&&validSite23(val))return '<a class="site23" href="'+E(val)+'" target="_blank" rel="noreferrer noopener">'+E(val)+' ↗</a>';
 return '<p class="copy23">'+E(val)+'</p>';
}
function tabs23(active,form=false){
 return '<div class="topics23" role="group" aria-label="Assuntos do briefing">'+sections23.map(([name,ico],i)=>
 '<button type="button" data-brand23="'+(form?'step':'topic')+i+'" aria-pressed="'+(i===active)+'">'+icon(ico)+name+'</button>').join('')+'</div>';
}
function brand(){
 const b=w.brand,st=state23(b);
 const initials=(b.name||'').trim().split(/\s+/).slice(0,2).map(s=>Array.from(s)[0]).join('').toUpperCase();
 const edit=admin?'<small>Consulta da equipe</small>':action23('begin',pencil23+(st.missing.length?'Completar briefing':'Editar briefing'),'main');
 return `<div class="brand23"><section class="cover23">
  <div class="identity23"><div class="avatar23">${E(initials)||icon('brand')}</div><div><small>PERFIL DA MARCA</small>
   <h2>${E(b.name||'Apresente sua marca')}</h2><div class="subtitle23">${E(w.plan)}${validColor23(b.color)?'<i style="background:'+b.color+'"></i>'+E(b.color.toUpperCase()):''}</div></div></div>
  <div class="progress23"><div><b>Briefing</b><span>${st.done} de 6 essenciais</span></div>
   <div class="meter23" aria-hidden="true">${essential23.map((n,i)=>'<i class="'+(i<st.done?'filled':'')+'"></i>').join('')}</div>
   <small>${st.missing.length?'Falta preencher · '+E(fields23[st.missing[0]][0]):'Informações essenciais preenchidas'}</small></div>
  ${edit}</section>
  <div class="body23"><section class="guide23"><div class="split"><h2>Guia da marca</h2>${action23('full',icon('review')+' Ver briefing completo','plain23')}</div>
  <div id="topics23">${tabs23(section23)}</div><div id="part23">${part23()}</div></section>
  <div><div id="hint23">${hint23()}</div><section class="paths23"><h3>Continue por aqui</h3>
   ${[['media','Biblioteca','Fotos, vídeos e logotipos'],['trail','Trilha do serviço','Próximas entregas e aprovações'],['cal','Calendário','Conteúdos por data e por rede']].map(([href,t,d])=>'<a href="#'+href+'">'+icon(href==='trail'?'review':href)+'<span><strong>'+t+'</strong><small>'+d+'</small></span>'+icon('arrow')+'</a>').join('')}</section></div>
  </div></div>`;
}
function hint23(){
 const [name,ico,keys,title,tip]=sections23[section23];
 const count=w.media.length;
 return '<section class="coach23"><div class="face23" aria-hidden="true"></div><small>FAÍSCA</small><h3>'+title+'</h3><p>'+tip+'</p>'+
 (section23===3?link('#media',count22(count,'arquivo na biblioteca','arquivos na biblioteca')+' ↗'):action23('example','Ver exemplo '+icon('arrow'),'story23'))+'</section>';
}
function part23(){
 const [name,ico,keys]=sections23[section23];
 return keys.map(n=>{
  const [label,hint,example,svg]=fields23[n];
  const modify=admin?'':'<button type="button" aria-label="Editar '+E(label)+'" data-brand23="field-'+n+'" class="pen23">'+pencil23+'<span>Editar</span></button>';
  return '<section class="answer23"><div class="glyph23">'+icon(svg)+'</div><div><div class="split"><h3>'+label+'</h3>'+modify+'</div>'+
   answer23(w.brand,n)+(!w.brand[n]?.trim()?'<small>'+hint+'</small>':'')+'</div></section>';
 }).join('')+(section23===3&&!admin?action23('field-notes',icon('media')+' Importar texto','upload23'):'');
}
function summary23(b){
 return sections23.map(([t,ico,keys])=>'<section class="read23"><h3>'+icon(ico)+t+'</h3>'+keys.map(n=>'<div><b>'+fields23[n][0]+'</b>'+answer23(b,n)+'</div>').join('')+'</section>').join('');
}
function input23(n,b){
 const [label,hint,example]=fields23[n],required=essential23.includes(n),limit=n==='name'?70:n==='color'?7:1400,def=n==='color'?'#f9941d':'',value=b[n]||def;
 const attr=' id="b23-'+n+'" name="'+n+'" aria-describedby="help23-'+n+'" maxlength="'+limit+'" '+(required?'required':'');
 const field=n==='color'?'<div class="picker23"><input aria-label="Escolher cor" type="color" id="tint23" value="'+(validColor23(value)?value:def)+'"><input '+attr+' value="'+E(value)+'" pattern="#[a-fA-F0-9]{6}" spellcheck="false"></div>':
 ['name','site'].includes(n)?'<input '+attr+' value="'+E(value)+'" type="'+(n==='site'?'url':'text')+'" placeholder="'+E(example)+'">':
 '<textarea '+attr+' rows="4" placeholder="Exemplo · '+E(example)+'">'+E(value)+'</textarea>';
 return '<div class="unit23"><label for="b23-'+n+'">'+label+(required?'':' <small>Opcional</small>')+'</label><p id="help23-'+n+'">'+hint+'</p>'+field+
 (n==='color'?'<small>'+example+'</small>':'<small class="counter23" id="counter-'+n+'">'+value.length+' / '+limit+'</small>')+'</div>';
}
function edit23(n){
 if(admin||!a||!w.active)return;
 const index=sectionOf23(n);
 const body='<form novalidate id="edit23" data-op="brand">'+tabs23(index,true)+
 sections23.map(([name,ico,keys],i)=>'<div class="group23" data-panel23="'+i+'" '+(index===i?'':'hidden')+'>'+
 keys.map(k=>input23(k,w.brand)).join('')+(i===3?importer23():'')+'</div>').join('')+
 '<div role="status" id="state23"></div><div class="footer23">'+action23('back','Voltar')+action23('next','Próximo '+icon('arrow'))+'<button type="submit" class="main">Salvar briefing</button></div></form>';
 modal('Editar briefing',body);
 const f=$('#edit23');
 f.dataset.owner=data.k;f.dataset.version=String(data.v);
 f.dataset.initial=JSON.stringify(values23(f));
 step23(index,n);
}
function values23(f){return Object.fromEntries(Object.keys(fields23).map(k=>[k,f.elements.namedItem(k).value]))}
function dirty23(f){return !!f&&JSON.stringify(values23(f))!==f.dataset.initial}
function status23(f){
 const st=state23(values23(f)),note=dirty23(f)?'Alterações ainda não salvas':'Nenhuma alteração pendente';
 $('#state23').textContent=st.label+' · '+note;
}
function step23(i,n){
 const f=$('#edit23');if(!f)return;
 f.dataset.step=i;
 f.querySelectorAll('[data-panel23]').forEach(el=>el.hidden=Number(el.dataset.panel23)!==i);
 f.querySelectorAll('.topics23 button').forEach((btn,j)=>btn.setAttribute('aria-pressed',String(i===j)));
 f.querySelector('[data-brand23=back]').hidden=i===0;
 f.querySelector('[data-brand23=next]').hidden=i===sections23.length-1;
 dlg.querySelector('.err').textContent='';
 status23(f);dlg.scrollTop=0;
 const focus=n?f.elements.namedItem(n):f.querySelector('[data-brand23=step'+i+']');
 focus.focus({preventScroll:true});
}
function keepBrand23(){
 if(!dlg.open||tab!=='brand'||!dirty23($('#edit23')))return false;
 if(busy||!window.confirm('Sair de Minha marca sem salvar as alterações?')){
  history.replaceState(null,'','#brand');return true;
 }
 return false;
}
function close23(){
 const f=$('#edit23');
 if(dirty23(f)&&!window.confirm('Descartar as alterações que ainda não foram salvas?'))return;
 dlg.close();
}
async function save23(f){
 if(admin||!a||f.id!=='edit23'||data.k!==f.dataset.owner||String(data.v)!==f.dataset.version)
  throw Error('O briefing mudou. Atualize a página antes de salvar.');
 const b=values23(f);
 for(const n of Object.keys(fields23)){
  b[n]=b[n].trim();
  const message=essential23.includes(n)&&!b[n]?'Preencha este campo para salvar o briefing.':
    n==='site'&&b.site&&!validSite23(b.site)?'Informe o endereço completo com https:// ou deixe o campo vazio.':
    n==='color'&&!validColor23(b.color)?'Use uma cor com seis dígitos, por exemplo #F9941D.':
    b[n].length>(n==='name'?70:1400)?'Reduza o texto antes de salvar.':'';
  if(message){step23(sectionOf23(n),n);const field=f.elements.namedItem(n);field.setCustomValidity(message);field.reportValidity();return}
 }
 if(!dirty23(f)&&state23(w.brand).done===6){dlg.close();return}
 const selected=Number(f.dataset.step);
 await api('brand',b);
 section23=selected;finish('Briefing salvo. A equipe já pode consultar as alterações.');
}
function importer23(){
 return '<section class="import23"><label for="import23">Importar texto de um arquivo</label><small>TXT ou Markdown em UTF-8, até 20 KB. O arquivo é lido neste navegador. Confira o texto antes de salvar.</small>'+
 '<input type="file" id="import23" accept=".txt,.md"><div id="preview23" hidden><label for="excerpt23">Revise ou recorte o trecho</label><textarea id="excerpt23"></textarea><div class="row">'+action23('append','Acrescentar às referências')+action23('replace','Substituir referências')+'</div></div><p id="importNote23" role="status"></p></section>';
}
async function import23(el){
 const preview=$('#preview23'),out=$('#importNote23'),file=el.files[0];
 preview.hidden=true;out.textContent='';
 if(!file)return;
 if(!/\.(txt|md)$/i.test(file.name)||file.size>20000){out.textContent='Selecione um TXT ou MD de até 20 KB.';return}
 try{
  const s=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()).trim();
  if(!el.isConnected||el.files[0]!==file)return;
  if(!s||s.includes('\x00'))throw Error();
  preview.querySelector('textarea').value=s;
  preview.hidden=false;
  out.textContent=s.length+' caracteres. As referências aceitam até 1.400 no total.';
 }catch{out.textContent='Use um arquivo de texto em UTF-8 com conteúdo legível.'}
}
function useText23(append){
 const dest=$('#b23-notes'),s=$('#excerpt23').value.trim(),out=$('#importNote23');
 const next=append&&dest.value.trim()?dest.value.trim()+'\n\n'+s:s;
 if(!s||next.length>1400){out.textContent='Selecione um trecho menor. O limite total é de 1.400 caracteres.';return}
 if(!append&&dest.value.trim()&&!window.confirm('Substituir as referências no rascunho? O briefing só muda ao salvar.'))return;
 dest.value=next;dest.dispatchEvent(new Event('input',{bubbles:true}));
 $('#preview23').hidden=true;$('#import23').value='';
 out.textContent='Trecho incluído no rascunho. Salve o briefing para confirmar.';dest.focus();
}
document.addEventListener('click',e=>{
 const el=e.target.closest('[data-brand23]');
 if(!el||busy||tab!=='brand'||!a)return;
 const op=el.dataset.brand23;
 if(op.startsWith('topic')){
  section23=Number(op.slice(5));
  $('#topics23').innerHTML=tabs23(section23);$('#part23').innerHTML=part23();$('#hint23').innerHTML=hint23();
  $('#topics23 [aria-pressed=true]').focus({preventScroll:true});return;
 }
 if(op==='full')return modal('Briefing completo',summary23(w.brand));
 if(op==='example'){
  const keys=sections23[section23][2];
  return modal('Exemplo · '+sections23[section23][0],'<p>Exemplo fictício para uma loja de móveis. Ele serve apenas como orientação.</p>'+
   keys.map(n=>'<section class="read23"><b>'+fields23[n][0]+'</b><p>'+E(n==='color'?'#F9941D':fields23[n][2])+'</p></section>').join(''));
 }
 if(admin)return;
 if(op==='begin')return edit23(state23(w.brand).missing[0]||sections23[section23][2][0]);
 if(op.startsWith('field-'))return edit23(op.slice(6));
 const f=$('#edit23');
 if(!f)return;
 if(op.startsWith('step'))return step23(Number(op.slice(4)));
 if(op==='back'||op==='next')return step23(Number(f.dataset.step)+(op==='back'?-1:1));
 if(['append','replace'].includes(op))return useText23(op==='append');
});
document.addEventListener('input',e=>{
 const t=e.target,f=t.closest('#edit23');if(!f)return;
 if(t.id==='tint23')f.elements.namedItem('color').value=t.value;
 if(t.name==='color'&&validColor23(t.value))$('#tint23').value=t.value;
 if(t.name&&Object.hasOwn(fields23,t.name)){
  const c=$('#counter-'+t.name);if(c)c.textContent=t.value.length+' / '+t.maxLength;
 }
 if(t.setCustomValidity)t.setCustomValidity('');
 if(t.id==='tint23')f.elements.namedItem('color').setCustomValidity('');
 status23(f);
});
document.addEventListener('change',e=>{if(e.target.id==='import23')import23(e.target)});
dlg.addEventListener('cancel',e=>{
 if($('#edit23')){e.preventDefault();if(!busy)close23()}
});
dlg.addEventListener('close',()=>{if(!dlg.open&&$('#edit23'))dlg.replaceChildren()});
window.addEventListener('beforeunload',e=>{
 if(dlg.open&&dirty23($('#edit23'))){e.preventDefault();e.returnValue=''}
});
