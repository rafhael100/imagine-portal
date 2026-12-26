/* Documentos de entrada públicos. Toda resposta da aplicação é simulada no navegador
   isolado, sem credenciais, conexões de negócio ou acesso à sessão do titular. */
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
async function test(){
 const [admin,entry]=JSON.parse(fs.readFileSync(0,'utf8'));
 const shell=(await import('@sparticuz/chromium')).default;
 const dir=process.cwd();
 const env={...process.env,FONTCONFIG_FILE:dir+'/wa-fonts.conf',
   LD_LIBRARY_PATH:dir+'/deps/usr/lib/x86_64-linux-gnu'};
 const browser=await chromium.launch({executablePath:await shell.executablePath(),env,headless:true});
 const host='https://agents.example.test',home=host+'/imagine-admin/';
 const names=['Agentes de IA','WhatsApp','CRM','Comercial','Portal','Sites','Performance','SEO','Universidade','Social'];
 const ids=['agents','whatsapp','crm','comercial','portal','sites','performance','seo','universidade','social'];
 const projects=Object.fromEntries(ids.map((id,i)=>[id,[names[i],'Acompanhamento do projeto','Tarefa',id]]));
 const errors=[];
 let stage='login';
 try{
  const page=await browser.newPage({serviceWorkers:'block'});
  page.setDefaultTimeout(3500);
  page.on('pageerror',e=>errors.push(e.name+' '+e.message.slice(0,108)));
  await page.route('**/*',async route=>{
   const req=route.request(),url=new URL(req.url());
   if(url.origin!==host)return route.abort();
   if(req.isNavigationRequest()&&req.method()==='GET')return route.fulfill({contentType:'text/html; charset=utf-8',body:url.pathname==='/admin'?entry:admin});
   if(url.pathname==='/imagine-admin/api'&&req.method()==='POST'){
    const {act,op}=req.postDataJSON();
    const user=stage==='login'?null:{id:stage==='reader'?'reader':'titular',name:'Equipe Dev',role:'Teste',department:'Equipe',acl:Object.fromEntries(ids.filter(id=>stage!=='reader'||id==='agents').map(id=>[id,[stage==='reader'?'consultar':'total']]))};
    const data=act==='init'?{user,home,app:'agents',projects,csrf:'fake',first:false}:act==='project'?{stats:[['Pedidos',1]],rows:[],tasks:[]}:{rows:[],items:[],unread:0,total:0};
    return route.fulfill({json:data});
   }
   return route.abort();
  });
  const ui=s=>page.locator(s);
  const size=async msg=>{
    const dims=await page.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth]);
    assert.equal(dims[0],dims[1],msg+' '+dims.join('/'));
    assert.deepEqual(errors,[]);
  };
  for(const width of [1440,1024,768,390,320]){
   await page.setViewportSize({width,height:900});
   stage='login';
   await page.goto(home);
   await ui('form#login').waitFor();
   assert.equal(await ui('form#login input').count(),3);
   assert.equal(await ui('form#login input[autocomplete=one-time-code]').count(),1);
   await size('Login '+width);
   await page.goto(host+'/admin');
   await ui('.im-enter').waitFor();
   assert.equal(await ui('#access').isVisible(),false);
   await ui('details summary').click();
   assert(await ui('#access').isVisible());
   await size('Agentes '+width);
   stage='owner';
   await page.goto(home);
   await ui('.im-projects .card').first().waitFor();
   assert.equal(await ui('.im-projects .card').count(),10);
   await size('Projetos '+width);
   await ui('#search').fill('seo');
   assert.equal(await ui('.im-projects .card:visible').count(),1);
   await ui('#search').fill('inexistente');
   assert(await ui('#empty').isVisible());
   await ui('#search').fill('');
   await page.goto(home+'?projeto=agents');
   await ui('main a[href="/admin/implantacoes"]').waitFor();
   await ui('details.im-explain summary').click();
   await size('Projeto Agentes '+width);
   stage='reader';
   await page.goto(home);
   await ui('.im-projects .card').first().waitFor();
   assert.equal(await ui('.im-projects .card').count(),1);
   await page.goto(home+'?projeto=agents');
   await ui('main h1').waitFor();
   assert.equal(await ui('main a[href="/admin/implantacoes"]').count(),0);
   assert.equal(await ui('main .im-explain').count(),0);
   await size('Consulta '+width);
   console.log('OK',width,'px, acesso, dez projetos, busca, Agentes e consulta restrita');
  }
 } catch(e){throw new Error(stage+' '+(errors[0]||e.message.slice(0,200)))} finally{await browser.close()}
}
test().catch(e=>{console.error(e.message.slice(0,265));process.exitCode=1});

