// Fully intercepted fixture against the templates compiled by Imagine Conta Dev.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path');
const dir=process.argv[2]||'qa';
const sample={
 name:'Estúdio Horizonte',site:'',color:'#f9941d',
 offer:'Planejamos móveis para casas e apartamentos. Medimos o espaço, apresentamos as opções de acabamento e acompanhamos a instalação de cada peça.',
 public:'Famílias que acabaram de se mudar e precisam aproveitar o espaço de um apartamento compacto sem abrir mão do conforto.',
 goal:'Pedir uma avaliação pelo WhatsApp com fotos do ambiente e as medidas disponíveis.',
 tone:'Próximo e direto. “Vamos aproveitar esse espaço?”',avoid:'Não prometer prazos antes de medir o ambiente.',notes:'Catálogo de exemplo'
};
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-gpu']});
 try{
 for(const [width,admin,empty] of [[1440,false,false],[1280,true,false],[1024,false,false],[768,false,true],[390,false,false],[360,true,false],[320,false,true]]){
  const page=await browser.newPage({viewport:{width,height:960},timezoneId:'America/Sao_Paulo'});
  const calls=[],errors=[];
  const data={v:1,k:'example',a:{csrf:'demo',name:'Teste',acl:[],admin},companies:[{k:'example',name:'Exemplo'}],
   w:{active:true,enabled:true,brand:empty?{}:{...sample},media:[],posts:[],ai:[],plan:'Premium',end:'2027-02-01'}};
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(3800);
  let conflict=false;
  await page.route('**/*',r=>{
   const req=r.request(),u=new URL(req.url());
   if(u.origin!=='https://local.invalid')return r.abort();
   if(u.pathname==='/social/')return r.fulfill({path:path.join(dir,admin?'admin.html':'client.html'),contentType:'text/html; charset=utf-8'});
   if(u.pathname!=='/social/api')return r.abort();
   const b=req.postDataJSON();if(b.op==='init')return r.fulfill({json:data});
   calls.push(b);if(conflict)return r.fulfill({status:409,json:{error:'Atualize a página.'}});
   data.w.brand=Object.fromEntries(Object.keys(sample).map(k=>[k,b[k]]));data.v++;return r.fulfill({json:data});
  });
  const go=k=>page.locator('[data-brand23="'+k+'"]').first().click();
  const overflow=async()=>assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('dialog[open]')].every(x=>x.scrollWidth<=x.clientWidth+1)));
  const exit=()=>page.locator('dialog .close').click();
  const save=()=>page.locator('#edit23 [type=submit]').click();
  await page.goto('https://local.invalid/social/#brand');await page.locator('.cover23').waitFor();
  assert.equal(await page.locator('.filled').count(),empty?0:6);
  if(process.env.QA_SHOTS)await page.screenshot({path:path.join(dir,'brand'+width+'.png'),fullPage:true});
  for(const n of [1,2,3,0]){await go('topic'+n);await overflow()}
  await go('example');await exit();await go('full');assert.equal(await page.locator('.read23').count(),4);await exit();
  if(admin){
   assert.equal(await page.locator('.pen23,[data-brand23=begin],#edit23').count(),0);
  }else{
   await go('field-offer');await overflow();
   if(process.env.QA_SHOTS)await page.screenshot({path:path.join(dir,'edit'+width+'.png')});
   await page.fill('#b23-offer','Nova oferta <img src=x onerror=alert(1)>');
   await go('step3');await overflow();
   const upload=async(s,name='demo.txt')=>{
    await page.setInputFiles('#import23',{name,mimeType:'text/plain',buffer:Buffer.from(s)});
   };
   await upload('X'.repeat(20001));await page.getByText('Selecione um TXT',{exact:false}).waitFor();
   await upload('X'.repeat(1401));await go('append');await page.getByText('Selecione um trecho',{exact:false}).waitFor();
   assert.equal(await page.inputValue('#b23-notes'),empty?'':sample.notes);
   await upload('Referência fictícia','texto.md');await page.waitForFunction(()=>document.querySelector('#excerpt23').value==='Referência fictícia');
   await go('append');assert.ok((await page.inputValue('#b23-notes')).endsWith('Referência fictícia'));
   assert.equal(calls.length,0);
   if(empty){
    await save();assert.equal(calls.length,0);await page.locator('#b23-public').waitFor();
    for(const field of ['public','goal'])await page.fill('#b23-'+field,sample[field]);
    await go('step1');await page.fill('#b23-tone',sample.tone);
   }
   await go('step2');await overflow();if(empty)await page.fill('#b23-name',sample.name);
   await page.fill('#b23-site','http://example.invalid');await save();assert.equal(calls.length,0);
   await page.fill('#b23-site','https://example.invalid');
   await page.fill('#b23-color','#234567');assert.equal(await page.inputValue('#tint23'),'#234567');
   if(width===1440){
    conflict=true;await save();await page.locator('dialog .err').getByText('Atualize a página.').waitFor();
    assert.equal(await page.inputValue('#b23-color'),'#234567');conflict=false;
   }
   await save();await page.locator('dialog').waitFor({state:'hidden'});
   assert.equal(calls.length,width===1440?2:1);const b=calls.at(-1);
   assert.equal(b.op,'brand');assert.equal(b.csrf,'demo');assert.equal(b.k,'example');assert.equal(b.v,1);
   assert.equal(b.tone,sample.tone);assert.equal(b.public,sample.public);assert.equal(b.goal,sample.goal);
   assert.equal(b.notes,(empty?'':sample.notes+'\n\n')+'Referência fictícia');
   await go('topic0');assert.equal(await page.locator('.copy23 img').count(),0);
   assert.ok((await page.locator('.copy23').first().innerText()).includes('<img'));
   assert.equal(await page.locator('.filled').count(),6);
   await go('begin');await page.fill('#b23-offer','Descartar teste');
   page.once('dialog',dialog=>dialog.dismiss());await exit();assert.equal(await page.locator('dialog[open]').count(),1);
   page.once('dialog',dialog=>dialog.accept());await exit();await page.locator('dialog').waitFor({state:'hidden'});
  }
  if(admin)assert.equal(calls.length,0);assert.deepEqual(errors,[]);await overflow();
  console.log(width,admin?'admin':empty?'new':'existing','OK');await page.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
