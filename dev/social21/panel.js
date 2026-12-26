function labPanel2(){
 const f=w.labV2;if(!f)return '';
 const live=Object.values(f.sources).filter(r=>r.status==='active').length;
 const data=Object.entries(f.stats[month]||{}),sum=k=>data.reduce((s,[,r])=>s+r[k],0);
 const noteStatus={off:'Desligada',waiting:'Aguardando uma fonte ativa',idle:'Aguardando primeira verificação',ok:'Sincronização concluída',retry:'Nova tentativa automática',whatsapp:'WhatsApp indisponível',crm:'CRM indisponível',limit:'Limite do piloto atingido'};
 noteStatus.pairing='Vincule o celular de teste em Aprovações';
 const message=!f.enabled?'A conexão do piloto ainda não está habilitada.':!live?'O código de cada rede começa a valer quando a equipe confirma a publicação na Meta.':f.status==='limit'?'Confira a capacidade do CRM antes de adicionar outras oportunidades.':f.status==='ok'?'As etapas acompanham o Kanban do CRM. Atualize a página para consultar as mudanças.':'A consulta roda a cada 90 segundos. A última leitura válida permanece visível.';
 const totals=[['Conversas',sum('total')],['Em qualificação',sum('new')],['Qualificadas',sum('qualified')],['Em proposta',sum('proposal')],['Ganhas',sum('won')],['Perdidas',sum('lost')]];
 const conversion=data.length?'<p>Conversão em vendas · <b>'+svPercent(sum('won'),sum('total'))+'</b> das conversas do piloto</p>':'';
 const aggregate=w.valor.cash&&sum('won')?'<p><b>Valor fictício ganho　'+money(sum('value'))+'</b></p>':'';
 const breakdown=list(data.sort((a,b)=>b[1].won-a[1].won||b[1].total-a[1].total),([key,z])=>{
  const r=w.valor.agenda[key];
  return '<div class="lvline"><div><b>'+E(r.title)+'</b><small>'+E(r.network)+' · v'+r.version+'</small></div><div>'+z.total+(z.total===1?' conversa':' conversas')+' · '+z.won+(z.won===1?' ganha':' ganhas')+(w.valor.cash&&z.won?' · '+money(z.value):'')+'</div></div>'
 },'Nenhuma conversa com origem confirmada neste mês.');
 return '<section class="lv" data-lab="2"><div class="lvhead"><span>PILOTO DEV　 /　 '+month.split('-').reverse().join('/')+'</span><b>'+E(f.enabled?noteStatus[f.status]:noteStatus.off)+'</b></div><h3>Do WhatsApp ao CRM</h3><p>Resultados de teste, excluídos da receita e das metas reais. Cada conversa conta uma vez, no mês de entrada e na etapa atual do CRM.</p><div class="lvstats">'+totals.map(([name,n])=>'<div><small>'+E(name)+'</small><strong>'+(data.length?n:'—')+'</strong></div>').join('')+'</div>'+conversion+aggregate+breakdown+'<div class="lvinfo">'+live+(live===1?' código ativo':' códigos ativos')+(f.checked?' · Última verificação em '+stamp(f.checked):'')+'</div><p>'+E(message)+'</p>'+(f.manage?'<p>Abra a peça em Comprovantes por rede para gerar um link de teste.</p>':'')+'</section>'
}
function labSlot2(key,r,post){
 const f=w.labV2;if(!f?.manage)return '';
 const rec=f.sources[key],suffix=post.id+'|'+r.network;
 if(!rec)return r.state==='failed'?'':btn('svLink','Criar link de teste · '+E(r.network),suffix);
 const labels={pending:'Aguardando o comprovante da publicação',active:'Código ativo',expired:'Janela de 30 dias encerrada',stopped:'Código encerrado'};
 const txt='IMAGINE '+rec.marker;
 return '<div class="lvsource"><b>'+E(r.network)+' · '+labels[rec.status]+'</b>'+(rec.marker?'<p>Somente no número de teste da Imagine. Valor fictício por oportunidade de '+money(rec.price)+'.</p><label>Link para copiar<input readonly value="'+E('https://wa.me/'+w.labV2.phone+'?text='+encodeURIComponent(txt))+'"></label><small>Mensagem exata · '+E(txt)+'</small><div class="actions">'+btn('lvCopy','Copiar link',key)+btn('svStop','Encerrar código',suffix)+'</div>':'')+'</div>';
}
function labDetail2(p){
 const f=w.labV2;if(!f?.manage)return '';
 const body=Object.entries(w.valor.agenda).filter(([,r])=>r.post===p.id&&r.version===p.rev).map(([key,r])=>labSlot2(key,r,p)).join('');
 return body?'<section class="lv"><div class="lvhead"><span>HOMOLOGAÇÃO · WHATSAPP E CRM</span></div><h3>Origem da conversa</h3><p>Este controle não muda o post nem envia mensagens. Apenas o primeiro código enviado pelo contato de teste pode gerar uma oportunidade.</p>'+body+'</section>':'';
}
function labForm2(op,id){
 const [pid,network]=id.split('|'),p=get(pid);
 if(!p||!w.labV2?.manage||!['Instagram','Facebook'].includes(network))throw Error('Acesso restrito ao titular da homologação.');
 const linkMode=op==='svLink';
 return modal(linkMode?'Link de teste do WhatsApp':'Encerrar o código',form(op,'<p>'+E(p.title)+' · '+E(network)+' · v'+p.rev+'</p><input type="hidden" name="network" value="'+E(network)+'">'+(linkMode?field('amount','Valor fictício por oportunidade em R$','0,00','text',14)+note('O código terá validade de 30 dias a partir da ativação com comprovante da Meta. A primeira mensagem elegível pode criar uma oportunidade de teste no CRM.'):note('A leitura desta origem será interrompida. Os registros anteriores permanecerão no piloto.'))+check('confirm','yes',linkMode?'Confirmo o uso exclusivo no piloto fictício do CRM Dev.':'Confirmo o encerramento deste código.'),linkMode?'Gerar link':'Encerrar',pid));
}
async function copyLab2(key){
 const z=w.labV2?.sources[key];
 if(!w.labV2?.manage||!z?.marker)return;
 try{await navigator.clipboard.writeText('https://wa.me/'+w.labV2.phone+'?text='+encodeURIComponent('IMAGINE '+z.marker));info('Link de teste copiado.')}
 catch{info('Selecione e copie o link no campo acima.')}
}
