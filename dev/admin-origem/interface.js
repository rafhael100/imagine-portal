// A sessão auxiliar é emitida na origem nativa por ida e volta com prova única.
if(location.origin==='https://admin-dev.imaginecomunica.com.br' && user){
 const pending='voltaAdmin110';
 if(data.vincular110){
   const dest=new URLSearchParams(location.search).get('abrir');
   const route=dest && Object.hasOwn(data.projects,dest) && /^[a-z]{2,24}$/.test(dest)?dest:'inicio';
   try{
     if(/^#(security|people|audit|grid)$/.test(location.hash))sessionStorage.setItem(pending,location.hash);
   }catch{}
   return location.replace('https://agents-dev.imaginecomunica.com.br/imagine-admin/?vincular110='+route);
 }
 try{
   const fragment=sessionStorage.getItem(pending);
   sessionStorage.removeItem(pending);
   if(!location.search && !location.hash && /^#(security|people|audit|grid)$/.test(fragment))history.replaceState(null,'',fragment);
 }catch{}
}
