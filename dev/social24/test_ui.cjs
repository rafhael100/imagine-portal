const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path');
const dir=process.argv[2]||'qa';
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-gpu']});
 try{
 for(const [width,admin,mode] of [[1440,false,'ig'],[1280,true,'ig'],[1024,false,'empty'],[768,false,'expired'],[390,false,'ig'],[360,true,'empty'],[320,false,'noig']]){
  const p=await b.newPage({viewport:{width,height:990},timezoneId:'America/Sao_Paulo'});
  const errors=[],calls=[];p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(4200);
  const now=Date.parse('2026-12-25T22:00:00-03:00')/1000;
  await p.clock.setFixedTime(new Date(now*1000));
  const pages=[{id:'333344440000',name:'Estúdio Horizonte',ig:''},{id:'222255550000',name:'Estúdio Horizonte',ig:'1780000000001'}];
  const data={k:'demo',a:{admin,name:'Equipe',acl:['aprovar'],csrf:'test'},companies:[{k:'demo',name:'Teste'}],v:1,
   w:{active:true,enabled:true,plan:'Premium',brand:{name:'Estúdio Horizonte'},posts:[],ai:[],media:[],channels24:{google:{},linkedin:{}},
    meta:mode==='empty'?{}:{exp:now+(mode==='expired'?-999:2*86400),pages},syncTime:now-37000,target:mode==='noig'?pages[0].id:pages[1].id}};
  if(admin)data.w.channels24.google.request={stage:'requested',name:'Loja Exemplo',place:'Recife',note:'',at:now};
  await p.route('**/*',r=>{
   const req=r.request(),u=new URL(req.url());if(u.origin!=='https://local.invalid')return r.abort();
   if(['/social/','/social/retorno'].includes(u.pathname))return r.fulfill({path:path.join(dir,admin?'admin.html':'client.html'),contentType:'text/html; charset=utf-8'});
   if(u.pathname!=='/social/api')return r.abort();
   const x=req.postDataJSON();
   if(x.op!=='init'){
    calls.push(x);
    if(x.op==='callback24'){
     if(x.cancelled)return r.fulfill({status:409,json:{error:'Consentimento cancelado.'}});
     data.w.channels24[x.id].choices=[{name:'Empresa fictícia',key:'55',place:''}];
     data.w.channels24[x.id].limit=now+300;
     return r.fulfill({json:data})
    }
    if(x.op!=='request24')return r.abort();
    data.w.channels24[x.id].request={stage:'requested',name:x.destination,place:x.location,at:now,note:''};
   }
   return r.fulfill({json:data});
  });
  const common={version:1,published:'2026-12-24',state:'live',at:'2026-12-24T08:00',target:pages[1].id,network:'Facebook',title:'Exemplo de aplicação',url:'https://www.facebook.com/teste/posts/123'};
  data.w.valor={agenda:{ok:common,old:{...common,target:pages[0].id,title:'Outra página'},scheduled:{...common,title:'Post pendente',state:'planned',published:'',at:'2026-12-28T08:00'},ig:{...common,network:'Instagram',title:'Outra rede'},bad:{...common,title:'Sem endereço',url:'https://example.invalid/'}}};
  const click=op=>p.locator('[data-a="'+op+'"]').first().click();
  const check=async()=>assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1||Array.from(document.querySelectorAll('dialog[open]')).some(d=>d.scrollWidth>d.clientWidth+1)),false);
  await p.goto('https://local.invalid/social/#nets');await p.locator('.top24').waitFor();await check();
  assert.equal(await p.locator('.tile24').count(),4);
  if(process.env.QA_SHOTS)await p.screenshot({path:path.join(dir,'nets'+width+'.png'),fullPage:true});
  await click('help24');await check();await click('close');
  if(admin){
   assert.equal(await p.locator('[data-a=sync],[data-a=begin24],[data-a=request24],[data-a=target],[data-a=drop]').count(),0);
   await click('triage24');await click('close');
  }else{
   if(mode==='ig'){
    assert.equal(await p.locator('.tile24 .ok').count(),2);
    assert.equal(await p.locator('.dest24.current24 .status24.ok').count(),1);
    await click('results24');await check();
    assert.equal(await p.locator('dialog .open21').count(),1);
    const msg=await p.locator('dialog').innerText();
    assert.ok(msg.includes('Exemplo de aplicação')&&!msg.includes('Outra página')&&!msg.includes('Outra rede')&&!msg.includes('Post pendente'));
    await click('close');
    await click('target');assert.ok((await p.locator('dialog').innerText()).includes(pages[0].id));await click('close');
   }
   if(mode==='expired'||mode==='empty')assert.equal(await p.locator('[data-a=sync]').count(),0);
   if(mode==='noig')assert.equal(await p.locator('.tile24 .ok').count(),1);
   if(mode==='empty'){await click('connectMeta24');await click('close')}
   assert.equal(await p.locator('[data-a=begin24]').count(),0);
   for(const net of ['linkedin','google']){
    await p.locator('[data-a=request24][data-id='+net+']').click();
    if(net==='google')await p.fill('input[name=location]','Recife PE');
    await check();await p.check('input[name=confirm]');await p.locator('dialog button.main').click();
    await p.locator('dialog').waitFor({state:'hidden'});assert.equal(calls.at(-1).id,net);
   }
   assert.equal(await p.locator('[data-a=withdraw24]').count(),2);
   data.w.channels24.google={ready:true,choices:[{name:'Loja exemplo',key:'9/3',place:'Recife'}],limit:now+300};
   data.w.channels24.linkedin={ready:true};
   await p.reload();await click('choose24');await check();await click('close');
   await click('begin24');await check();await click('close');
  }
  assert.equal(calls.length,admin?0:2);
  if(width===1440){
   const back='https://local.invalid/social/retorno?canal24=linkedin&state=s24-linkedin-demo';
   await p.goto(back+'&code=fixture');
   await p.locator('dialog select[name=destination]').waitFor();
   assert.equal(p.url(),'https://local.invalid/social/#nets');
   assert.equal(calls.at(-1).op,'callback24');assert.equal(calls.at(-1).id,'linkedin');
   await p.goto(back+'&error=access_denied');await p.getByText('Consentimento cancelado.',{exact:true}).waitFor();
   assert.equal(calls.at(-1).cancelled,true);
   await p.goto(back+'&code=fake&state=duplicate');
   await p.getByText(/Retorno inválido/).waitFor();
   assert.equal(calls.length,4);assert.equal(p.url(),'https://local.invalid/social/#nets');
  }
  assert.deepEqual(errors,[]);console.log(width,mode,'OK');await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
