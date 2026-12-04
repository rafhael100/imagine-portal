<?php
declare(strict_types=1);

// Stateless, isolated CI consumer. It uses the persisted buyer order and the
// real Performance domain code with synthetic authority callbacks only.
// This process has no Portal SQL credential, customer session, Ads or PSP API.
if(getenv('GITHUB_ACTIONS')!=='true'||getenv('PORTAL_PREVIEW_LOOPBACK_TEST')!=='1'
    ||$argc!==3) exit(1);
[$script,$company,$orderId]=$argv;
if(!preg_match('/\Ademo-[a-f0-9]{32}\z/D',$company)
    ||!preg_match('/\ATEST-[a-f0-9]{32}\z/D',$orderId)) exit(1);
$key=trim((string)@file_get_contents('/run/secrets/f423-performance-key'));
if(!preg_match('/\A[a-f0-9]{64}\z/D',$key)) exit(1);
require '/lab/SyntheticTwoChannelOrderReadiness.php';
require '/lab/AdministrativeAdsAccountMandateGate.php';
require '/lab/F423ChannelDiagnosticPlan.php';

function channelRequest(string $method,string $path,string $company,string $key,?array $payload=null):array
{
    $body=$payload===null?'':json_encode($payload,JSON_THROW_ON_ERROR);
    $stamp=(string)time();$nonce=bin2hex(random_bytes(16));
    $message=$method."\n".$path."\n".$company."\n".$stamp."\n".$nonce."\n".hash('sha256',$body);
    $signature=hash_hmac('sha256',$message,hex2bin($key));
    $headers=["X-F423-Company: $company","X-F423-Timestamp: $stamp",
        "X-F423-Nonce: $nonce","X-F423-Signature: $signature",'Content-Type: application/json'];
    $context=stream_context_create(['http'=>['method'=>$method,
        'header'=>implode("\r\n",$headers),'content'=>$body,'timeout'=>8,
        'ignore_errors'=>true,'follow_location'=>0]]);
    $raw=@file_get_contents('http://application:8080'.$path,false,$context);
    $status=(int)preg_replace('/^HTTP\/\S+\s+([0-9]+).*$/','$1',
        $http_response_header[0]??'HTTP/1.1 0');
    if($status!==200||!is_string($raw))
        throw new RuntimeException('Channel workflow HTTP failed: '.$status);
    $result=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
    if(!is_array($result))throw new RuntimeException('Invalid channel workflow response');
    return $result;
}

$path='/_preview/portal/lab-s2s/orders/'.$orderId;
$source=channelRequest('GET',$path,$company,$key);
$providers=array_keys($source['channels']??[]);sort($providers,SORT_STRING);
if(($source['schema']??null)!=='portal_f423_ci_authenticated_order_source_v1'
    ||($source['source']??null)!=='ci_only_portal_customer_purchase_pg18'
    ||($source['company_id']??null)!==$company||($source['order_id']??null)!==$orderId
    ||($source['purchase_state']??null)!=='synthetic_confirmed'
    ||($source['purchase_evidence']??null)!=='fake_provider_callback_only'
    ||($source['briefing_review_state']??null)!=='synthetic_buyer_approved'
    ||($source['approved_briefing_revision']??null)!==($source['order_revision']??null)
    ||($source['approved_briefing_sha256']??null)!==($source['briefing_submission_sha256']??null)
    ||!is_int($source['order_revision'])||$source['order_revision']<1
    ||!is_string($source['approved_briefing_sha256'])
    ||!preg_match('/\A[a-f0-9]{64}\z/D',$source['approved_briefing_sha256'])
    ||$providers!==['google_ads','meta_ads']
    ||($source['operational_enabled']??null)!==false
    ||($source['ads_write_enabled']??null)!==false||($source['billable']??null)!==false)
    throw new RuntimeException('Exact synthetic buyer order is required');
$sourceAlias='order_'.substr(hash('sha256',"f423-alias-v1\0".$company."\0".$orderId),0,32);
$accounts=['google_ads'=>'1234567890','meta_ads'=>'98765432109876'];
$channels=[];
foreach($providers as $provider) {
    $row=$source['channels'][$provider];
    if(($row['media_cents']??null)!==($provider==='google_ads'?100000:70000)
        ||($row['activation_cents']??null)!==49000
        ||($row['connection_state']??null)!=='not_connected'
        ||($row['campaign_state']??null)!=='not_created')
        throw new RuntimeException('Unexpected synthetic offer');
    $channels[$provider]=['account_id'=>$accounts[$provider],
        'media_cents'=>$row['media_cents'],'activation_cents'=>$row['activation_cents']];
}
$order=['order_id'=>$sourceAlias,'company_id'=>$company,
    'purchase_state'=>'synthetic_confirmed','purchase_evidence'=>'fake_provider_callback_only',
    'catalog_version'=>'performance-f423-v5-lab','activation_total_cents'=>98000,
    'channels'=>$channels,'briefing_revision'=>$source['order_revision'],
    'briefing_sha256'=>$source['approved_briefing_sha256']];
