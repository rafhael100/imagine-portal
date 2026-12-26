const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const script = fs.readFileSync(__dirname+'/queue.js','utf8');
const ctx = {db26:{ticket:[]}};
vm.runInNewContext(script,ctx);
for (const [status,owner,expect] of [
 ['open','','Definir responsável e prazo'],['open','Equipe','Iniciar preparação'],
 ['doing','Equipe','Preparar os agentes'], ['waiting','Equipe','Aguardar informações'],
 ['review','Equipe','Aguardar o aceite'],['done','Equipe','Concluída'],
 ['cancelled','','Cancelada'],['constructor','','Conferir o histórico']
]){
 const item={owner,status,subject:'<cliente>'};
 for(const short of [true,false]){
  const html=ctx.imNext(item,short);
  assert(html.includes(expect));assert(!html.includes('<cliente>'));
 }
}
assert(ctx.imQueueGuide().includes('Como acompanhar'));
ctx.db26.ticket=[{status:'open'}, {status:'open',owner:'Ana'}, {status:'done'}];
assert(ctx.imQueueGuide().includes('1 implantação sem responsável'));
ctx.db26.ticket.push({status:'open'});
assert(ctx.imQueueGuide().includes('2 implantações sem responsável'));
console.log('OK oito estados em duas vistas e três contagens');

