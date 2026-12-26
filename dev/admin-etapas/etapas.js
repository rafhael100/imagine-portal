// Formulário do Imagine Admin integrado. A senha não passa para a tela seguinte.
let proofAdminDev='', busyAdminDev=false, expiresAdminDev=0;
function adminFormDev(){
 const second=!!proofAdminDev;
 const header=second?'Confirme seu acesso':'Entrar na administração';
 const detail=second?'Abra seu aplicativo autenticador e digite o código de seis dígitos. O titular usa o autenticador da administração do WhatsApp.':'Use seu e-mail e a senha da equipe Imagine. Em seguida, vamos pedir o código do autenticador.';
 const fields=second?otp:field('email','E-mail','email','','autocomplete="username" maxlength="180" autocapitalize="none"')+
   field('password','Senha','password','','autocomplete="current-password"');
 const others=second?btn('adminReturnDev','Voltar ao login','flat change'):
   `<div class="extra">${btn('key','Usar chave de acesso','flat')}<div class="row">${btn('setup','Ativar convite','flat')}${btn('recover','Esqueci a senha','flat')}</div>
   <small>${link('/via-conta/administracao','Acesso técnico dos Agentes','flat')}</small></div>`;
 return `<section class="signin" data-etapa="${second?2:1}" aria-labelledby="adminHeadingDev">
    <div><div class="phase"><span class="tag orange">Ambiente Dev</span><span>Etapa ${second?2:1} de 2</span></div>
      <div class="bars" aria-hidden="true"><span class="complete"></span><span class="${second?'complete':''}"></span></div></div>
    <div><h2 id="adminHeadingDev">${header}</h2><p id="adminHintDev">${detail}</p></div>
    <form id="login" method="post" action="/imagine-admin/" aria-describedby="adminHintDev">
      ${fields}<p class="inlineErr" role="alert" id="adminErrorDev" hidden></p>
      <button class="primary" type="submit">${second?'Confirmar e entrar':'Continuar'}${ico('next')}</button>
    </form>${others}</section>`;
}
function adminErrorDev(message){
 const out=$('#adminErrorDev');
 if(out){out.textContent=message;out.hidden=false}
}
function resetAdminDev(message=''){
 clearTimeout(expiresAdminDev);
 proofAdminDev='';
 mode='access';
 login();
 adminErrorDev(message);
 $('#login [name=email]')?.focus();
}
function lockAdminDev(busy){
 busyAdminDev=busy;
 const section=$('[data-etapa]');
 if(!section)return;
 section.setAttribute('aria-busy',String(busy));
 for(const el of section.querySelectorAll('input,button'))el.disabled=busy;
}
async function returnAdminDev(){
 if(busyAdminDev||!proofAdminDev)return;
 lockAdminDev(true);
 clearTimeout(expiresAdminDev);
 try{await api('adminCancelDev',{proof:proofAdminDev})}
 catch{/* O prazo da prova é controlado também pelo servidor. */}
 finally{lockAdminDev(false);resetAdminDev()}
}
async function submitAdminDev(x){
 if(busyAdminDev)return;
 const second=!!proofAdminDev;
 const err=$('#adminErrorDev');
 if(err)err.hidden=true;
 lockAdminDev(true);
 clearTimeout(expiresAdminDev);
 try{
  if(second){
   const result=await api('adminCodeDev',{proof:proofAdminDev,code:x.code});
   if(result.ok!==true)throw Error();
   proofAdminDev='';
   return start()
  }
  const reply=await api('adminPasswordDev',{email:x.email,password:x.password});
  delete x.password;
  if(!/^[0-9a-f]{64}$/.test(reply.proof)||reply.expiresIn!==180)throw Error();
  proofAdminDev=reply.proof;
  login();
  expiresAdminDev=setTimeout(()=>resetAdminDev('O prazo do código terminou. Entre de novo.'),reply.expiresIn*1000);
 }catch(error){
  const limited=String(error.message||'').startsWith('Muitas tentativas');
  if(second||proofAdminDev){
   resetAdminDev(limited?error.message:'Código incorreto ou prazo encerrado. Entre de novo e use um código novo.');
  }else{
   adminErrorDev(limited?error.message:'Não foi possível validar o acesso. Confira o e-mail e a senha e tente novamente.');
  }
 }finally{
  delete x.password;
  delete x.code;
  lockAdminDev(false);
  if(proofAdminDev)$('#login [name=code]')?.focus();
  else if(!second)$('#login [name=password]')?.focus()
 }
}
