<?php
// Teste isolado sem inicializar a aplicação, abrir arquivos de contas ou conectar ao banco.
namespace Illuminate\Http {
 class Request {
  static function create($path,$verb,$data,$c,$f,$server){
   return (object)['code'=>$data['code']??null,'ip'=>$server['REMOTE_ADDR']];
  }
 }
}
namespace Illuminate\Support\Facades {
 class Hash {static function check($p,$h){return $p===$h;}}
}
namespace App\Services {
 class PlatformAccess {static function audit($uid,$tenant,$event){
  \need($uid==='teste'&&$event==='staff.login'); $GLOBALS['log']++;
 }}
}
namespace {
 function need($yes){if(!$yes)throw new \DomainException;}
 function done($b){need($b===['teste',5]);throw new \LogicException('ok');}
 class DB {static function transaction($fn){return $fn();}}
 class Staff37 {
  static function budget($r,$tag){
    need($r->ip==='192.0.2.1'&&$tag==='login:equipe@example.test');
    $GLOBALS['budget']++;
  }
  static function code($r,$u){need($r->code==='123456'&&$u->user_id==='teste');$GLOBALS['codes']++;}
 }
 class Sim {
  function environment($v){return $v==='dev';}
  function sole($fields=null){return (object)['pass'=>'exemplo descartável','user_id'=>'teste','version'=>5];}
  function lockForUpdate(){return $this;}
  function where(...$unused){return $this;}
  function update($data){need(isset($data['last_login']));return 1;}
 }
 function now(){return 1;}
 function checkStep($op,$typed,$ok,$version=5){
  $who=fn()=>new Sim;
  $app=new Sim;
  $mail='equipe@example.test';
  $binding=['teste',5];
  $value=[$mail,'titular','empresa',['teste',$version],$typed,'192.0.2.1'];
  try{
   /* INSERIR_IDENTIDADE */
  }catch(\DomainException $e){need(!$ok);return;}
   catch(\LogicException $e){need($ok&&$e->getMessage()==='ok');return;}
  throw new \RuntimeException;
 }
 $budget=$codes=$log=0;
 checkStep('admin48.passwordDev','errada',false);
 checkStep('admin48.passwordDev','exemplo descartável',true);
 need($budget===2&&$log===0&&$codes===0);
 checkStep('admin48.finishDev','123456',false,4);
 checkStep('admin48.finishDev','000000',false);
 checkStep('admin48.finishDev','123456',true);
 need($budget===2&&$log===1&&$codes===1);
 echo "OK";
}
