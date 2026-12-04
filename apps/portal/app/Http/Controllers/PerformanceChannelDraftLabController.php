<?php
declare(strict_types=1);

namespace App\Http\Controllers;

use App\Homologation\PreviewProfiles;
use Illuminate\Http\Request;

/** Read-only buyer presentation of each channel's current internal draft. */
final class PerformanceChannelDraftLabController
{
    public function show(Request $request, string $id)
    {
        abort_unless(getenv('GITHUB_ACTIONS') === 'true'
            && getenv('PORTAL_PREVIEW_LOOPBACK_TEST') === '1'
            && config('app.env') === 'staging'
            && preg_match('/\ATEST-[a-f0-9]{32}\z/D', $id) === 1, 404);
        $buyer = app(PreviewProfiles::class)->current($request);
        abort_unless(is_array($buyer) && ($buyer['role'] ?? null) === 'client'
            && is_string($buyer['customer_id'] ?? null)
            && is_string($buyer['id'] ?? null), 403);

        $snapshot = app(PerformanceOrderSnapshotLabController::class)
            ->source($buyer['customer_id'], $id)->getData(true);
        $channels = [];
        foreach ($snapshot['channels'] as $provider => $channel) {
            $plan = $snapshot['channel_plans'][$provider] ?? null;
            $channels[$provider] = [
                'label' => $provider === 'google_ads' ? 'Google Ads' : 'Meta Ads',
                'media_cents' => $channel['media_cents'],
                'plan_approved' => is_array($plan)
                    && ($plan['buyer_plan_approved'] ?? false) === true
                    && ($plan['plan_approval_state'] ?? null) === 'synthetic_buyer_approved',
                'draft' => $snapshot['channel_campaign_drafts'][$provider] ?? null,
            ];
        }

        return response()->view('portal.preview.f423-channel-drafts', [
            'orderId' => $id,
            'revision' => $snapshot['order_revision'],
            'channels' => $channels,
        ])->header('Cache-Control', 'no-store, private')
            ->header('X-Robots-Tag', 'noindex, nofollow');
    }
}
