// O envio é uma escolha do titular no compartilhamento nativo. A abertura não é um recibo.
function pair21(){
 const b=w.review21;
 if(!b?.enabled||admin)return '';
 const note=b.paired?'Celular vinculado. Você pode aprovar no WhatsApp ou continuar usando o Portal.':b.link?'Envie a mensagem pronta pelo celular de teste até '+stamp(b.until)+'. Atualize após a confirmação.':'Vincule uma vez o WhatsApp autorizado para receber pedidos de aprovação. A vinculação não aprova nenhuma peça.';
 return panel('Decidir pelo WhatsApp','<p>'+E(note)+'</p><div class="actions">'+(b.link?'<a class="btn main" rel="noreferrer noopener" target="_blank" href="'+E(b.link)+'">Abrir WhatsApp</a>':'')+
 (b.paired||b.link?btn('waUnlink','Desvincular'):btn('waPair','Vincular WhatsApp','','main'))+'</div>')
}
function bindForm21(op){
 const remove=op==='waUnlink';
 const phone=remove?'':'<label>WhatsApp de teste com DDD<input type="tel" inputmode="tel" name="mobile" autocomplete="tel" maxlength="24" required></label>';
 modal(remove?'Remover vínculo':'Vincular celular autorizado',form(op,phone+check('confirm','yes',remove?'Encerrar os códigos de teste, desativar os pedidos em aberto e remover este vínculo.':'Autorizo usar as respostas deste celular para aprovar versões ou pedir ajustes. Os códigos de origem que eu enviar podem criar oportunidades fictícias no CRM Dev. Posso retirar o vínculo aqui.'),remove?'Desvincular':'Gerar link de 10 minutos'))
}
function queue21(p){
 const info=w.review21;if(!info?.enabled)return '';
 const q=info.items[p.id],ready=p.status==='Em aprovação'&&!p.portalState;
 if(!q&&!ready)return '';
 const explain=q?({accepted:'Aprovação expressa pelo WhatsApp registrada para esta versão.',changes:'O cliente pediu ajustes pelo WhatsApp.',waiting:'Pedido preparado. Aguardando confirmação até '+stamp(q.until)+'.',expired:'Pedido encerrado. Para enviar novamente, revise a peça e salve uma nova versão.'})[q.state]:info.paired?'O celular já está vinculado. Cada versão tem uma confirmação própria.':'Vincule o celular na área do cliente em Aprovações. A decisão pelo Portal continua disponível.';
 const button=ready&&info.manager?btn('waPreview',q?.text?'Artes e mensagem':'Prévia no WhatsApp',p.id):'';
 return panel('Aprovação pelo WhatsApp','<p>'+E(explain)+'</p>'+button)
}
let packet21=null;
async function waPreview21(id){
 packet21=null;
 const p=get(id),info=w.review21;
 if(!p||!info?.manager||p.status!=='Em aprovação'||p.portalState)throw Error('Confira a versão atual.');
 const q=info.items[p.id],ready=info.paired&&!q&&p.media.length&&p.at>now();
 const preview='<div class="preview21"><small>PRÉVIA · '+E(p.format)+' · v'+p.rev+'</small><h3>'+E(p.title)+'</h3>'+p.media.map(i=>media(file(i))).join('')+'<p>'+E(p.text)+'</p><b>'+E(net21(p).join(' e '))+' · '+short(p.at)+' (Brasília)</b></div>';
 const prep=ready?form('waReview',check('confirm','yes','Gerar pedido para esta versão, com as artes, a legenda, as redes e o horário exibidos. Não envia mensagens.'),'Preparar pedido',id):note('Somente visualização. Confira o vínculo do cliente, as mídias e o horário.');
 modal('Conferir pedido de aprovação',preview+(q?.text?'<div id="packet21">Conferindo os arquivos…</div>':prep));
 hydrate();
 if(!q?.text)return;
 const company=data.k,version=data.v,files=[];
 for(const [i,mid] of p.media.entries()){
  const [mime,hash,length]=q.files[i];
  if(!cache.has(mid))throw Error('Não foi possível carregar a arte.');
  const binary=await (await fetch(await cache.get(mid))).arrayBuffer();
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',binary)),x=>x.toString(16).padStart(2,'0')).join('');
  if(binary.byteLength!==length||digest!==hash)throw Error('Arquivo alterado. Reabra a publicação.');
  files.push(new File([binary],'Social-v'+p.rev+'-'+String(i+1).padStart(2,'0')+'.'+mime.split('/')[1],{type:mime}))
 }
 if(!dlg.open||!$('#packet21')||company!==data.k||version!==data.v)return;
 packet21={id,company,version,files,text:q.text,until:q.until};
 const native=navigator.canShare?.({files,text:q.text});
 $('#packet21').innerHTML='<label>Mensagem completa<textarea readonly rows="8">'+E(q.text)+'</textarea></label><p>Selecione o WhatsApp e confira o destinatário antes de enviar. Se a mensagem não acompanhar as artes, copie o texto e envie na mesma conversa.</p><div class="actions">'+
 (native?btn('waShare','Compartilhar artes e texto',id,'main'):'<small>Neste navegador, baixe as artes e copie a mensagem para o WhatsApp.</small>')+
 btn('waCopy','Copiar mensagem',id)+p.media.map((m,i)=>btn('download','Baixar arquivo '+(i+1),m)).join('')+'</div>';
}
async function share21(op,id){
 const q=packet21;
 if(!dlg.open||!q||q.company!==data.k||q.version!==data.v||q.id!==id||Date.now()>=q.until*1000)throw Error('Atualize e confira a versão antes de compartilhar.');
 if(op==='waCopy'){await navigator.clipboard.writeText(q.text);return info('Mensagem copiada. Confira também os arquivos.')}
 try{await navigator.share({files:q.files,text:q.text});info('A entrega e o aceite ainda dependem do destinatário.')}
 catch(err){if(err.name!=='AbortError')throw Error('Use os botões para baixar as artes e copiar o texto.')}
}
dlg.addEventListener('close',()=>{packet21=null});
