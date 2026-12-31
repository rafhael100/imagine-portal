// Um único endereço, um emissor temporário, um pacote de demonstração.
const routes=['/','/servicos/','/contato/']
const utf8=new TextEncoder()
const bytes=s=>Uint8Array.from(atob(s),ch=>ch.charCodeAt(0))
const headers={
 'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store, no-transform',
 'X-Robots-Tag':'noindex, nofollow, noarchive','Referrer-Policy':'no-referrer',
 'X-Content-Type-Options':'nosniff','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
}
const text=(status,body='Indisponível')=>new Response(body,{status,headers})
async function validate(raw,host,key,now){
 if(!raw||raw.length>64000)return null
 const {payload,signature}=JSON.parse(raw)
 if(typeof payload!=='string'||typeof signature!=='string'||signature.length!==88)return null
 const pk=await crypto.subtle.importKey('raw',bytes(key),{name:'Ed25519'},false,['verify'])
 if(!await crypto.subtle.verify({name:'Ed25519'},pk,bytes(signature),utf8.encode(payload)))return null
 const x=JSON.parse(payload)
 if(x.host!==host||x.pilot!=='imagine-140'||!Number.isSafeInteger(x.version)||x.version!==2||
    !/^[a-f0-9]{64}$/.test(x.stamp)||!Number.isSafeInteger(x.approvedAt)||!Number.isSafeInteger(x.end)||
    x.approvedAt>now+30||x.end!==x.approvedAt+86400||now>=x.end||Object.keys(x.pages).length!==3)return null
 for(const path of routes){
   const html=x.pages[path]
   if(typeof html!=='string'||!html.startsWith('<!doctype html>')||!html.includes('Demonstração fictícia')||
    !html.includes('noindex,nofollow')||!html.includes('id="privacidade"')||!html.includes('id="preferencias"')||
    /<(script|form|iframe|object|base|embed)|site137=|mailto:|\/contratar\//i.test(html))return null
 }
 return x
}
export default {async fetch(req,env){
 try {
  const u=new URL(req.url), path=u.pathname, host=env.PILOT_HOST
  if(!host||!env.PUBLIC_KEY||!env.PILOT||u.protocol!=='https:'||u.host!==host||u.search)return text(404)
  const now=Math.floor(Date.now()/1000), id='piloto140/'+host
  if(req.method==='GET'&&path==='/.well-known/imagine-ready')return text(200,'imagine-140 '+env.PUBLIC_KEY)
  if(req.method==='POST'&&path==='/_publish'){
    if(req.headers.get('content-type')!=='application/json'||!(Number(req.headers.get('content-length'))>0&&Number(req.headers.get('content-length'))<=64000))return text(400)
    const raw=await req.text()
    const x=await validate(raw,host,env.PUBLIC_KEY,now)
    if(!x||now-x.approvedAt>240)return text(403)
    const old=await env.PILOT.get(id)
    if(old&&old!==raw)return text(409)
    if(!old)await env.PILOT.put(id,raw,{expiration:x.end})
    return text(200,x.stamp)
  }
  if(req.method!=='GET'||!routes.includes(path))return text(404)
  const pkg=await validate(await env.PILOT.get(id),host,env.PUBLIC_KEY,now)
  if(!pkg)return text(404)
  return new Response(pkg.pages[path],{headers:{...headers,'Content-Type':'text/html; charset=utf-8'}})
 }catch{return text(404)}
}}
