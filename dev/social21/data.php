<?php
function socialSourcesV2($db,string $org,string $channel,int $clock,array $codes,array $allowed,string $key):array {
    need($codes&&$allowed&&strlen($key)>=24);
    // O PostgreSQL aplica o filtro completo. A ponte não entrega o corpo ou o número.
    $query=$db->table('messages as m')->join('conversations as c',function($join){
        $join->on('m.conversation_id','=','c.id')->on('m.tenant_id','=','c.tenant_id')->on('m.channel_id','=','c.channel_id');
    })->join('contacts as p',fn($j)=>$j->on('p.tenant_id','=','c.tenant_id')->on('p.id','=','c.contact_id'))
        ->where(['m.tenant_id'=>$org,'m.channel_id'=>$channel,'m.message_type'=>'text','m.direction'=>'inbound'])
        ->whereNotNull('m.provider_message_id')->where('m.provider_message_id','<>','')
        ->whereIn($db->raw("encode(sha256(convert_to(p.wa_id,'UTF8')),'hex')"),$allowed)
        ->whereRaw("m.body::jsonb->>'edited_at' IS NULL AND m.body::jsonb->>'revoked' IS NULL")
        ->whereRaw('m.created_at <= to_timestamp(?)',[$clock])
        ->whereNotExists(fn($q)=>$q->selectRaw('1')->from('privacy_restrictions as pr')->whereColumn('pr.tenant_id','c.tenant_id')->whereColumn('pr.contact_id','c.contact_id')->where('pr.active',true))
        ->whereNotExists(fn($q)=>$q->selectRaw('1')->from('suppressions as s')->whereColumn('s.tenant_id','c.tenant_id')->whereColumn('s.channel_id','c.channel_id')->whereColumn('s.contact_id','c.contact_id'))
        ->where(function($b)use($codes){
            foreach($codes as $code=>$since){
                $b->orWhereRaw("(m.body::jsonb->>'text' = ? AND m.created_at >= to_timestamp(?))",['IMAGINE '.$code,$since]);
            }
        });
    $rows=$query->selectRaw("c.id as cid, substring(m.body::jsonb->>'text' from 9) as marker, floor(extract(epoch from min(m.created_at)))::bigint as stamp")
        ->groupByRaw("c.id,substring(m.body::jsonb->>'text' from 9)")->orderBy('stamp')->limit(401)->get();
    if(count($rows)>400)return ['status'=>'limit'];
    $one=[];
    foreach($rows as $r){
        need(isset($codes[$r->marker])&&(int)$r->stamp>=$codes[$r->marker]&&(int)$r->stamp<=$clock);
        $id=substr(hash_hmac('sha256','social2|'.$org.'|'.$channel.'|'.$r->cid,$key),0,40);
        if(!isset($one[$id]))$one[$id]=[[$r->marker,$id,(int)$r->stamp]];
        elseif($one[$id][0][2]===(int)$r->stamp)$one[$id][]=[$r->marker,$id,(int)$r->stamp];
    }
    if(count($one)>20)return ['status'=>'limit'];
    $out=[];
    foreach($one as $choices){
        // Duas origens concorrentes no mesmo segundo são ambíguas.
        if(count($choices)===1)$out[]=$choices[0];
    }
    return ['status'=>'ok','items'=>$out];
}
function socialCrmV2($db,string $uid,string $org,array $jobs):array {
    need($db->transactionLevel()>0&&count($jobs)<=20);
    need((int)$db->table('public.crm_private_trials')->where('organization_id',$org)->value('expires_at')>time());
    $db->selectOne('SELECT pg_advisory_xact_lock(hashtextextended(?::text,0))',['crm_private_quota|'.$org]);
    $base=$db->table('public.crm_private_leads')->where('organization_id',$org);
    $plan=[];$missing=0;
    foreach($jobs as $job){
        need(is_array($job)&&count($job)===4);
        [$key,$marker,$amount,$create]=$job;need(is_bool($create));
        need(is_string($key)&&preg_match('/^[0-9a-f]{40}$/D',$key)&&!isset($plan[$key]));
        need(preg_match('/^IS[0-9A-F]{18}$/D',$marker)&&is_int($amount)&&$amount>=0&&$amount<=100000000);
        $hex=hash('sha256','imagine-social-dev-v2|'.$org.'|'.$key);
        $id=substr($hex,0,8).'-'.substr($hex,8,4).'-8'.substr($hex,13,3).'-a'.substr($hex,17,3).'-'.substr($hex,20,12);
        $item=(clone $base)->where('id',$id)->lockForUpdate()->first(['id','stage','version','value_cents']);
        if(!$item&&!$create)return ['status'=>'missing'];
        if(!$item)$missing++;
        $plan[$key]=[$id,$item,$amount,$marker];
    }
    if($missing+(clone $base)->count()>20)return ['status'=>'limit'];
    if($missing){
        $funnel=$db->table('public.crm_private_funnels')->where('organization_id',$org)->orderBy('created_at')->orderBy('id')->value('id');
        need($funnel!==null);
    }
    $items=[];
    foreach($plan as $key=>[$id,$item,$amount,$marker]){
        if(!$item){
            $name='LEAD_TESTE_SOCIAL_'.substr($marker,2,10).'_'.strtoupper(substr($key,0,8));
            $db->table('public.crm_private_leads')->insert(['organization_id'=>$org,'id'=>$id,'stage'=>'new','title'=>$name,'funnel_id'=>$funnel,'created_at'=>time(),'value_cents'=>$amount]);
            $db->table('public.crm_private_events')->insert(['organization_id'=>$org,'id'=>(string)\Illuminate\Support\Str::uuid(),'object_id'=>$id,'actor_id'=>$uid,'action'=>'social.test.created','occurred_at'=>time()]);
            $item=(clone $base)->where('id',$id)->sole(['stage','version','value_cents']);
        }
        $items[]=[(string)$key,$item->stage,(int)$item->value_cents,(int)$item->version];
    }
    return ['status'=>'ok','items'=>$items];
}
