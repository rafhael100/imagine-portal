<?php
declare(strict_types=1);

namespace App\Http\Controllers;

use App\Homologation\CustomerPreviewStore;
use App\Homologation\PreviewProfiles;
use Illuminate\Http\Request;

/**
 * F423 CI-only source readback. This is a REAL authenticated Portal HTTP
 * read of an RLS-scoped PostgreSQL purchase, NOT an S2S mandate issuer.
 * No consent approval, Ads connection, campaign or payment is created.
 * This endpoint is not registered outside the loopback CI preview.
 */
final class PerformanceOrderSnapshotLabController
{
    /**
     * Browser POST by the authenticated fake buyer. Approval is NOT an Ads
     * mandate or the later approval of a Performance plan.
     */
    public function approve(Request $request, string $id)
    {
        abort_unless(
            getenv('GITHUB_ACTIONS') === 'true'
            && getenv('PORTAL_PREVIEW_LOOPBACK_TEST') === '1'
            && config('app.env') === 'staging',404
        );
        abort_unless(preg_match('/\ATEST-[a-f0-9]{32}\z/D',$id)===1,404);
        abort_unless(array_diff(array_keys($request->all()),
            ['_token','revision','briefing_sha256','review_ack'])===[],422);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile) && ($profile['role']??null)==='client'
            && is_string($profile['customer_id']??null)
            && is_string($profile['id']??null),403);
        $v=$request->validate([
            'revision'=>'required|integer|min:1|max:100000',
            'briefing_sha256'=>['required','string','regex:/\A[a-f0-9]{64}\z/D'],
            'review_ack'=>'accepted',
        ]);
        $store=app(CustomerPreviewStore::class);
        abort_unless(is_array($store->read($profile['customer_id'],$id)),404);
        abort_unless($store->approveF423Briefing(
            $profile['customer_id'],$id,$profile['id'],(int)$v['revision'],$v['briefing_sha256']
        ),409,'A revisão mudou ou a confirmação fictícia não é válida.');
        return redirect('/_preview/portal/shop/orders/'.$id);
    }

    public function show(Request $request, string $id)
    {
        abort_unless(
            getenv('GITHUB_ACTIONS') === 'true'
            && getenv('PORTAL_PREVIEW_LOOPBACK_TEST') === '1'
            && config('app.env') === 'staging',
            404
        );
        abort_unless(preg_match('/\ATEST-[a-f0-9]{32}\z/D', $id) === 1, 404);
        $profile = app(PreviewProfiles::class)->current($request);
        abort_unless(
            is_array($profile)
            && ($profile['role'] ?? null) === 'client'
            && is_string($profile['customer_id'] ?? null),
            403
        );
        return $this->source($profile['customer_id'],$id);
    }

    /** Shared *verified-source* read: buyer session or authenticated CI S2S only. */
    public function source(string $owner, string $id)
    {
        abort_unless(getenv('GITHUB_ACTIONS')==='true'
            && getenv('PORTAL_PREVIEW_LOOPBACK_TEST')==='1'
            && config('app.env')==='staging'
            && preg_match('/\ATEST-[a-f0-9]{32}\z/D',$id)===1
            && preg_match('/\Ademo-[a-f0-9]{32}\z/D',$owner)===1,404);
        $store = app(CustomerPreviewStore::class);
        $order = $store->read($owner, $id);
        abort_unless(is_array($order) && ($order['product'] ?? null) === 'performance', 404);

        $offer = $order['offer_snapshot'] ?? null;
        abort_unless(is_array($offer), 409);
        $media = $offer['media_by_channel_cents'] ?? null;
        abort_unless(is_array($media), 409);
        $sandbox = $store->sandboxStatus($owner, $id);
        $confirmed = ($order['payment'] ?? null) === 'approved'
            && ($order['payment_source'] ?? null) === 'asaas_sandbox'
            && ($sandbox['state'] ?? null) === 'approved'
            && ($order['payment_hold'] ?? false) === false;

        // Saving a briefing is NOT review or approval of that revision.
        // Preserve the submission revision and digest as distinct fields.
        $briefing = $order['briefing'] ?? null;
        $submitted = is_array($briefing);
        $digest = $submitted ? hash('sha256', json_encode($briefing, JSON_THROW_ON_ERROR)) : null;
        $approval = $submitted
            ? $store->f423BriefingApproval($owner, $id, (int)$order['revision'], $digest)
            : null;
        $buyerApproved = is_array($approval)
            && ($approval['approval_kind'] ?? null) === 'ci_buyer_briefing_review';
        $channels = [];
        foreach (['google_ads', 'meta_ads'] as $provider) {
            if (!array_key_exists($provider, $media)) {
                continue;
            }
            abort_unless(is_int($media[$provider]) && $media[$provider] >= 0, 409);
            $channels[$provider] = [
                'media_cents' => $media[$provider],
                'activation_cents' => $offer['activation_per_channel_cents'] ?? null,
                'connection_state' => 'not_connected',
                'campaign_state' => 'not_created',
                'decision_state' => 'blocked',
                'decision_reason' => 'no_approved_briefing_or_verified_account_mandate',
            ];
        }
        abort_unless($channels !== [], 409);
        // Real PostgreSQL decisions by an authenticated LAB S2S consumer.
        // This is not a campaign draft and cannot imply operational readiness.
        $stored=$submitted && $buyerApproved
            ? app(\App\Homologation\F423PerformanceDecisionStore::class)->read(
                $owner,$id,(int)$order['revision'],$digest
              ) : [];
        $complete=count($stored)===count($channels);
        if($complete) {
            foreach($channels as $provider=>&$channel) {
                if(!isset($stored[$provider])
                    || $stored[$provider]['media_cents']!==$channel['media_cents']) {
                    $complete=false; break;
                }
                $channel['decision_state']=$stored[$provider]['state'];
                $channel['decision_reason']=$stored[$provider]['reason'];
                $channel['decision_fingerprint']=$stored[$provider]['fingerprint'];
                $channel['account_fingerprint']=$stored[$provider]['account_fingerprint'];
            }
            unset($channel);
        }
        if(!$complete) {
            foreach($channels as &$channel) {
                $channel['decision_state']='blocked';
                $channel['decision_reason']='incomplete_or_unverified_performance_decision';
                unset($channel['decision_fingerprint'],$channel['account_fingerprint']);
            }
            unset($channel);
        }
        $ready=0;
        if($complete) foreach($channels as $channel)
            if($channel['decision_state']==='internal_review_only') ++$ready;
        // Separate, per-channel buyer reviews; never inherit the other channel's approval.
        $channelPlans=$confirmed && $buyerApproved && $complete
            ? app(\App\Homologation\F423ChannelPlanStore::class)
                ->read($owner,$id,(int)$order['revision'],$digest)
            : [];
        $approvedChannelPlans=count(array_filter($channelPlans,
            static fn(array $item):bool=>($item['buyer_plan_approved']??false)===true));
        // Draft visibility follows the exact current approval for that provider.
        // The immutable plan ledger keeps its own campaign_draft_created=false;
        // only this buyer/source projection reports the persisted next step.
        $channelDrafts=[];
        $storedChannelDrafts=$confirmed && $buyerApproved && $complete && $approvedChannelPlans>0
            ? app(\App\Homologation\F423ChannelCampaignDraftStore::class)
                ->read($owner,$id,(int)$order['revision'],$digest)
            : [];
        foreach($storedChannelDrafts as $provider=>$channelDraft) {
            if(!isset($channels[$provider],$channelPlans[$provider])
                || ($channelPlans[$provider]['buyer_plan_approved']??false)!==true
                || ($channelDraft['provider']??null)!==$provider
                || ($channelDraft['plan_fingerprint']??null)!==$channelPlans[$provider]['plan_fingerprint']) {
                continue;
            }
            $channelDrafts[$provider]=$channelDraft;
            $channels[$provider]['campaign_state']='internal_draft_unpublished';
            $channelPlans[$provider]['campaign_draft_created']=true;
        }
        // CI-only versioned diagnostic: never a draft, buyer plan approval
        // or Ads operation. Only from the already persisted Google decision.
        $googleOnly=count($channels)===1 && isset($channels['google_ads']);
        $plan=$confirmed && $buyerApproved && $complete && $googleOnly
            && $channels['google_ads']['decision_state']==='internal_review_only'
            ? app(\App\Homologation\F423GoogleDiagnosticPlanStore::class)
                ->read($owner,$id,(int)$order['revision'],$digest)
            : null;
        // A distinct, insert-only, internal UNPUBLISHED draft exists only after
        // the exact buyer-approved plan. It is neither an Ads campaign nor a lease.
        $draft=is_array($plan) && ($plan['buyer_plan_approved']??false)===true
            ? app(\App\Homologation\F423GoogleCampaignDraftStore::class)
               ->read($owner,$id,(int)$order['revision'],$digest)
            : null;
        if(is_array($draft)) {
            $channels['google_ads']['campaign_state']='internal_draft_unpublished';
            $plan['campaign_draft_created']=true;
        }
        $draftProviders=array_fill_keys(array_keys($channelDrafts),true);
        if(is_array($draft)) $draftProviders['google_ads']=true;
        // Fixture dates are persisted independently of the unpublished draft.
        // Two complete, exact OFFLINE samples only; never Google analytics.
        $samples=is_array($draft)
            ? app(\App\Homologation\F423GoogleMonitoringSampleStore::class)
               ->read($owner,$id,(int)$order['revision'],$digest,$draft['draft_fingerprint'])
            : [];
        // Suggestion is only based on exact persisted OFFLINE samples and
        // is NOT buyer-approved or applied to any Ads campaign.
        $proposal=count($samples)===2 && is_array($draft)
            ? app(\App\Homologation\F423GoogleOfflineImprovementStore::class)
                ->read($owner,$id,(int)$order['revision'],$digest,$draft['draft_fingerprint'])
            : null;
        // A signed OFFLINE fixture result exists only after distinct buyer approval.
        // This receipt never sets campaign/Ads application or operational consent.
        $offlineResult=is_array($proposal)&&($proposal['separate_approval_recorded']??false)===true
            ? app(\App\Homologation\F423GoogleOfflineImprovementStore::class)
                 ->readOfflineApplication($owner,$id,(int)$order['revision'],$digest,
                    $proposal['proposal_fingerprint'])
            : null;
        $response = [
            'channel_plans'=>$channelPlans,
            'approved_channel_plans_count'=>$approvedChannelPlans,
            'channel_plans_approved'=>$channels!==[] && $approvedChannelPlans===count($channels),
            'channel_campaign_drafts'=>$channelDrafts,
            'channel_campaign_drafts_count'=>count($channelDrafts),
            'offline_improvement_simulation' => $offlineResult,
            'improvement_proposal' => $proposal,
            'monitoring_samples' => $samples,
            'monitoring_state' => count($samples)===2 ? 'two_dated_offline_fixture_samples' : 'not_started',
            'internal_campaign_draft' => $draft,
            'diagnostic_plan' => $plan,
            'plan_approved' => is_array($plan) && ($plan['buyer_plan_approved']??false)===true,
            'campaign_drafts_created' => count($draftProviders),
            'schema' => 'portal_f423_ci_authenticated_order_source_v1',
            'source' => 'ci_only_portal_customer_purchase_pg18',
            'order_id' => $order['id'],
            'company_id' => $owner,
            'order_revision' => $order['revision'],
            'purchase_state' => $confirmed ? 'synthetic_confirmed' : 'pending_or_unverified',
            'purchase_evidence' => $confirmed ? 'fake_provider_callback_only' : null,
            'onboarding_state' => $buyerApproved ? 'briefing_approved_synthetic' : ($submitted ? 'briefing_submitted_unreviewed' : 'awaiting_briefing'),
            'briefing_submission_revision' => $submitted ? $order['revision'] : null,
            'briefing_submission_sha256' => $submitted
                ? $digest
                : null,
            'briefing_review_state' => $buyerApproved ? 'synthetic_buyer_approved' : 'not_approved',
            'approved_briefing_revision' => $buyerApproved ? $order['revision'] : null,
            'approved_briefing_sha256' => $buyerApproved ? $digest : null,
            'approved_briefing' => $buyerApproved ? $briefing : null,
            'briefing_review_actor' => $buyerApproved ? $approval['approved_by'] : null,
            'channels' => $channels,
            'ready_channels_count' => $ready,
            'decision_persisted_by_performance' => $complete,
            'performance_s2s_proven' => $complete,
            'operational_enabled' => false,
            'ads_write_enabled' => false,
            'billable' => false,
        ];
        return response()->json($response)->withHeaders([
            'Cache-Control' => 'no-store, private',
            'X-Robots-Tag' => 'noindex, nofollow',
        ]);
    }

    /**
     * CI-only browser receipt from the OTHER container's live, HMAC-signed
     * PAUSED staging ledger. Not an Ads activation, delivery or contract.
     * Never accepts a mock URL, account authority or fingerprint from buyer input.
     */
    public function pausedStageReceipt(Request $request, string $id)
    {
        abort_unless(getenv('GITHUB_ACTIONS')==='true'
          && getenv('PORTAL_PREVIEW_LOOPBACK_TEST')==='1'
          && config('app.env')==='staging'
          && preg_match('/\ATEST-[a-f0-9]{32}\z/D',$id)===1,404);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile)
          && ($profile['role']??null)==='client'
          && is_string($profile['customer_id']??null)
          && is_string($profile['id']??null),403);
        $snap=$this->source($profile['customer_id'],$id)->getData(true);
        $plan=$snap['diagnostic_plan']??null;
        $draft=$snap['internal_campaign_draft']??null;
        abort_unless(
          ($snap['briefing_review_actor']??null)===$profile['id']
          && ($snap['purchase_state']??null)==='synthetic_confirmed'
          && ($snap['briefing_review_state']??null)==='synthetic_buyer_approved'
          && ($snap['plan_approved']??null)===true
          && ($snap['campaign_drafts_created']??null)===1
          && array_keys($snap['channels']??[])===['google_ads']
          && ($snap['channels']['google_ads']['decision_state']??null)==='internal_review_only'
          && ($snap['channels']['google_ads']['connection_state']??null)==='not_connected'
          && ($snap['channels']['google_ads']['campaign_state']??null)==='internal_draft_unpublished'
          && ($snap['operational_enabled']??null)===false
          && ($snap['ads_write_enabled']??null)===false
          && ($snap['billable']??null)===false
          && is_array($plan) && is_array($draft)
          && ($draft['state']??null)==='ci_internal_unpublished'
          && ($draft['published']??null)===false
          && ($draft['ads_connected']??null)===false
          && ($draft['plan_fingerprint']??null)===($plan['plan_fingerprint']??null)
          && is_int($snap['approved_briefing_revision']??null)
          && ($snap['approved_briefing_revision']??null)===($snap['order_revision']??null),404);

        $secret='/run/secrets/f423-performance-key';
        $stat=@stat($secret);
        abort_unless(is_array($stat)&&($stat['mode']&077)===0
          && $stat['uid']===82 && $stat['size']===64,503);
        $hex=@file_get_contents($secret);
        abort_unless(is_string($hex)&&preg_match('/\A[a-f0-9]{64}\z/D',$hex)===1,503);
        $sig=hash_hmac('sha256',"GET\n/stage-state\n",hex2bin($hex));
        unset($hex);
        // Fixed name on the Docker internal network. Never follow redirects;
        // do not use user supplied host/path or expose the machine signature.
        $context=stream_context_create(['http'=>[
          'method'=>'GET','header'=>"X-F423-Mock-Signature: $sig\r\n",
          'timeout'=>3,'follow_location'=>0,'ignore_errors'=>true]]);
        $raw=@file_get_contents('http://f423-mock-stage:8100/stage-state',false,$context);
        $status=0;
        if(isset($http_response_header[0])
          && preg_match('/\AHTTP\/\S+\s+([0-9]{3})/',$http_response_header[0],$m))
          $status=(int)$m[1];
        if($status===404) abort(404);
        abort_unless($status===200 && is_string($raw) && strlen($raw)<=2048,503);
        try { $receipt=json_decode($raw,true,8,JSON_THROW_ON_ERROR); }
        catch (\Throwable) { abort(503); }
        $record=$receipt['record']??null;
        $packet=is_array($record)?($record['packet']??null):null;
        $expected=[
          'schema'=>'f423_paused_stage_ci_v1',
          'company_id'=>$profile['customer_id'],'order_id'=>$id,
          'order_revision'=>$snap['approved_briefing_revision'],
          'briefing_sha256'=>$snap['approved_briefing_sha256'],
          'provider'=>'google_ads',
          'plan_fingerprint'=>$plan['plan_fingerprint'],
          'draft_fingerprint'=>$draft['draft_fingerprint'],
          'stage_state'=>'ci_staged_paused_not_delivered',
          'activated'=>false,'delivered'=>false,'published'=>false,
          'ads_write_enabled'=>false,'operational_enabled'=>false,'billable'=>false
        ];
        // Associative map order from HTTP JSON is irrelevant; exact fields,
        // values, types and zero side effects are mandatory.
        $packetExact=is_array($packet)&&count($packet)===count($expected);
        if($packetExact) foreach($expected as $field=>$value) {
            if(!array_key_exists($field,$packet) || $packet[$field]!==$value) {
                $packetExact=false; break;
            }
        }
        abort_unless(is_array($receipt)&&is_array($record)&&$packetExact
          && ($receipt['schema']??null)==='f423_paused_stage_read_ci_v1'
          && ($record['stage_count']??null)===1
          && ($receipt['activated']??null)===false
          && ($receipt['delivered']??null)===false
          && ($receipt['published']??null)===false
          && ($receipt['external_ads_calls']??null)===0,409);
        return response()->view('portal.preview.f423-google-paused-stage-receipt',[
          'id'=>$id,'revision'=>$snap['order_revision'],
          'briefingSha'=>$snap['approved_briefing_sha256'],
          'planSha'=>$plan['plan_fingerprint'],
          'draftSha'=>$draft['draft_fingerprint'],
          'stageState'=>$packet['stage_state'],
        ])->header('Cache-Control','no-store, private');
    }

    /**
     * Buyer-visible evidence of ONE CI mock exercise, not activation/delivery.
     * The pre-existing live PAUSED receipt is the mandatory first gate: it
     * rechecks the buyer's session, real PG18 order, revision and mock state.
     * A second independent HMAC GET checks the exercise without trusting any
     * buyer-supplied endpoint, signature, fixture authority or account token.
     */
    public function mockActivationReceipt(Request $request, string $id)
    {
        $this->pausedStageReceipt($request,$id);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile) && ($profile['role']??null)==='client'
          && is_string($profile['customer_id']??null),403);
        $snap=$this->source($profile['customer_id'],$id)->getData(true);
        $plan=$snap['diagnostic_plan']??null;
        $draft=$snap['internal_campaign_draft']??null;
        abort_unless(is_array($plan) && is_array($draft),404);

        $secret='/run/secrets/f423-performance-key';
        $stat=@stat($secret);
        abort_unless(is_array($stat) && ($stat['mode']&077)===0
          && $stat['uid']===82 && $stat['size']===64,503);
        $hex=@file_get_contents($secret);
        abort_unless(is_string($hex)
          && preg_match('/\A[a-f0-9]{64}\z/D',$hex)===1,503);
        $sig=hash_hmac('sha256',"GET\n/exercise-state\n",hex2bin($hex));
        unset($hex);
        $context=stream_context_create(['http'=>[
          'method'=>'GET','header'=>"X-F423-Mock-Signature: $sig\r\n",
          'timeout'=>3,'follow_location'=>0,'ignore_errors'=>true]]);
        $raw=@file_get_contents('http://f423-mock-activation:8101/exercise-state',
            false,$context);
        $status=0;
        if(isset($http_response_header[0])
          && preg_match('/\AHTTP\/\S+\s+([0-9]{3})/',$http_response_header[0],$m))
          $status=(int)$m[1];
        if($status===404) abort(404);
        abort_unless($status===200 && is_string($raw)
          && strlen($raw)<=2048,503);
        try { $receipt=json_decode($raw,true,10,JSON_THROW_ON_ERROR); }
        catch (\Throwable) { abort(503); }
        $record=is_array($receipt)?($receipt['record']??null):null;
        $packet=is_array($record)?($record['packet']??null):null;
        $expected=[
          'schema'=>'f423_mock_activation_ci_v1',
          'fixture_decision'=>'ci_explicit_exact_draft_exercise_only',
          'company_id'=>$profile['customer_id'],
          'order_id'=>$id,
          'order_revision'=>$snap['approved_briefing_revision'],
          'briefing_sha256'=>$snap['approved_briefing_sha256'],
          'provider'=>'google_ads',
          'plan_fingerprint'=>$plan['plan_fingerprint'],
          'draft_fingerprint'=>$draft['draft_fingerprint'],
          'simulator_action'=>'exercise_mock_activation',
          'external_ads_allowed'=>false,
          'provider_activated'=>false,'delivered'=>false,'published'=>false,
          'ads_write_enabled'=>false,'operational_enabled'=>false,
          'billable'=>false,
        ];
        $match=is_array($packet)&&count($packet)===count($expected)+1;
        if($match) foreach($expected as $field=>$value) {
            if(!array_key_exists($field,$packet) || $packet[$field]!==$value) {
                $match=false; break;
            }
        }
        abort_unless($match
          && is_string($packet['stage_sha256']??null)
          && preg_match('/\A[a-f0-9]{64}\z/D',$packet['stage_sha256'])===1
          && count($packet)===count($expected)+1
          && ($receipt['schema']??null)==='f423_mock_activation_read_ci_v1'
          && ($record['exercise_count']??null)===1
          && ($record['state']??null)==='ci_mock_activation_exercised_not_delivered'
          && ($receipt['simulator_activated']??null)===true
          && ($receipt['provider_activated']??null)===false
          && ($receipt['delivered']??null)===false
          && ($receipt['published']??null)===false
          && ($receipt['billable']??null)===false
          && ($receipt['external_ads_calls']??null)===0,409);
        return response()->view('portal.preview.f423-google-mock-activation-receipt',[
          'id'=>$id,'revision'=>$snap['order_revision'],
          'briefingSha'=>$snap['approved_briefing_sha256'],
          'planSha'=>$plan['plan_fingerprint'],
          'draftSha'=>$draft['draft_fingerprint'],
          'stageSha'=>$packet['stage_sha256'],
          'exerciseState'=>$record['state'],
        ])->header('Cache-Control','no-store, private')
          ->header('X-Robots-Tag','noindex, nofollow');
    }

    /** The buyer sees the exact immutable lab plan in the browser, separate from briefing. */
    public function planReviewForm(Request $request,string $id)
    {
        abort_unless(getenv('GITHUB_ACTIONS')==='true'
          && getenv('PORTAL_PREVIEW_LOOPBACK_TEST')==='1'
          && config('app.env')==='staging',404);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile)&&($profile['role']??null)==='client'
          && is_string($profile['customer_id']??null),403);
        $snapshot=$this->source($profile['customer_id'],$id)->getData(true);
        $plan=$snapshot['diagnostic_plan']??null;
        abort_unless(is_array($plan) && count($snapshot['channels'])===1
          && isset($snapshot['channels']['google_ads'])
          && ($snapshot['purchase_state']??null)==='synthetic_confirmed'
          && ($snapshot['briefing_review_state']??null)==='synthetic_buyer_approved'
          && $plan['plan_version']===1,404);
        return response()->view('portal.preview.f423-google-plan-review',[
            'id'=>$id,'revision'=>$snapshot['order_revision'],'plan'=>$plan
        ])->header('Cache-Control','no-store, private');
    }

    /** Explicit CSRF-protected buyer approval, does NOT grant account consent or create campaign. */
    public function approvePlan(Request $request,string $id)
    {
        abort_unless(getenv('GITHUB_ACTIONS')==='true'
          && getenv('PORTAL_PREVIEW_LOOPBACK_TEST')==='1'
          && config('app.env')==='staging',404);
        abort_unless(array_diff(array_keys($request->all()),
          ['_token','revision','plan_version','plan_fingerprint','approval_ack'])===[],422);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile)&&($profile['role']??null)==='client'
          && is_string($profile['customer_id']??null)
          && is_string($profile['id']??null),403);
        $v=$request->validate([
          'revision'=>'required|integer|min:1|max:100000',
          'plan_version'=>'required|integer|in:1',
          'plan_fingerprint'=>['required','string','regex:/\A[a-f0-9]{64}\z/D'],
          'approval_ack'=>'accepted'
        ]);
        $source=$this->source($profile['customer_id'],$id)->getData(true);
        abort_unless(is_array($source['diagnostic_plan']??null)
          && count($source['channels']??[])===1
          && isset($source['channels']['google_ads'])
          && $source['purchase_state']==='synthetic_confirmed'
          && $source['briefing_review_state']==='synthetic_buyer_approved'
          && (int)$source['order_revision']===(int)$v['revision']
          && (int)$source['diagnostic_plan']['plan_version']===(int)$v['plan_version']
          && hash_equals($source['diagnostic_plan']['plan_fingerprint'],$v['plan_fingerprint']),409);
        abort_unless(app(\App\Homologation\F423GoogleDiagnosticPlanStore::class)->approve(
            $profile['customer_id'],$id,$profile['id'],
            (int)$v['revision'],(int)$v['plan_version'],$v['plan_fingerprint']
        ),409,'O plano mudou ou o comprador não tem autorização.');
        return redirect('/_preview/portal/shop/orders/'.$id.'/plan-review');
    }
    /** Separate explicit browser review of the exact OFFLINE improvement only. */
    public function improvementReviewForm(Request $request,string $id)
    {
        abort_unless(getenv('GITHUB_ACTIONS')==='true'
          && getenv('PORTAL_PREVIEW_LOOPBACK_TEST')==='1'
          && config('app.env')==='staging',404);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile)&&($profile['role']??null)==='client'
          && is_string($profile['customer_id']??null),403);
        $snapshot=$this->source($profile['customer_id'],$id)->getData(true);
        $proposal=$snapshot['improvement_proposal']??null;
        abort_unless(is_array($proposal)
          && ($snapshot['purchase_state']??null)==='synthetic_confirmed'
          && ($snapshot['briefing_review_state']??null)==='synthetic_buyer_approved'
          && ($snapshot['plan_approved']??null)===true
          && ($snapshot['campaign_drafts_created']??null)===1
          && count($snapshot['channels']??[])===1
          && isset($snapshot['channels']['google_ads'])
          && ($proposal['proposal_version']??null)===1,404);
        return response()->view('portal.preview.f423-google-improvement-review',[
          'id'=>$id,'revision'=>$snapshot['order_revision'],'proposal'=>$proposal
        ])->header('Cache-Control','no-store, private');
    }

    /** Buyer session + CSRF, immutable proposal revision/SHA; no Ads rights. */
    public function approveImprovement(Request $request,string $id)
    {
        abort_unless(getenv('GITHUB_ACTIONS')==='true'
          && getenv('PORTAL_PREVIEW_LOOPBACK_TEST')==='1'
          && config('app.env')==='staging',404);
        abort_unless(array_diff(array_keys($request->all()),
          ['_token','revision','proposal_version','proposal_fingerprint','approval_ack'])===[],422);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile)&&($profile['role']??null)==='client'
          && is_string($profile['customer_id']??null)
          && is_string($profile['id']??null),403);
        $v=$request->validate([
          'revision'=>'required|integer|min:1|max:100000',
          'proposal_version'=>'required|integer|in:1',
          'proposal_fingerprint'=>['required','string','regex:/\A[a-f0-9]{64}\z/D'],
          'approval_ack'=>'accepted',
        ]);
        $source=$this->source($profile['customer_id'],$id)->getData(true);
        $proposal=$source['improvement_proposal']??null;
        abort_unless(is_array($proposal)
          && count($source['channels']??[])===1
          && isset($source['channels']['google_ads'])
          && ($source['purchase_state']??null)==='synthetic_confirmed'
          && ($source['briefing_review_state']??null)==='synthetic_buyer_approved'
          && ($source['plan_approved']??null)===true
          && ($source['campaign_drafts_created']??null)===1
          && (int)$source['order_revision']===(int)$v['revision']
          && (int)$proposal['proposal_version']===(int)$v['proposal_version']
          && hash_equals($proposal['proposal_fingerprint'],$v['proposal_fingerprint']),409);
        abort_unless(app(\App\Homologation\F423GoogleOfflineImprovementStore::class)->approve(
          $profile['customer_id'],$id,$profile['id'],(int)$v['revision'],
          (int)$v['proposal_version'],$v['proposal_fingerprint']
        ),409,'Proposta offline alterada ou comprador sem autorização.');
        return redirect('/_preview/portal/shop/orders/'.$id.'/improvement-review');
    }

}
