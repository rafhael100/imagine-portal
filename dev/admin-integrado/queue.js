// O servidor continua decidindo a situação e as ações permitidas.
function imQueueGuide(){
 const n=db26.ticket.filter(t=>t.status==='open'&&!t.owner).length;
 const lead=n===0?'Como acompanhar uma implantação':n===1?'1 implantação sem responsável':n+' implantações sem responsável';
 return `<details class="im-start"><summary>${lead}<span>Guia da fila</span></summary>[[IM_GUIDE]]
 <ol><li><b>Organize</b>Defina responsável e prazo.</li><li><b>Prepare</b>Confira os dados e configure os agentes.</li><li><b>Entregue</b>Envie para revisão e aguarde o aceite.</li></ol></details>`;
}

function imNext(item,short){
 const map={
  open:item.owner?['Iniciar preparação','Confira os dados. Se estiverem completos, selecione Iniciar preparação. Caso falte algo, peça as informações ao cliente.']:
                  ['Definir responsável e prazo','Escolha quem vai preparar os agentes e informe o prazo. Depois de salvar, você poderá iniciar a preparação.'],
  doing:['Preparar os agentes','Confira as instruções de cada agente. Quando terminar, registre a entrega para revisão do cliente.'],
  waiting:['Aguardar informações','Confira o histórico. A preparação pode continuar quando o cliente responder.'],
  review:['Aguardar o aceite','A entrega está com o cliente. Acompanhe o aceite ou um pedido de ajustes.'],
  done:['Concluída','A implantação terminou. Consulte os registros no histórico.'],
  cancelled:['Cancelada','Esta solicitação foi encerrada. O histórico continua disponível.']
 };
 const [step,help]=Object.hasOwn(map,item.status)?map[item.status]:['Conferir o histórico','Revise os registros do protocolo.'];
 const label=['cancelled','done'].includes(item.status)?'Situação':'Próximo passo';
 return short?`<div class="im-step"><small>${label}</small><strong>${step}</strong></div>`:
   `<section class="im-advice"><small>${label}</small><h2>${step}</h2><p>${help}</p></section>`;
}

function imFilters(){
 if(!staff26)return;
 const selector=document.getElementById('filter26');
 if(!selector)return;
 for(const item of document.querySelectorAll('.stats26 [data-do="filterStatus"]')){
  item.setAttribute('aria-pressed',String(selector.value===item.dataset.id));
 }
}
