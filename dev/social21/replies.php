<?php
// As respostas são filtradas no banco de origem. Nunca devolver números ou corpo da mensagem.
function socialReplies21($db,string $org,string $channel,int $clock,array $tickets,array $allowed,string $key):array {
    need(count($tickets)<=100&&$allowed&&strlen($key)>=24);
    if(!$tickets)return [];
    $rules=[];$oldest=$clock;
    foreach($tickets as $t){
        need(is_array($t)&&count($t)===5);
        [$sig,$from,$until,$code,$bound]=$t;
        need(is_int($from)&&is_int($until)&&$from<=$clock&&$clock<$until&&$until<=$from+86400);
        if($sig==='pair'){
            need($bound===''&&preg_match('/^[A-F0-9]{32}$/D',$code)&&$until<=$from+600);
            $ops=['VINCULAR'=>'bound'];
        }else{
            need(preg_match('/^[a-f0-9]{64}$/D',$sig)&&preg_match('/^[a-f0-9]{64}$/D',$bound)&&preg_match('/^[A-F0-9]{20}$/D',$code));
            $ops=['APROVADO'=>'approve','AJUSTES'=>'changes','REVISAR'=>'open'];
        }
        $oldest=min($oldest,$from);
        foreach($ops as $word=>$kind){
            $phrase=$word.' '.$code;
            need(!isset($rules[$phrase]));
            $rules[$phrase]=[$sig,$kind,$from,$bound];
        }
    }
    // Uma palavra solta só vale depois de REVISAR + código, para uma única peça ativa.
    if(count($tickets)===1&&$tickets[0][0]!=='pair'){
        foreach(['APROVADO'=>'approve','AJUSTES'=>'changes'] as $word=>$kind)
            $rules[$word]=[$tickets[0][0],$kind,$tickets[0][1],$tickets[0][4]];
    }
    $expr="upper(btrim(m.body::jsonb->>'text'))";
    $rows=$db->table('messages as m')->join('conversations as c',fn($j)=>$j->on('m.tenant_id','=','c.tenant_id')->on('m.channel_id','=','c.channel_id')->on('m.conversation_id','=','c.id'))
        ->join('contacts as p',fn($j)=>$j->on('p.tenant_id','=','c.tenant_id')->on('p.id','=','c.contact_id'))
        ->where(['m.tenant_id'=>$org,'m.channel_id'=>$channel,'m.message_type'=>'text','m.direction'=>'inbound'])
        ->whereIn($db->raw("encode(sha256(convert_to(p.wa_id,'UTF8')),'hex')"),$allowed)
        ->whereNotNull('m.provider_message_id')->where('m.provider_message_id','<>','')
        ->whereNotExists(fn($q)=>$q->selectRaw('1')->from('privacy_restrictions as pr')->whereColumn('pr.tenant_id','c.tenant_id')->whereColumn('pr.contact_id','c.contact_id')->where('pr.active',true))
        ->whereNotExists(fn($q)=>$q->selectRaw('1')->from('suppressions as s')->whereColumn('s.tenant_id','c.tenant_id')->whereColumn('s.channel_id','c.channel_id')->whereColumn('s.contact_id','c.contact_id'))
        ->whereRaw("m.body::jsonb->>'edited_at' IS NULL AND m.body::jsonb->>'revoked' IS NULL")
        ->whereRaw('m.created_at BETWEEN to_timestamp(?) AND to_timestamp(?)',[$oldest,$clock])
        ->whereIn($db->raw($expr),array_keys($rules))
        ->selectRaw("p.wa_id,c.id as cid,m.provider_message_id as mid, $expr AS phrase,floor(extract(epoch from m.created_at))::bigint AS at_sec")
        ->orderBy('m.created_at')->limit(401)->get();
    if(count($rows)>400)return [];
    $found=[];$opened=[];$conflict=[];
    foreach($rows as $r){
        [$sig,$state,$from,$bound]=$rules[$r->phrase];
        $at=(int)$r->at_sec;
        $reviewer=hash_hmac('sha256',"review|$org|$channel|".$r->cid.'|'.$r->wa_id,$key);
        if($at<$from||($bound!==''&&!hash_equals($bound,$reviewer)))continue;
        if($state==='open'){$opened[$sig]=$at;continue;}
        if(!str_contains($r->phrase,' ')&&(!isset($opened[$sig])||$at<=$opened[$sig]||$at-$opened[$sig]>600))continue;
        if(isset($found[$sig])){
            if($found[$sig]['state']!==$state||$found[$sig]['reviewer']!==$reviewer)$conflict[$sig]=1;
            continue;
        }
        $found[$sig]=['key'=>$sig,'state'=>$state,'at'=>$at,'reviewer'=>$reviewer,
                      'proof'=>hash_hmac('sha256',"receipt|$org|$channel|".$r->mid,$key)];
        if($sig==='pair')$found[$sig]['sender']=hash('sha256',$r->wa_id);
    }
    return array_diff_key($found,$conflict);
}
