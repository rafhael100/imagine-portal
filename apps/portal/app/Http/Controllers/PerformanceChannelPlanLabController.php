<?php
declare(strict_types=1);

namespace App\Http\Controllers;

use App\Homologation\F423ChannelPlanStore;
use App\Homologation\PreviewProfiles;
use Illuminate\Http\Request;

/** Buyer-facing, independent channel reviews in the isolated F423 rehearsal. */
final class PerformanceChannelPlanLabController
{
    private function buyer(Request $request,string $id):array
    {
        abort_unless(getenv('GITHUB_ACTIONS')==='true'
            && getenv('PORTAL_PREVIEW_LOOPBACK_TEST')==='1'
            && config('app.env')==='staging'
            && preg_match('/\ATEST-[a-f0-9]{32}\z/D',$id)===1,404);
        $profile=app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($profile)&&($profile['role']??null)==='client'
            && is_string($profile['customer_id']??null)
            && is_string($profile['id']??null),403);
        return $profile;
    }

    public function show(Request $request,string $id)
    {
        $buyer=$this->buyer($request,$id);
        $snapshot=app(PerformanceOrderSnapshotLabController::class)
            ->source($buyer['customer_id'],$id)->getData(true);
        $channels=[];
        foreach($snapshot['channels'] as $provider=>$channel) {
            $channels[$provider]=[
                'label'=>$provider==='google_ads'?'Google Ads':'Meta Ads',
                'media_cents'=>$channel['media_cents'],
                'decision_state'=>$channel['decision_state'],
                'plan'=>$snapshot['channel_plans'][$provider]??null,
                'draft'=>$snapshot['channel_campaign_drafts'][$provider]??null,
            ];
        }
        return response()->view('portal.preview.f423-channel-plans',[
            'orderId'=>$id,'revision'=>$snapshot['order_revision'],
            'briefingDigest'=>$snapshot['approved_briefing_sha256'],
            'channels'=>$channels,
        ])->header('Cache-Control','no-store, private')
          ->header('X-Robots-Tag','noindex, nofollow');
    }

    public function approve(Request $request,string $id,string $provider)
    {
        $buyer=$this->buyer($request,$id);
        abort_unless(in_array($provider,['google_ads','meta_ads'],true),404);
        abort_unless(array_diff(array_keys($request->all()),
            ['_token','order_revision','plan_version','plan_fingerprint','ack_plan'])===[],422);
        $v=$request->validate([
            'order_revision'=>'required|integer|min:1|max:100000',
            'plan_version'=>'required|integer|in:1',
            'plan_fingerprint'=>['required','string','regex:/\A[a-f0-9]{64}\z/D'],
            'ack_plan'=>'accepted',
        ]);
        $snapshot=app(PerformanceOrderSnapshotLabController::class)
            ->source($buyer['customer_id'],$id)->getData(true);
        $plan=$snapshot['channel_plans'][$provider]??null;
        abort_unless(is_array($plan)
            && ($snapshot['purchase_state']??null)==='synthetic_confirmed'
            && ($snapshot['briefing_review_state']??null)==='synthetic_buyer_approved'
            && ($snapshot['briefing_review_actor']??null)===$buyer['id']
            && ($snapshot['channels'][$provider]['decision_state']??null)==='internal_review_only'
            && $snapshot['order_revision']===(int)$v['order_revision']
            && $plan['plan_version']===(int)$v['plan_version']
            && hash_equals($plan['plan_fingerprint'],$v['plan_fingerprint']),409,
            'O plano mudou. Reabra a revisão deste canal antes de aprovar.');
        abort_unless(app(F423ChannelPlanStore::class)->approve(
            $buyer['customer_id'],$id,$buyer['id'],$provider,
            (int)$v['order_revision'],(int)$v['plan_version'],$v['plan_fingerprint']
        ),409,'Não foi possível confirmar esta revisão do plano.');
        return redirect()->route('portal.preview.f423.channel-plans',['id'=>$id]);
    }
}