$briefing=['order_id'=>$sourceAlias,'company_id'=>$company,'state'=>'synthetic_review_approved',
    'revision'=>$order['briefing_revision'],'sha256'=>$order['briefing_sha256']];
$gateClass=\Imagine\Performance\Administration\AdministrativeAdsAccountMandateGate::class;
$principal='imagine_portal_s2s';$now=2000000000;
$service=['version'=>$gateClass::SERVICE_VERSION,'principal'=>$principal,'company_id'=>$company,
    'operation'=>$gateClass::OPERATION,'active'=>true,'revision'=>2,
    'expires_at'=>$now+600,'revoked_at'=>null];
$mandates=[];
foreach($providers as $provider) {
    $mandates[$provider][$accounts[$provider]]=[
        'version'=>$gateClass::VERSION,'company_id'=>$company,'service_principal'=>$principal,
        'provider'=>$provider,'account_id'=>$accounts[$provider],'purpose'=>$gateClass::PURPOSE,
        'operation'=>$gateClass::OPERATION,'consent_reference'=>'synthetic-test-only-'.$provider,
        'credential_ref'=>'opaque-lab-only-'.$provider,'status'=>'active','revision'=>2,
        'expires_at'=>$now+500,'revoked_at'=>null,
    ];
}
$gate=new $gateClass($principal,static fn():array=>$service,
    static fn(string $c,string $p,string $a):?array=>$c===$company?($mandates[$p][$a]??null):null,
    static fn():int=>$now);
$ledger=[];
$decision=\Imagine\Performance\Tests\Fixtures\SyntheticTwoChannelOrderReadiness::decide(
    $order,$briefing,static fn(string $c,string $p,string $a):?string=>$gate->lease($c,$p,$a),$ledger);
if(count($ledger)!==2)throw new RuntimeException('Both synthetic internal reviews are required');
$out=[];
foreach($providers as $provider) {
    if(($decision['channels'][$provider]['state']??null)!=='internal_review_only')
        throw new RuntimeException('Synthetic channel gate rejected');
    $accountHash=hash('sha256','f423-account-reference-v1:'.$accounts[$provider]);
    $state='internal_review_only';$reason='synthetic_gate_accepted_for_internal_review';
    $out[$provider]=['state'=>$state,'reason'=>$reason,'media_cents'=>$channels[$provider]['media_cents'],
        'account_fingerprint'=>$accountHash,
        'fingerprint'=>hash('sha256',implode("\0",[$company,$orderId,(string)$order['briefing_revision'],
            $order['briefing_sha256'],$provider,(string)$channels[$provider]['media_cents'],
            $accountHash,$state,$reason]))];
}
channelRequest('POST',$path.'/decisions',$company,$key,[
    'company_id'=>$company,'order_id'=>$orderId,'source_order_alias'=>$sourceAlias,
    'order_revision'=>$order['briefing_revision'],'briefing_sha256'=>$order['briefing_sha256'],
    'channels'=>$out,'operational_enabled'=>false,'ads_write_enabled'=>false,'billable'=>false,
]);
// The plan is built from a NEW HTTP read of the persisted decision, not the
// in-memory decision result. The Portal independently validates it under lock.
$persisted=channelRequest('GET',$path,$company,$key);
foreach($providers as $provider) {
    $plan=\Imagine\Performance\Commercial\F423ChannelDiagnosticPlan::build($persisted,$provider);
    channelRequest('POST',$path.'/channel-plans',$company,$key,$plan);
}
$readback=channelRequest('GET',$path,$company,$key);
foreach($providers as $provider) {
    $expected=\Imagine\Performance\Commercial\F423ChannelDiagnosticPlan::build($readback,$provider);
    if(($readback['channel_plans'][$provider]['plan_fingerprint']??null)!==$expected['plan_fingerprint'])
        throw new RuntimeException('Channel plan readback mismatch');
}
echo "PASS F423 channel plans: same SQL order, two independent persisted plans, no Ads operation\n";
