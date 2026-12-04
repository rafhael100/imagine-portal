<?php
declare(strict_types=1);

namespace App\Homologation;

use PDO;
use RuntimeException;

/**
 * Persistent, per-channel PLAN review for the isolated F423 rehearsal.
 * A buyer approval never grants account access or permits campaign publication.
 */
final class F423ChannelPlanStore
{
    private const MINIMUM_MEDIA_CENTS = ['google_ads' => 100000, 'meta_ads' => 70000];

    private const FIXTURES = [
        'google_ads' => [1000, 40, 2, 'review_search_terms_only'],
        'meta_ads' => [2000, 60, 3, 'review_creative_audience_only'],
    ];

    public function __construct(private PDO $db, private CustomerPreviewStore $customer) {}

    /** Only plans for the current paid, reviewed order revision are visible. */
    public function read(string $owner, string $order, int $revision, string $digest): array
    {
        if (!self::validScope($owner, $order, $revision) || !self::digest($digest)) return [];

        return $this->customer->withVerifiedScope($owner, function () use ($owner, $order, $revision, $digest): array {
            // Keep the order stable for the whole read, including its approvals.
            $current = $this->currentOrder($owner, $order, $revision, $digest, false);
            if ($current === null) return [];
            $q = $this->db->prepare("SELECT p.*, a.approved_by, a.plan_fingerprint AS approved_fingerprint
                FROM purchase_rehearsal.f423_channel_plans p
                JOIN purchase_rehearsal.f423_performance_decisions d
                  ON d.customer_id=p.customer_id AND d.order_id=p.order_id
                 AND d.order_revision=p.order_revision AND d.provider=p.provider
                 AND d.briefing_sha256=p.briefing_sha256
                 AND d.decision_fingerprint=p.decision_fingerprint
                 AND d.media_cents=p.media_cents AND d.decision_state='internal_review_only'
                LEFT JOIN purchase_rehearsal.f423_channel_plan_approvals a
                  ON a.customer_id=p.customer_id AND a.order_id=p.order_id
                 AND a.order_revision=p.order_revision AND a.provider=p.provider
                 AND a.briefing_sha256=p.briefing_sha256 AND a.plan_version=p.plan_version
                 AND a.plan_fingerprint=p.plan_fingerprint
                WHERE p.customer_id=? AND p.order_id=? AND p.order_revision=?
                  AND p.briefing_sha256=? ORDER BY p.provider");
            $q->execute([$owner, $order, $revision, $digest]);
            $out = [];
            foreach ($q->fetchAll(PDO::FETCH_ASSOC) as $row) {
                $provider = $row['provider'];
                if (!array_key_exists($provider, $current['media'])
                    || (int)$row['media_cents'] !== $current['media'][$provider]) continue;
                $payload = self::payloadFromRow($owner, $order, $row);
                self::assertPayload($owner, $order, $payload);
                $approved = $row['approved_by'] === $current['reviewer']
                    && is_string($row['approved_fingerprint'])
                    && hash_equals($row['plan_fingerprint'], $row['approved_fingerprint']);
                $out[$provider] = [
                    'provider' => $provider,
                    'state' => $row['plan_state'],
                    'plan_version' => (int)$row['plan_version'],
                    'diagnostic_version' => (int)$row['diagnostic_version'],
                    'metric_origin' => $row['metric_origin'],
                    'sample_impressions' => (int)$row['sample_impressions'],
                    'sample_clicks' => (int)$row['sample_clicks'],
                    'sample_conversions' => (int)$row['sample_conversions'],
                    'media_cents' => (int)$row['media_cents'],
                    'proposed_action' => $row['proposed_action'],
                    'plan_fingerprint' => $row['plan_fingerprint'],
                    'decision_fingerprint' => $row['decision_fingerprint'],
                    'buyer_plan_approved' => $approved,
                    'plan_approval_state' => $approved ? 'synthetic_buyer_approved' : 'not_approved',
                    'campaign_draft_created' => false,
                    'operational_enabled' => false,
                    'ads_write_enabled' => false,
                    'billable' => false,
                ];
            }
            return $out;
        });
    }

    /** Store one immutable plan without affecting any other channel's review. */
    public function persist(string $owner, string $order, array $payload): array
    {
        self::assertPayload($owner, $order, $payload);
        return $this->customer->withVerifiedScope($owner, function () use ($owner, $order, $payload): array {
            $current = $this->currentOrder($owner, $order, $payload['order_revision'], $payload['briefing_sha256'], true);
            $provider = $payload['provider'];
            if ($current === null || ($current['media'][$provider] ?? null) !== $payload['media_cents']) {
                throw new RuntimeException('Channel plan does not match the current reviewed purchase');
            }
            $q = $this->db->prepare("SELECT decision_fingerprint, decision_state, media_cents
                FROM purchase_rehearsal.f423_performance_decisions
                WHERE customer_id=? AND order_id=? AND order_revision=?
                  AND briefing_sha256=? AND provider=?");
            $q->execute([$owner, $order, $payload['order_revision'], $payload['briefing_sha256'], $provider]);
            $decision = $q->fetch(PDO::FETCH_ASSOC);
            if (!is_array($decision) || $decision['decision_state'] !== 'internal_review_only'
                || (int)$decision['media_cents'] !== $payload['media_cents']
                || !hash_equals($decision['decision_fingerprint'], $payload['decision_fingerprint'])) {
                throw new RuntimeException('Channel has no matching internal-review decision');
            }
            $q = $this->db->prepare("INSERT INTO purchase_rehearsal.f423_channel_plans
                (customer_id, order_id, order_revision, briefing_sha256, provider,
                 diagnostic_version, plan_version, decision_fingerprint, metric_origin,
                 sample_impressions, sample_clicks, sample_conversions, media_cents,
                 proposed_action, plan_state, plan_fingerprint)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (customer_id, order_id, order_revision, provider, plan_version) DO NOTHING");
            $q->execute([$owner, $order, $payload['order_revision'], $payload['briefing_sha256'], $provider,
                $payload['diagnostic_version'], $payload['plan_version'], $payload['decision_fingerprint'],
                $payload['metric_origin'], $payload['sample_impressions'], $payload['sample_clicks'],
                $payload['sample_conversions'], $payload['media_cents'], $payload['proposed_action'],
                $payload['plan_state'], $payload['plan_fingerprint']]);
            $q = $this->db->prepare("SELECT * FROM purchase_rehearsal.f423_channel_plans
                WHERE customer_id=? AND order_id=? AND order_revision=? AND provider=? AND plan_version=?");
            $q->execute([$owner, $order, $payload['order_revision'], $provider, $payload['plan_version']]);
            $rows = $q->fetchAll(PDO::FETCH_ASSOC);
            if (count($rows) !== 1) throw new RuntimeException('Conflicting channel plan replay');
            $savedPayload = self::payloadFromRow($owner, $order, $rows[0]);
            $submittedPayload = $payload;
            ksort($savedPayload); ksort($submittedPayload);
            if ($savedPayload !== $submittedPayload) {
                throw new RuntimeException('Conflicting channel plan replay');
            }
            $q = $this->db->prepare("SELECT approved_by, plan_fingerprint
                FROM purchase_rehearsal.f423_channel_plan_approvals
                WHERE customer_id=? AND order_id=? AND order_revision=?
                  AND briefing_sha256=? AND provider=? AND plan_version=?");
            $q->execute([$owner, $order, $payload['order_revision'], $payload['briefing_sha256'],
                $provider, $payload['plan_version']]);
            $approval = $q->fetch(PDO::FETCH_ASSOC);
            $approved = is_array($approval) && $approval['approved_by'] === $current['reviewer']
                && hash_equals($approval['plan_fingerprint'], $payload['plan_fingerprint']);
            return ['provider' => $provider, 'persisted_plans' => 1,
                'plan_state' => 'awaiting_separate_approval',
                'plan_fingerprint' => $payload['plan_fingerprint'],
                'campaign_drafts_created' => 0, 'plan_approved' => $approved];
        });
    }

    /** A separate buyer acknowledgement is required for every exact channel plan. */
    public function approve(
        string $owner, string $order, string $buyer, string $provider,
        int $revision, int $version, string $fingerprint
    ): bool {
        if (!self::validScope($owner, $order, $revision) || !isset(self::FIXTURES[$provider])
            || !preg_match('/\Ademo-[a-z0-9-]{3,40}\z/D', $buyer)
            || $version !== 1 || !self::digest($fingerprint)) return false;
        return $this->customer->withVerifiedScope($owner, function () use ($owner, $order, $buyer, $provider, $revision, $version, $fingerprint): bool {
            $current = $this->currentOrder($owner, $order, $revision, null, true);
            if ($current === null || $current['reviewer'] !== $buyer
                || !array_key_exists($provider, $current['media'])) return false;
            $q = $this->db->prepare("SELECT p.* FROM purchase_rehearsal.f423_channel_plans p
                JOIN purchase_rehearsal.f423_performance_decisions d
                  ON d.customer_id=p.customer_id AND d.order_id=p.order_id
                 AND d.order_revision=p.order_revision AND d.provider=p.provider
                 AND d.briefing_sha256=p.briefing_sha256
                 AND d.decision_fingerprint=p.decision_fingerprint
                 AND d.media_cents=p.media_cents AND d.decision_state='internal_review_only'
                WHERE p.customer_id=? AND p.order_id=? AND p.order_revision=?
                  AND p.briefing_sha256=? AND p.provider=? AND p.plan_version=?
                  AND p.plan_state='awaiting_separate_approval'");
            $q->execute([$owner, $order, $revision, $current['digest'], $provider, $version]);
            $plan = $q->fetch(PDO::FETCH_ASSOC);
            if (!is_array($plan) || (int)$plan['media_cents'] !== $current['media'][$provider]
                || !hash_equals($plan['plan_fingerprint'], $fingerprint)) return false;
            self::assertPayload($owner, $order, self::payloadFromRow($owner, $order, $plan));
            $q = $this->db->prepare("INSERT INTO purchase_rehearsal.f423_channel_plan_approvals
                (customer_id, order_id, order_revision, briefing_sha256, provider,
                 plan_version, plan_fingerprint, approved_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (customer_id, order_id, order_revision, provider, plan_version) DO NOTHING");
            $q->execute([$owner, $order, $revision, $current['digest'], $provider, $version, $fingerprint, $buyer]);
            $q = $this->db->prepare("SELECT briefing_sha256, plan_fingerprint, approved_by
                FROM purchase_rehearsal.f423_channel_plan_approvals
                WHERE customer_id=? AND order_id=? AND order_revision=? AND provider=? AND plan_version=?");
            $q->execute([$owner, $order, $revision, $provider, $version]);
            $rows = $q->fetchAll(PDO::FETCH_ASSOC);
            return count($rows) === 1 && $rows[0]['approved_by'] === $buyer
                && hash_equals($rows[0]['briefing_sha256'], $current['digest'])
                && hash_equals($rows[0]['plan_fingerprint'], $fingerprint);
        });
    }

    /** Must run inside the customer scope transaction; locks prevent stale approvals. */
    private function currentOrder(string $owner, string $order, int $revision, ?string $digest, bool $write): ?array
    {
        $lock = $write ? 'FOR UPDATE' : 'FOR SHARE';
        $q = $this->db->prepare("SELECT revision, product, payment, payment_source,
            payment_hold, briefing, offer_snapshot FROM purchase_rehearsal.customer_orders
            WHERE customer_id=? AND id=? $lock");
        $q->execute([$owner, $order]);
        $row = $q->fetch(PDO::FETCH_ASSOC);
        if (!is_array($row) || $row['product'] !== 'performance'
            || $row['payment'] !== 'approved' || $row['payment_source'] !== 'asaas_sandbox'
            || !in_array($row['payment_hold'], [false, 'f', 0, '0'], true)
            || (int)$row['revision'] !== $revision || !is_string($row['briefing'])) return null;
        $briefing = json_decode($row['briefing'], true, 512, JSON_THROW_ON_ERROR);
        if (!is_array($briefing)) return null;
        $currentDigest = hash('sha256', json_encode($briefing, JSON_THROW_ON_ERROR));
        if ($digest !== null && !hash_equals($currentDigest, $digest)) return null;
        $offer = json_decode((string)$row['offer_snapshot'], true, 512, JSON_THROW_ON_ERROR);
        $media = $offer['media_by_channel_cents'] ?? null;
        if (!is_array($media) || $media === [] || ($offer['activation_per_channel_cents'] ?? null) !== 49000) return null;
        foreach ($media as $provider => $amount) {
            if (!isset(self::FIXTURES[$provider]) || !is_int($amount) || $amount < self::MINIMUM_MEDIA_CENTS[$provider] || $amount > 100000000) return null;
        }
        $q = $this->db->prepare("SELECT 1 FROM purchase_rehearsal.sandbox_payment_intents
            WHERE order_id=? AND state='approved' LIMIT 1");
        $q->execute([$order]);
        if ($q->fetchColumn() === false) return null;
        $q = $this->db->prepare("SELECT approved_by FROM purchase_rehearsal.f423_briefing_reviews
            WHERE customer_id=? AND order_id=? AND order_revision=? AND briefing_sha256=?");
        $q->execute([$owner, $order, $revision, $currentDigest]);
        $reviewer = $q->fetchColumn();
        if (!is_string($reviewer) || !preg_match('/\Ademo-[a-z0-9-]{3,40}\z/D', $reviewer)) return null;
        return ['digest' => $currentDigest, 'media' => $media, 'reviewer' => $reviewer];
    }

    private static function validScope(string $owner, string $order, int $revision): bool
    {
        return preg_match('/\Ademo-[a-f0-9]{32}\z/D', $owner) === 1
            && preg_match('/\ATEST-[a-f0-9]{32}\z/D', $order) === 1 && $revision > 0;
    }

    private static function digest(mixed $value): bool
    {
        return is_string($value) && preg_match('/\A[a-f0-9]{64}\z/D', $value) === 1;
    }

    private static function assertPayload(string $owner, string $order, array $p): void
    {
        $expected = ['schema', 'company_id', 'order_id', 'order_revision', 'briefing_sha256',
            'provider', 'diagnostic_version', 'plan_version', 'decision_fingerprint', 'metric_origin',
            'sample_impressions', 'sample_clicks', 'sample_conversions', 'media_cents', 'proposed_action',
            'plan_state', 'plan_fingerprint', 'operational_enabled', 'campaign_draft_created', 'billable'];
        $keys = array_keys($p);
        sort($keys); sort($expected);
        if ($keys !== $expected || $p['schema'] !== 'f423_channel_diagnostic_plan_ci_v1'
            || $p['company_id'] !== $owner || $p['order_id'] !== $order
            || !is_int($p['order_revision']) || !self::validScope($owner, $order, $p['order_revision'])
            || !self::digest($p['briefing_sha256']) || !self::digest($p['decision_fingerprint'])
            || !self::digest($p['plan_fingerprint']) || !is_string($p['provider'])
            || !isset(self::FIXTURES[$p['provider']]) || $p['diagnostic_version'] !== 1 || $p['plan_version'] !== 1
            || $p['metric_origin'] !== 'ci_synthetic_fixture_no_ads'
            || !is_int($p['media_cents']) || $p['media_cents'] < self::MINIMUM_MEDIA_CENTS[$p['provider']] || $p['media_cents'] > 100000000
            || $p['plan_state'] !== 'awaiting_separate_approval' || $p['operational_enabled'] !== false
            || $p['campaign_draft_created'] !== false || $p['billable'] !== false) {
            throw new RuntimeException('Invalid synthetic channel plan contract');
        }
        [$impressions, $clicks, $conversions, $action] = self::FIXTURES[$p['provider']];
        if ($p['sample_impressions'] !== $impressions || $p['sample_clicks'] !== $clicks
            || $p['sample_conversions'] !== $conversions || $p['proposed_action'] !== $action) {
            throw new RuntimeException('Invalid channel diagnostic fixture');
        }
        $fingerprint = hash('sha256', implode("\0", ['f423-channel-plan-v1', $owner, $order,
            (string)$p['order_revision'], $p['briefing_sha256'], $p['provider'], $p['decision_fingerprint'],
            (string)$p['diagnostic_version'], (string)$p['plan_version'], $p['metric_origin'],
            (string)$p['sample_impressions'], (string)$p['sample_clicks'], (string)$p['sample_conversions'],
            (string)$p['media_cents'], $p['proposed_action'], $p['plan_state']]));
        if (!hash_equals($fingerprint, $p['plan_fingerprint'])) {
            throw new RuntimeException('Channel plan fingerprint mismatch');
        }
    }

    private static function payloadFromRow(string $owner, string $order, array $row): array
    {
        return ['schema' => 'f423_channel_diagnostic_plan_ci_v1', 'company_id' => $owner,
            'order_id' => $order, 'order_revision' => (int)$row['order_revision'],
            'briefing_sha256' => $row['briefing_sha256'], 'provider' => $row['provider'],
            'diagnostic_version' => (int)$row['diagnostic_version'], 'plan_version' => (int)$row['plan_version'],
            'decision_fingerprint' => $row['decision_fingerprint'], 'metric_origin' => $row['metric_origin'],
            'sample_impressions' => (int)$row['sample_impressions'], 'sample_clicks' => (int)$row['sample_clicks'],
            'sample_conversions' => (int)$row['sample_conversions'], 'media_cents' => (int)$row['media_cents'],
            'proposed_action' => $row['proposed_action'], 'plan_state' => $row['plan_state'],
            'plan_fingerprint' => $row['plan_fingerprint'], 'operational_enabled' => false,
            'campaign_draft_created' => false, 'billable' => false];
    }
}
