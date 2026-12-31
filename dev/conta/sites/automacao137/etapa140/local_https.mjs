import fs from 'node:fs'
import https from 'node:https'
import worker from './worker.mjs'
import assert from 'node:assert/strict'
const [, ,dir,host,pk]=process.argv
let record=null,writes=0
const env={PILOT_HOST:host,PUBLIC_KEY:pk,PILOT:{
 async get(k){return record?.raw||null},
 async put(k,raw,opts){assert.equal(++writes,1);record={raw,expiry:opts.expiration}}
}}
const serve=(path,body,extra={})=>worker.fetch(new Request('https://'+host+path,body?{method:'POST',body,headers:{'Content-Length':String(Buffer.byteLength(body)),'Content-Type':'application/json'}}:{}),{...env,...extra})
const server=https.createServer({key:fs.readFileSync(dir+'/key'),cert:fs.readFileSync(dir+'/cert')},async(req,res)=>{
 try{
 const chunks=[]
 for await (const chunk of req)chunks.push(chunk)
 assert.equal(req.headers.host,host)
 const r=await serve(req.url,chunks.length?Buffer.concat(chunks).toString():undefined)
 res.writeHead(r.status,Object.fromEntries(r.headers))
 res.end(Buffer.from(await r.arrayBuffer()))
 }catch{res.writeHead(500);res.end()}
})
server.listen(0,'127.0.0.1',()=>console.log(server.address().port))
process.stdin.once('data',async()=>{
 assert.equal(writes,1)
 const old=record.raw
 assert.equal((await serve('/_publish',old)).status,200)
 assert.equal(writes,1)
 assert.equal((await serve('/_publish',old.replace('Papel para','Papel de'))).status,403)
 assert.equal((await serve('/',null,{PILOT_HOST:'diferente.test'})).status,404)
 assert.equal((await serve('/qualquer')).status,404)
 const orig=Date.now
 Date.now=()=>record.expiry*1000
 assert.equal((await serve('/')).status,404)
 assert.equal((await serve('/_publish',old)).status,403)
 Date.now=orig
 console.log('OK um envio, repetição idempotente, adulteração, outro domínio e expiração verificados')
 server.close()
 process.stdin.pause()
})
