<?php
// Carregado pelo adaptador local da Imagine Conta. Não há rota HTTP para estas operações.
 if($op==='admin48.sourceV2'||$op==='admin48.reply21'){
    need($svc==='whatsapp'&&$app->environment('dev')&&Meta107::dev()&&is_array($value)&&in_array(count($value),[4,5],true));
    [$owner,$org,$clock,$sources]=$value;
    need($owner==='@@WU@@'&&$org==='@@WT@@');
    need(is_int($clock)&&abs(time()-$clock)<=60&&is_array($sources)&&count($sources)<=($op==='admin48.reply21'?100:20));
    need(Staff37::pilot($owner)&&DB::table('imw_split')->where(['owner_id'=>$owner,'company'=>$org])->whereNotNull('enrolled')->exists());
    need(DB::table('members as m')->join('tenants as t','t.id','=','m.tenant_id')->where(['m.user_id'=>$owner,'m.tenant_id'=>$org,'m.active'=>true,'m.role'=>'owner','t.active'=>true])->exists());
    need(!file_exists(storage_path('framework/finance78-'.hash('sha256',$org))));
    $channel=DB::table('channels')->where(['tenant_id'=>$org,'mode'=>'meta','waba_id'=>Meta107::TEST,'phone_number_id'=>Meta107::TEST_PHONE])->sole();
    need(Meta107::testChannel($channel));
    // Entrada do piloto. A lista de disparos permanece intocada. Apenas o Portal
    // autenticado vincula o remetente, por desafio temporário e confirmação.
    if($sources===[])done([$op==='admin48.reply21'?[]:['status'=>'ok','items'=>[]]]);
    $allowed=$value[4]??[];
    $pair=$op==='admin48.reply21'&&count($sources)===1&&($sources[0][0]??null)==='pair';
    need(is_array($allowed)&&array_is_list($allowed)&&count($allowed)>=1&&count($allowed)<=($pair?2:1));
    foreach($allowed as $fingerprint)need(is_string($fingerprint)&&preg_match('/^[a-f0-9]{64}$/D',$fingerprint));
    if($op==='admin48.reply21'){
        $secret=config('app.key');
        need(is_string($secret)&&strlen($secret)>=24);
        done([\App\Services\TenantDatabase::run($org,function()use($org,$channel,$clock,$sources,$allowed,$secret){
            return socialReplies21(DB::connection(),$org,$channel->id,$clock,$sources,$allowed,$secret);
        })]);
    }
    $codes=[];
    foreach($sources as $pair){
        need(is_array($pair)&&count($pair)===2);
        [$marker,$start]=$pair;
        need(preg_match('/^IS[0-9A-F]{18}$/D',$marker)&&is_int($start)&&$start<=$clock&&$start>$clock-2592000&&!isset($codes[$marker]));
        $codes[$marker]=$start;
    }
    $key=config('app.key');need(is_string($key)&&strlen($key)>=24);
    done([\App\Services\TenantDatabase::run($org,function()use($org,$channel,$clock,$codes,$allowed,$key){
        return socialSourcesV2(DB::connection(),$org,$channel->id,$clock,$codes,$allowed,$key);
    })]);
 }
 if($op==='admin48.pipelineV2'){
    need($svc==='crm'&&$crm&&\App\Homologation\Environment::enabled()&&is_array($value)&&count($value)===3);
    [$uid,$org,$jobs]=$value;
    need($uid==='@@CU@@'&&$org==='@@CO@@');
    need(Str::isUuid($uid)&&Str::isUuid($org)&&is_array($jobs)&&count($jobs)<=20);
    need(!file_exists(storage_path('framework/finance78-'.hash('sha256',$org))));
    $authV2=app(DatabaseSessionAuthority::class);
    done([$authV2->transaction(function()use($uid,$org,$jobs,$authV2){
        $account=$authV2->db->table('crm_private_accounts')->where('identity_id',$uid)->sole();
        need($account->role==='client'&&$account->team_role==='owner'&&$account->organization_id===$org&&$account->status==='active');
        $loginV2=$authV2->db->table('crm_auth_credentials')->where('identity_id',$uid)->sharedLock()->sole();
        need($loginV2->status==='federated' && $loginV2->factor_ciphertext===null && $loginV2->password_hash==='!');
        $db=DB::connection();
        \App\Homologation\Environment::assertConnection($db,'app');
        return (new PostgresActiveMembershipStore($db))->within(new PrincipalReference($uid),$org,function($m)use($uid,$org,$jobs,$db){
            need($m->tenantId===$org);
            return socialCrmV2($db,$uid,$org,$jobs);
        });
    })]);
 }
