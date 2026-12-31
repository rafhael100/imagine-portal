import worker,{Site139} from './edge.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const env={CONTROL:'controle.example.org',TARGET:'alvo.example.org',DEPLOY_KEY:'x'.repeat(32)},registry=new Map()
env.SITES={idFromName:h=>h,get:h=>{
 if(!registry.has(h)){
  const storage={get:k=>storage[k],put:(k,v)=>{storage[k]=v},transaction:f=>f(storage)},obj=new Site139({storage})
  registry.set(h,{fetch:(url,init)=>obj.fetch(new Request(url,init))})
 }
 return registry.get(h)
}}
const call=(h,path,req)=>worker.fetch(new Request('https://'+h+path,req),env)
const post=(p,pass=env.DEPLOY_KEY,h=env.CONTROL)=>call(h,'/releases',{method:'POST',headers:{Authorization:'Bearer '+pass},body:JSON.stringify(p)})
const examples=process.argv[2]?JSON.parse(fs.readFileSync(process.argv[2])).examples:{site:{docs:{'/':'<!doctype html>Teste'}}}
for(const [kind,x] of Object.entries(examples)){
 const h=kind+'.example.org'
 const pkg={host:h,owner:'a'.repeat(32),stamp:'b'.repeat(64),pages:x.docs,ver:2}
 assert.equal((await call(h,'/')).status,404)
 assert.equal((await post(pkg,'errada')).status,404)
 assert.equal((await post(pkg,env.DEPLOY_KEY,h)).status,404)
 assert.equal((await post(pkg)).status,200)
 assert.equal((await post(pkg)).status,200)
 for(const bad of [{ver:1},{owner:'d'.repeat(32)},{stamp:'e'.repeat(64)},{pages:{'/':'<!doctype html>Outro'}}])assert.equal((await post({...pkg,...bad})).status,409)
 assert.equal((await post({...pkg,ver:3,pages:{'/':'<!doctype html><script></script>'}})).status,404)
 for(const [path,body] of Object.entries(pkg.pages)){
  const r=await call(h,path)
  assert.equal(await r.text(),body)
  assert.equal(r.headers.get('set-cookie'),null)
  assert.equal((await call('intruso.example.org',path)).status,404)
 }
 assert.equal((await call(h,'/releases')).status,404)
 console.log('OK',kind,'Worker local, isolamento e idempotência')
}
