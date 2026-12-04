<?php
declare(strict_types=1);

// Stateless CI-only consumer: one provider per invocation. It has no Portal
// SQL or browser credential and no advertising-provider connection.
if(getenv('GITHUB_ACTIONS')!=='true'||getenv('PORTAL_PREVIEW_LOOPBACK_TEST')!=='1'
    ||$argc!==4) exit(1);
[$script,$company,$orderId,$provider]=$argv;
if(!preg_match('/\Ademo-[a-f0-9]{32}\z/D',$company)
    ||!preg_match('/\ATEST-[a-f0-9]{32}\z/D',$orderId)
    ||!in_array($provider,['google_ads','meta_ads'],true)) exit(1);

/** Every source read and persistence request is authenticated independently. */
function channelDraftRequest(string $method,string $path,string $company,string $key,?array $payload=null):array
{
    $body=$payload===null?'':json_encode($payload,
        JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES);
    if(strlen($body)>16384) throw new RuntimeException('Draft request exceeds its bounded contract');
    $stamp=(string)time();$nonce=bin2hex(random_bytes(16));
    $message=$method."\n".$path."\n".$company."\n".$stamp."\n".$nonce."\n".hash('sha256',$body);
    $signature=hash_hmac('sha256',$message,hex2bin($key));
    $headers=["X-F423-Company: $company","X-F423-Timestamp: $stamp",
        "X-F423-Nonce: $nonce","X-F423-Signature: $signature",
        'Content-Type: application/json','Accept: application/json'];
    $context=stream_context_create(['http'=>['method'=>$method,
        'header'=>implode("\r\n",$headers),'content'=>$body,'timeout'=>8,
        'ignore_errors'=>true,'follow_location'=>0]]);
    $raw=@file_get_contents('http://application:8080'.$path,false,$context);
    $status=(int)preg_replace('/^HTTP\/\S+\s+([0-9]+).*$/','$1',
        $http_response_header[0]??'HTTP/1.1 0');
    if($status!==200||!is_string($raw)) throw new RuntimeException('Draft request rejected');
    $result=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
    if(!is_array($result)) throw new RuntimeException('Invalid draft response');
    return $result;
}

/** Ignore JSON object ordering while preserving every field, type and list. */
function normalizeChannelDraft(mixed $value):mixed
{
    if(!is_array($value)) return $value;
    if(!array_is_list($value)) ksort($value,SORT_STRING);
    foreach($value as $key=>$item) $value[$key]=normalizeChannelDraft($item);
    return $value;
}

try {
    $file='/run/secrets/f423-performance-key';
    $stat=@stat($file);
    $key=@file_get_contents($file);
    if(!is_array($stat)||($stat['mode']&077)!==0||$stat['uid']!==70||$stat['size']!==64
        ||!is_string($key)||!preg_match('/\A[a-f0-9]{64}\z/D',$key)) {
        throw new RuntimeException('CI signing key unavailable');
    }
    require '/lab/F423ChannelCampaignDraft.php';
    $path='/_preview/portal/lab-s2s/orders/'.$orderId;
    $source=channelDraftRequest('GET',$path,$company,$key);
    if(($source['company_id']??null)!==$company||($source['order_id']??null)!==$orderId) {
        throw new RuntimeException('Source identity mismatch');
    }
    $draft=\Imagine\Performance\Commercial\F423ChannelCampaignDraft::build($source,$provider);
    $persisted=channelDraftRequest('POST',$path.'/channel-drafts',$company,$key,$draft);
    if(($persisted['schema']??null)!=='f423_persisted_channel_campaign_draft_ci_v1'
        ||($persisted['provider']??null)!==$provider
        ||($persisted['persisted_drafts']??null)!==1
        ||($persisted['draft_fingerprint']??null)!==$draft['draft_fingerprint']
        ||($persisted['definition_sha256']??null)!==$draft['definition_sha256']) {
        throw new RuntimeException('Persistence receipt mismatch');
    }
    foreach(['published','ads_connected','operational_enabled','ads_write_enabled','billable'] as $flag) {
        if(($persisted[$flag]??null)!==false) throw new RuntimeException('Unexpected draft operation');
    }
    $readback=channelDraftRequest('GET',$path,$company,$key);
    $expected=\Imagine\Performance\Commercial\F423ChannelCampaignDraft::build($readback,$provider);
    $stored=$readback['channel_campaign_drafts'][$provider]??null;
    if(($readback['company_id']??null)!==$company||($readback['order_id']??null)!==$orderId
        ||normalizeChannelDraft($stored)!==normalizeChannelDraft($draft)
        ||normalizeChannelDraft($expected)!==normalizeChannelDraft($draft)
        ||($readback['channels'][$provider]['campaign_state']??null)!=='internal_draft_unpublished'
        ||($readback['channel_plans'][$provider]['campaign_draft_created']??null)!==true) {
        throw new RuntimeException('Persisted draft readback mismatch');
    }
    echo "PASS F423 channel draft: own approved plan, exact briefing content, immutable unpublished readback\n";
} catch (Throwable) {
    // Do not expose the briefing, account identifiers, SQL details or signing key.
    fwrite(STDERR,"FAIL F423 channel draft: current approved channel or persisted draft validation failed\n");
    exit(1);
}
