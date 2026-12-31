// Um Durable Object por nome exato na zona de hospedagem, sem rota de administração nos domínios dos clientes.
const missing=()=>new Response('Indisponível',{status:404,headers:{'Cache-Control':'no-store'}})
const validHost=h=>typeof h==='string'&&h.length<=240&&/^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/.test(h)
export default {
 async fetch(request,env){
  const u=new URL(request.url)
  if(u.protocol!=='https:'||u.port||!env.CONTROL||!env.SITES)return missing()
  const open=h=>env.SITES.get(env.SITES.idFromName(h))
  if(u.hostname===env.CONTROL){
   if(u.pathname!=='/releases'||request.method!=='POST'||!env.DEPLOY_KEY||env.DEPLOY_KEY.length<32||
     request.headers.get('Authorization')!=='Bearer '+env.DEPLOY_KEY)return missing()
   const data=await request.json()
   if(!validHost(data.host)||data.host===env.CONTROL||data.host===env.TARGET)return missing()
   return open(data.host).fetch('https://internal/release',{method:'POST',body:JSON.stringify(data)})
  }
  if(request.method!=='GET'||!validHost(u.hostname)||u.hostname===env.TARGET)return missing()
  if(u.pathname==='/.well-known/imagine-ready')return new Response('ready '+u.hostname,{headers:{'Cache-Control':'no-store'}})
  return open(u.hostname).fetch('https://internal'+u.pathname)
 }
}
export class Site139 {
 constructor(state){this.db=state.storage}
 async fetch(req){
  if(req.method==='POST'){
   const {host,owner,ver,stamp,pages}=await req.json()
   if(!validHost(host)||!Number.isSafeInteger(ver)||ver<=0||!/^[0-9a-f]{32}$/.test(owner)||
      !/^[0-9a-f]{64}$/.test(stamp)||!pages||!['/','/,/contato/,/servicos/'].includes(Object.keys(pages).sort().join(','))||
      !Object.values(pages).every(t=>typeof t==='string'&&t.startsWith('<!doctype html>')&&
       new TextEncoder().encode(t).length<32000&&!/<(script|form|iframe)|site137=/i.test(t)))return missing()
   const ok=await this.db.transaction(async tx=>{
    const old=await tx.get('active')
    if(old&&(host!==old.host||owner!==old.owner||ver<old.ver))return false
    if(old&&ver===old.ver)return stamp===old.stamp&&JSON.stringify(pages)===JSON.stringify(old.pages)
    await tx.put('active',{host,owner,ver,stamp,pages})
    return true
   })
   return ok?Response.json({host,stamp}):new Response('Conflito',{status:409})
  }
  const r=await this.db.get('active'),path=new URL(req.url).pathname
  if(!r||!Object.hasOwn(r.pages,path))return missing()
  return new Response(r.pages[path],{headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store, no-transform',
   'Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
   'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Robots-Tag':'noindex, nofollow'}})
 }
}
