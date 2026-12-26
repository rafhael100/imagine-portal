// O laboratório usa somente mídia criada no próprio ensaio e intercepta todas as requisições.
const assert=require('node:assert/strict'),fs=require('fs'),crypto=require('crypto'),{chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-gpu']});
 try{
 const png=Buffer.alloc(64,87); // Bytes fictícios para conferir o transporte e a integridade.
 for(const role of ['admin','client']){
 const p=await b.newPage({viewport:{width:390,height:860},locale:'pt-BR'}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.setDefaultTimeout(4800);
 const dto=JSON.parse(fs.readFileSync('qa/'+role+'.json')),w=dto.w,t=w.posts[0],id=t.id;
 w.valor.agenda={};t.status='Em aprovação';delete t.portalState;t.at='2026-12-30T08:00';
 w.review21={enabled:true,manager:role==='admin',paired:role==='admin',items:{}};
 w.media=[{id:t.media[0],typ:'image/png',name:'arte.png'}];
 let mutations=[];
 await p.clock.setFixedTime(new Date('2026-12-25T16:00:00-03:00'));
 await p.route('**/*',r=>{
  const u=new URL(r.request().url());
  if(u.hostname!=='local.invalid'){errors.push('tráfego externo');return r.abort()}
  if(u.pathname==='/social/')return r.fulfill({path:'qa/'+role+'.html',contentType:'text/html; charset=utf-8'});
  if(u.pathname.startsWith('/social/midia/'))return r.fulfill({body:png,contentType:'image/png'});
  if(u.pathname!=='/social/api')return r.abort();
  const q=r.request().postDataJSON();
  if(q.op!=='init')mutations.push(q);
  if(q.op==='waReview')w.review21.items[id]={state:'waiting',text:'Legenda e dados da versão',files:[['image/png',crypto.createHash('sha256').update(png).digest('hex'),png.length]],until:1800000000};
  if(q.op==='waPair')Object.assign(w.review21,{link:'https://wa.me/10000000000?text=VINCULAR%20TESTE',until:1800000000});
  return r.fulfill({json:dto})
 });
 const admin=role==='admin';
 await p.goto('https://local.invalid/social/#'+(admin?'post-'+id:'review'));
 await p.locator(admin?'[data-a=waPreview]':'[data-a=waPair]').click();
 if(!admin)await p.locator('dialog [name=mobile]').fill('11989871234');
 await p.locator('dialog [name=confirm]').check();
 await p.locator('dialog .main').click();
 if(admin)await p.locator('[data-a=waCopy]').waitFor();
 else await p.getByText('Abrir WhatsApp',{exact:true}).waitFor();
 assert.deepEqual(errors,[]);
 assert.deepEqual(mutations.map(x=>x.op),[admin?'waReview':'waPair']);
 if(admin)assert.equal(mutations[0].version,t.rev);
 console.log('OK',role,'• preparo sem envio externo');await p.close()
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
