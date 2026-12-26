// Documento real do Admin Dev. O domínio de teste não envia requisições para a rede.
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const fs=require('node:fs');
async function main(){
 const html=fs.readFileSync(0,'utf8'),dir=process.cwd();
 const shell=(await import('@sparticuz/chromium')).default;
 const browser=await chromium.launch({headless:true,executablePath:await shell.executablePath(),
   env:{...process.env,FONTCONFIG_FILE:dir+'/wa-fonts.conf',LD_LIBRARY_PATH:dir+'/deps/usr/lib/x86_64-linux-gnu'}});
 const home='https://agents.example.test/imagine-admin/';
 const errors=[],events=[];
 const password=crypto.randomBytes(14).toString('hex'),proof=crypto.randomBytes(32).toString('hex');
 let signed=false;
 try{
  const page=await browser.newPage({serviceWorkers:'block',locale:'pt-BR'});
  page.setDefaultTimeout(5000);
  page.on('pageerror',err=>errors.push(err.name));
  await page.route('**/*',async route=>{
    const r=route.request();
    if(r.url()===home&&r.method()==='GET')return route.fulfill({contentType:'text/html;charset=utf-8',body:html});
    if(r.url()!==home+'api'||r.method()!=='POST')return route.abort();
    const data=r.postDataJSON();
    const {act}=data;
    events.push(act);
    const ok=json=>route.fulfill({json});
    const deny=()=>route.fulfill({status:403,json:{error:'Acesso não confirmado.'}});
    if(act==='init')return ok({app:'agents',first:false,csrf:'',home,projects:{agents:['Agentes de IA','Equipe','Tarefa','A']},
      user:signed?{id:'titular',name:'Equipe Dev',role:'Teste',department:'Equipe',acl:{agents:['total']}}:null});
    if(act==='adminPasswordDev'){
      if('code' in data||'proof' in data)errors.push('campos da etapa 1');
      return data.password===password?ok({proof,expiresIn:180}):deny();
    }
    if(act==='adminCancelDev')return data.proof===proof?ok({cancelled:true}):deny();
    if(act==='adminCodeDev'){
      if('password' in data||'email' in data||data.proof!==proof)errors.push('campos da etapa 2');
      if(data.code!=='123456')return deny();
      signed=true;
      return ok({ok:true});
    }
    return ok({items:[],rows:[],unread:0,total:0});
  });
  const ui=s=>page.locator(s);
  const button=name=>page.getByRole('button',{name,exact:true}).click();
  const check=async phase=>{
    await ui('[data-etapa="'+phase+'"] input:enabled').first().waitFor();
    assert.equal(await ui('#login input').count(),phase===1?2:1);
    assert.equal(await ui('input[name=code]').count(),phase===1?0:1);
    assert.equal(await ui('input[name=password]').count(),phase===1?1:0);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
    assert.deepEqual(errors,[]);
  };
  const enter=async good=>{
    await ui('#login [name=email]').fill('equipe@example.test');
    await ui('#login [name=password]').fill(good?password:'incorreta-de-teste');
    await button('Continuar');
  };
  for(const width of [1440,1024,768,390,320]){
    signed=false;events.length=0;
    await page.setViewportSize({width,height:900});
    await page.goto(home);await check(1);
    await enter(false);
    await ui('#adminErrorDev').waitFor();
    await check(1);
    assert.equal(await ui('#login [name=password]').inputValue(),'');
    await enter(true);await check(2);
    assert.equal(await page.evaluate(()=>document.activeElement.name),'code');
    assert.equal(await page.evaluate(()=>sessionStorage.length+localStorage.length),0);
    await button('Voltar ao login');await check(1);
    assert(events.includes('adminCancelDev'));
    await enter(true);await check(2);
    await ui('[name=code]').fill('654321');await button('Confirmar e entrar');
    await check(1);await ui('#adminErrorDev').waitFor();
    assert(!signed);
    await enter(true);await check(2);
    await page.reload();await check(1);
    await enter(true);await check(2);
    await ui('[name=code]').fill('123456');await button('Confirmar e entrar');
    await ui('.im-projects .card').first().waitFor();
    assert(signed&&!events.includes('access'));
    assert.equal(events.filter(act=>act==='adminCodeDev').length,2);
    assert.deepEqual(errors,[]);
    console.log('OK',width,'px · senha, recusa, segundo fator, retorno, recarga, entrada e seletor');
  }
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e.name,e.stack?.split('\n').filter(l=>l.includes('navegador.cjs:')).slice(-2));process.exitCode=1});
