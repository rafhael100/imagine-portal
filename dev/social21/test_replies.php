<?php
// Executar apenas no processo de teste após a criação das tabelas fictícias.
need(getenv('PGLAB')&&is_dir(getenv('PGLAB').'/db')&&$db->selectOne('SELECT inet_server_addr() AS ip')->ip==='127.0.0.1');
$add=function($msg,$dt,$who=1,$dir='inbound',$more=[])use($db,$org,$ch,$t) {
    $db->table('messages')->insert(['tenant_id'=>$org,'channel_id'=>$ch,'conversation_id'=>'conv-contact-'.$who.'-dev','message_type'=>'text','direction'=>$dir,
    'provider_message_id'=>uniqid(),'body'=>json_encode(['text'=>$msg]+$more),'created_at'=>date('c',$t+$dt)]);
};
$read=fn($jobs,$list=null)=>socialReplies21($db,$org,$ch,$t+25,$jobs,$list??$allow,$key);
$pair=str_repeat('F',32);
$bind=[['pair',$t,$t+600,$pair,'']];
$add('VINCULAR '.$pair,1,2);
need($read($bind)===[]);
$add('VINCULAR '.$pair,2);
$r=$read($bind)['pair'];
need($r['sender']===$allow[0]&&!str_contains(json_encode($r),'5500000000001'));
need($r['state']==='bound'&&strlen($r['reviewer'])===64);
$sig=str_repeat('a',64);
$code=str_repeat('A',20);
$jobs=[[$sig,$t+3,$t+500,$code,$r['reviewer']]];
$add('APROVADO',4);
$add('APROVADO '.$code,2);
$add('APROVADO '.$code,5,2);
$add('APROVADO '.$code,6,1,'outbound');
$add('APROVADO '.$code,7,1,'inbound',['edited_at'=>123]);
$add('NÃO APROVADO '.$code,8);
need($read($jobs,array_merge($allow,[hash('sha256','5500000000002')]))===[]);
$add('revisar '.$code,9);
$add('aprovado',10);
need($read($jobs)[$sig]['state']==='approve');
$jobs[]= [str_repeat('b',64),$t+4,$t+500,str_repeat('B',20),$r['reviewer']];
need($read($jobs)===[]);
$add('APROVADO '.$code,11);
$receipt=$read($jobs)[$sig];
$add('APROVADO '.$code,12);
need($read($jobs)[$sig]===$receipt&&$receipt['at']===$t+11);
foreach(['suppressions','privacy_restrictions'] as $tbl){
    $db->table($tbl)->insert(['tenant_id'=>$org,'contact_id'=>'contact-1-dev']+($tbl==='suppressions'?['channel_id'=>$ch]:['active'=>true]));
    need($read($jobs)===[]);
    $db->table($tbl)->delete();
}
$add('AJUSTES '.$code,13);
need($read($jobs)===[]);
echo "OK • vínculo, remetente, edição, supressão, resposta isolada e ambígua, código, reentrega e conflito\n";
