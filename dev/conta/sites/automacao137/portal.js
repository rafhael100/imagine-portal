function project137(x){
 const p=x.site137,rev=x.stage==='review',finished=x.stage==='done';
 const fields=p.labels.map(([label,cap],i)=>{
   const props='name="answer" '+([1,4].includes(i)?'':'required ')+'maxlength="'+cap+'"';
   const value=e(p.values[i]);
   const item=[2,3,8].includes(i)?'<textarea '+props+' rows="4">'+value+'</textarea>':
     '<input type="'+([5,7].includes(i)?'email':'text')+'" '+props+' value="'+value+'">';
   return '<label>'+e(label)+item+'</label>';
 }).join('');
 const form=(act,inside,btn)=>'<form data-form="service83" data-site137="1" data-act83="'+act+'" data-num="'+e(x.num)+'" data-rev="'+x.rev+'" data-ver="'+p.ver+'" data-hash="'+e(p.hash)+'">'+inside+'<button class="dark">'+e(btn)+'</button></form>';
 const build=form(rev?'revise':'brief','<p>O Faísca organiza as páginas a partir destas informações públicas. Se preferir, deixe o título e o botão em branco para usar a sugestão automática. A versão do Dev usa apenas e-mail para contato.</p>'+fields,rev?'Gerar versão ajustada':'Gerar meu site');
 const pages=p.pages?'<div class="btns">'+Object.entries(p.pages).map(([key,url])=>'<a class="btn dark" href="'+e(url)+'" target="_blank" rel="noopener noreferrer">'+({inicio:'Abrir site',servicos:'Serviços',contato:'Contato'})[key]+' ↗</a>').join('')+'</div>':'';
 const approve=form('approve','<label class="check"><input required name="agree" type="checkbox">Revisei as páginas e aprovo a versão '+p.ver+' para entrega privada no Portal Dev.</label>','Aprovar esta versão');
 const next=finished?'<p>Seu site está disponível nesta conta. A entrega de homologação não publica o site no seu domínio.</p>':
   rev?'<p>Confira as páginas antes da aprovação. Você pode alterar as informações e gerar uma nova versão.</p>'+approve+'<details><summary>Solicitar ajustes</summary>'+build+'</details>':build;
 const title=finished?'Site entregue no Dev':rev?'Sua prévia está pronta':'Vamos preparar o seu site';
 const history=x.events.map(t=>'<div class="step83"><small>'+stamp83(t.at)+' · '+e(t.actor)+'</small>'+e(t.note)+'</div>').join('');
 shell('<div class="section">'+back83()+head(e(x.num)+' · '+p.kind,title,p.ver?'Versão '+p.ver:'Briefing do projeto')+
  '<div class="cols"><div class="stack">'+panel83('<div class="cap83">Imagine Sites · Faísca</div>'+pages+next)+'</div><div class="stack">'+panel83('<h2>Seu contrato</h2>'+link('#contrato/'+x.num,'Consultar contrato')+link('/financeiro/','Financeiro'))+panel83('<h2>Histórico do projeto</h2>'+history)+'</div></div></div>');
}
async function submit137(f,b){
 const a=f.dataset,s=serial;
 const res=await rpc83(a.act83,{num:a.num,rev:Number(a.rev),ver137:Number(a.ver),hash137:a.hash,
    values:b.getAll('answer'),confirmed:b.has('agree')});
 if(s===serial)service83(res);
}
