if(project==='portal' && can('consultar') && can('aprovar')){
 const fc=document.createElement('article');
 fc.id='fcStats';main.prepend(fc);
 fc.innerHTML='<div class="row"><div><b>Conheça com o Faísca</b><small>Interesse nos produtos · Últimos 30 dias</small></div><button type="button">Ver indicadores</button></div><div class="fcReport" role="status"></div>';
 const link=fc.querySelector('button'),box=fc.querySelector('.fcReport');
 link.onclick=async()=>{
  if(box.querySelector('table')){box.replaceChildren();link.textContent='Ver indicadores';return}
  link.disabled=true;box.textContent='Consultando…';
  try{
    const z=await c49('indicadoresFaisca',{});
    const cols={name:'Produto',clients:'Empresas',open:'Visitas',start:'Guiadas',explore:'Livres',complete:'Concluídas',interest:'Ação mais usada',plans:'Planos',cart:'Carrinhos',abandoned:'Sem pagamento 24h+',paid:'Pedidos pagos',complementary:'Interesse complementar'};
    const tbl=document.createElement('table');
    const tr=tbl.createTHead().insertRow();
    for(const title of Object.values(cols)){const th=document.createElement('th');th.scope='col';th.textContent=title;tr.append(th)}
    const tb=tbl.createTBody();
    for(const row of z.rows){const line=tb.insertRow();for(const key of Object.keys(cols))line.insertCell().textContent=row[key]}
    const note=document.createElement('p');
    note.textContent='Empresas distintas por produto. Cada abertura conta uma visita. Completar exige ver todas as etapas. Pedidos pagos exigem o mesmo carrinho e produto. Sem pagamento após 24 horas indica possível abandono. Interesse complementar conta empresas com outro contrato que viram os planos.';
    box.replaceChildren(note,tbl);link.textContent='Recolher';
  }catch{box.textContent='Não foi possível consultar os indicadores agora.'}
  finally{link.disabled=false}
 };
}
