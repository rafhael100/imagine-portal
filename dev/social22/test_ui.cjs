// Run against rendered local Dev templates. Every browser request is intercepted.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path');
const dir=process.argv[2]||'qa',proof='a'.repeat(64);
const slot={key:'2026-12-28',preview:'2026-12-29T10:00',request:'2026-12-29T16:00',reply:'2026-12-31T17:00',title:'Pauta a definir',posts:[],revision:0};
const post=(id,channel,format,title)=>({id,channel,format,title,at:'2026-12-28T12:00',media:[],rev:1,status:'Agendada na Meta',messages:[],text:''});
function sample(admin){
 const agenda={};
 for(const network of ['Instagram','Facebook']){
  const live=network==='Instagram';
  agenda['p1-1-'+network]={network,state:live?'live':'scheduled',published:live?'2026-12-23T11:00':'',
   at:live?'2026-12-23T11:00':'2026-12-28T12:00',url:live?'https://www.instagram.com/p/example/':''};
 }
 return {k:'test',companies:[{k:'test',name:'Demo'}],a:{admin,csrf:'fixture',name:'Teste',acl:admin?['aprovar']:[]},v:1,
 w:{brand:{name:'Teste'},active:true,enabled:true,plan:'Premium',end:'2027-01-21',ai:[],media:[],valor:{agenda},timeline22:[{...slot}],
 posts:[post('p1','Ambos','Feed','A01 · Coração'),{...post('p2','Instagram','Reel','V01 · Vídeo'),status:'Em aprovação'}]}};
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-gpu']});
 try{
 for(const [admin,width,mode] of [[false,1360,'ok'],[false,360,'expired'],[false,320,'changed'],[true,1280,'plan'],[true,390,'plan']]){
  const p=await b.newPage({viewport:{width,height:940},timezoneId:'America/Sao_Paulo'});
  const errors=[],data=sample(admin),calls=[];let anonymous=false;
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(4000);
  await p.clock.setFixedTime(new Date('2026-12-25T22:05:00-03:00'));
  const origin='https://local.invalid';
  await p.route('**/*',async r=>{
   const req=r.request(),u=new URL(req.url());
   if(u.origin!==origin)return r.abort();
   if(u.pathname==='/social/')return r.fulfill({path:path.join(dir,(admin?'admin':'client')+'.html'),headers:{'Referrer-Policy':'no-referrer','Content-Type':'text/html; charset=utf-8'}});
   if(u.pathname==='/via-conta/sair'){
    calls.push(['sair',req.method(),req.postData(),req.headers().origin]);
    return r.fulfill({contentType:'text/html',body:'<h1>OK</h1>'});
   }
   if(u.pathname!=='/social/api')return r.abort();
   const a=req.postDataJSON();
   if(a.op==='init')return r.fulfill({json:anonymous?{a:null}:data});
   calls.push([a.op,req.method(),a,req.headers().origin]);
   if(a.op==='exitProof22')return r.fulfill({status:mode==='expired'?401:mode==='changed'?403:200,json:{proof}});
   if(a.op==='plan22'){
    data.w.timeline22[0]={...slot,scope:a.scope,title:a.title,planned:true,updated:1798236000,revision:1};
    return r.fulfill({json:data});
   }
   return r.abort();
  });
  const open=async hash=>{await p.goto(origin+'/social/#'+hash);await p.locator('main h1').waitFor()};
  const click=sel=>p.locator(sel).first().click();
  if(admin){
   await open('trail');await click('[data-a=plan22]');
   await p.fill('[name=title]','Exemplo');await p.fill('[name=scope]','Dois posts');
   await click('form[data-op=plan22] button.main');
   await p.getByText('Dois posts',{exact:true}).waitFor();
   assert.equal(calls.length,1);assert.equal(calls[0][2].revision,0);
   assert.deepEqual(calls[0][2].posts,[]);assert.equal(calls[0][2].request,slot.request);
   assert.equal(calls[0][2].id,slot.key);assert.equal(calls[0][2].csrf,'fixture');
  }else{
   await open('cal');
   const count=async n=>assert.equal(await p.locator('.line22').count(),n);
   await count(5);
   if(width<571)await click('[data-cmd22=expand]');
   await p.fill('#term22','coracao');await count(1);
   await p.selectOption('[name=network22]','Facebook');await p.selectOption('[name=status22]','Publicada');await count(0);
   await p.selectOption('[name=network22]','Instagram');await count(1);
   assert.equal(await p.locator('.open21').count(),1);
   await p.selectOption('[name=format22]','Reel');await count(0);
   await click('[data-cmd22=reset]');await count(5);
   await click('[data-val22=batches]');await count(3);
   await click('[data-val22=review]');await count(1);
   await click('[data-val22=all]');await click('[data-val22=grid]');
   await click('[data-day22="2026-12-29"]');await count(2);
   await click('[data-cmd22=next]');await count(0);
   assert.equal(await p.locator('[data-time22=yy]').inputValue(),'2027');
   await click('[data-cmd22=today]');await count(5);
   assert.equal(await p.locator('[data-a=plan22]').count(),0);
   await click('[data-a=exit22]');
   if(mode==='ok'){
    await p.waitForURL('**/via-conta/sair');assert.equal(calls.length,2);
    assert.deepEqual(calls[1],['sair','POST','csrf='+proof,'null']);
   }else{
    await p.locator('.auth22').waitFor();assert.equal(calls.length,1);
   }
   assert.equal(calls[0][0],'exitProof22');assert.equal(calls[0][2].csrf,'fixture');assert.equal(calls[0][3],origin);
  }
  anonymous=true;await p.goto('about:blank');await open('cal');
  assert.equal(await p.locator('.auth22 .main').getAttribute('href'),admin?'/imagine-admin/?abrir=social':'/via-conta/entrar?social=1');
  assert.equal(await p.locator('.welcome22 .logo').evaluate(x=>getComputedStyle(x).color),'rgb(255, 255, 255)');
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  if(process.env.QA_SHOTS)await p.screenshot({path:path.join(dir,'login'+width+'.png')});
  assert.deepEqual(errors,[]);console.log(width,mode,'OK');await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
