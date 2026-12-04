<?php
declare(strict_types=1);

namespace App\Homologation;

use PDO;
use RuntimeException;

/**
 * Immutable internal campaign previews for the isolated F423 rehearsal.
 * Approval of one channel's plan never approves another channel or publication.
 */
final class F423ChannelCampaignDraftStore
{
    private const SCHEMA = 'f423_channel_campaign_draft_ci_v1';
    private const MINIMUM_MEDIA_CENTS = ['google_ads' => 100000, 'meta_ads' => 70000];
    private const PLAN_FIXTURES = [
        'google_ads' => [1000, 40, 2, 'review_search_terms_only'],
        'meta_ads' => [2000, 60, 3, 'review_creative_audience_only'],
    ];
    private const DEFINITION_KEYS = [
        'name', 'campaign_type', 'objective', 'audience', 'group_kind', 'group_name',
        'ad_headline', 'ad_text', 'call_to_action', 'destination_url', 'asset_reference',
        'materials_note', 'review_requirements',
    ];

    public function __construct(private PDO $db, private CustomerPreviewStore $customer) {}

    /** Return only drafts still bound to the current paid, reviewed order. */
    public function read(string $owner, string $order, int $revision, string $digest): array
    {
        if (!self::validScope($owner, $order, $revision) || !self::digest($digest)) return [];

        return $this->customer->withVerifiedScope($owner, function () use ($owner, $order, $revision, $digest): array {
            $current = $this->currentOrder($owner, $order, $revision, $digest, false);
            if ($current === null) return [];
            $plans = $this->approvedPlans($owner, $order, $revision, $current);
            if ($plans === []) return [];
            $q = $this->db->prepare("SELECT * FROM purchase_rehearsal.f423_channel_internal_drafts
                WHERE customer_id=? AND order_id=? AND order_revision=? AND briefing_sha256=?
                ORDER BY provider");
            $q->execute([$owner, $order, $revision, $digest]);
            $out = [];
            foreach ($q->fetchAll(PDO::FETCH_ASSOC) as $row) {
                $provider = $row['provider'];
                if (!isset($plans[$provider])) continue;
                $expected = self::expectedPayload($owner, $order, $revision, $provider, $current, $plans[$provider]);
                $saved = self::payloadFromRow($row);
                if (self::normalized($saved) !== self::normalized($expected)) continue;
                $out[$provider] = $saved;
            }
            return $out;
        });
    }

    /** Signed CI S2S only; one exact buyer-approved channel plan per request. */
    public function persist(string $owner, string $order, array $payload): array
    {
        self::assertEnvelope($owner, $order, $payload);

        return $this->customer->withVerifiedScope($owner, function () use ($owner, $order, $payload): array {
            $revision = $payload['order_revision'];
            $provider = $payload['provider'];
            $current = $this->currentOrder($owner, $order, $revision, $payload['briefing_sha256'], true);
            if ($current === null || ($current['media'][$provider] ?? null) !== $payload['media_cents']) {
                throw new RuntimeException('Channel draft does not match the current reviewed purchase');
            }
            $plans = $this->approvedPlans($owner, $order, $revision, $current);
            if (!isset($plans[$provider])) throw new RuntimeException('Exact channel plan approval missing');
            $expected = self::expectedPayload($owner, $order, $revision, $provider, $current, $plans[$provider]);
            if (self::normalized($payload) !== self::normalized($expected)) {
                throw new RuntimeException('Channel draft content or approval binding mismatch');
            }

            $q = $this->db->prepare("INSERT INTO purchase_rehearsal.f423_channel_internal_drafts
                (payload_schema, customer_id, order_id, order_revision, briefing_sha256, provider,
                 decision_fingerprint, plan_version, plan_fingerprint, approved_by, draft_version,
                 draft_state, draft_origin, currency, media_cents, budget_scope, definition,
                 definition_sha256, draft_fingerprint, published, ads_connected,
                 operational_enabled, ads_write_enabled, billable)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?::jsonb, ?, ?,
                    false, false, false, false, false)
                ON CONFLICT (customer_id, order_id, order_revision, provider, plan_version, draft_version)
                DO NOTHING");
            $q->execute([$expected['schema'], $owner, $order, $revision, $expected['briefing_sha256'],
                $provider, $expected['decision_fingerprint'], $expected['plan_version'],
                $expected['plan_fingerprint'], $expected['plan_approved_by'], $expected['draft_version'],
                $expected['draft_state'], $expected['draft_origin'], $expected['currency'],
                $expected['media_cents'], $expected['budget_scope'], self::canonicalJson($expected['definition']),
                $expected['definition_sha256'], $expected['draft_fingerprint']]);
            $q = $this->db->prepare("SELECT * FROM purchase_rehearsal.f423_channel_internal_drafts
                WHERE customer_id=? AND order_id=? AND order_revision=? AND provider=?
                  AND plan_version=? AND draft_version=?");
            $q->execute([$owner, $order, $revision, $provider, $expected['plan_version'], $expected['draft_version']]);
            $rows = $q->fetchAll(PDO::FETCH_ASSOC);
            if (count($rows) !== 1
                || self::normalized(self::payloadFromRow($rows[0])) !== self::normalized($expected)) {
                throw new RuntimeException('Conflicting channel draft replay');
            }
            return ['provider' => $provider, 'persisted_drafts' => 1, 'draft_version' => 1,
                'draft_state' => $expected['draft_state'], 'draft_fingerprint' => $expected['draft_fingerprint'],
                'definition_sha256' => $expected['definition_sha256'], 'published' => false,
                'ads_connected' => false, 'operational_enabled' => false,
                'ads_write_enabled' => false, 'billable' => false];
        });
    }

    /** Called only within the existing signed scope transaction; never nests it. */
    private function currentOrder(string $owner, string $order, int $revision, string $digest, bool $write): ?array
    {
        $lock = $write ? 'FOR UPDATE' : 'FOR SHARE';
        $q = $this->db->prepare("SELECT revision, product, payment, payment_source, payment_hold,
            briefing, offer_snapshot FROM purchase_rehearsal.customer_orders
            WHERE customer_id=? AND id=? $lock");
        $q->execute([$owner, $order]);
        $row = $q->fetch(PDO::FETCH_ASSOC);
        if (!is_array($row) || $row['product'] !== 'performance'
            || $row['payment'] !== 'approved' || $row['payment_source'] !== 'asaas_sandbox'
            || !self::isFalse($row['payment_hold']) || (int)$row['revision'] !== $revision
            || !is_string($row['briefing'])) return null;
        $briefing = json_decode($row['briefing'], true, 512, JSON_THROW_ON_ERROR);
        if (!is_array($briefing) || !self::sameKeys($briefing, ['business', 'goal', 'audience', 'materials'])) return null;
        foreach ($briefing as $value) {
            if (!is_string($value)) return null;
            $length = preg_match_all('/./us', $value);
            if ($length === false || $length < 1 || $length > 200) return null;
        }
        // This existing digest protocol preserves the stored briefing key order.
        $currentDigest = hash('sha256', json_encode($briefing, JSON_THROW_ON_ERROR));
        if (!hash_equals($currentDigest, $digest)) return null;
        $offer = json_decode((string)$row['offer_snapshot'], true, 512, JSON_THROW_ON_ERROR);
        $media = is_array($offer) ? ($offer['media_by_channel_cents'] ?? null) : null;
        if (!is_array($media) || $media === [] || ($offer['activation_per_channel_cents'] ?? null) !== 49000) return null;
        foreach ($media as $provider => $amount) {
            if (!isset(self::MINIMUM_MEDIA_CENTS[$provider]) || !is_int($amount)
                || $amount < self::MINIMUM_MEDIA_CENTS[$provider] || $amount > 100000000) return null;
        }
        $q = $this->db->prepare("SELECT 1 FROM purchase_rehearsal.sandbox_payment_intents
            WHERE order_id=? AND state='approved' LIMIT 1");
        $q->execute([$order]);
        if ($q->fetchColumn() === false) return null;
        $q = $this->db->prepare("SELECT approved_by FROM purchase_rehearsal.f423_briefing_reviews
            WHERE customer_id=? AND order_id=? AND order_revision=? AND briefing_sha256=?");
        $q->execute([$owner, $order, $revision, $currentDigest]);
        $reviewer = $q->fetchColumn();
        if (!self::buyer($reviewer)) return null;
        return ['digest' => $currentDigest, 'briefing' => $briefing, 'media' => $media, 'reviewer' => $reviewer];
    }

    /** Independently validate each approved plan, including its immutable source. */
    private function approvedPlans(string $owner, string $order, int $revision, array $current): array
    {
        $q = $this->db->prepare("SELECT p.*, a.approved_by, d.account_fingerprint,
                d.source_order_alias, d.decision_reason, d.decision_state AS source_decision_state
            FROM purchase_rehearsal.f423_channel_plans p
            JOIN purchase_rehearsal.f423_channel_plan_approvals a
              ON a.customer_id=p.customer_id AND a.order_id=p.order_id
             AND a.order_revision=p.order_revision AND a.provider=p.provider
             AND a.plan_version=p.plan_version AND a.briefing_sha256=p.briefing_sha256
             AND a.plan_fingerprint=p.plan_fingerprint
            JOIN purchase_rehearsal.f423_performance_decisions d
              ON d.customer_id=p.customer_id AND d.order_id=p.order_id
             AND d.order_revision=p.order_revision AND d.provider=p.provider
             AND d.briefing_sha256=p.briefing_sha256 AND d.decision_fingerprint=p.decision_fingerprint
             AND d.media_cents=p.media_cents AND d.decision_state='internal_review_only'
            WHERE p.customer_id=? AND p.order_id=? AND p.order_revision=? AND p.briefing_sha256=?
              AND a.approved_by=? AND a.review_kind='ci_explicit_buyer_channel_plan_approval'
              AND p.plan_state='awaiting_separate_approval' ORDER BY p.provider");
        $q->execute([$owner, $order, $revision, $current['digest'], $current['reviewer']]);
        $out = [];
        foreach ($q->fetchAll(PDO::FETCH_ASSOC) as $row) {
            $provider = $row['provider'];
            if (!isset(self::PLAN_FIXTURES[$provider]) || !array_key_exists($provider, $current['media'])
                || (int)$row['media_cents'] !== $current['media'][$provider]
                || (int)$row['diagnostic_version'] !== 1 || (int)$row['plan_version'] !== 1
                || $row['metric_origin'] !== 'ci_synthetic_fixture_no_ads'
                || $row['decision_state'] !== 'internal_review_only'
                || $row['source_decision_state'] !== 'internal_review_only'
                || $row['decision_reason'] !== 'synthetic_gate_accepted_for_internal_review'
                || !self::isFalse($row['operational_enabled']) || !self::isFalse($row['campaign_draft_created'])
                || !self::isFalse($row['billable']) || !self::digest($row['account_fingerprint'])
                || !self::digest($row['decision_fingerprint']) || !self::digest($row['plan_fingerprint'])
                || $row['source_order_alias'] !== 'order_'.substr(hash('sha256', "f423-alias-v1\0".$owner."\0".$order), 0, 32)) continue;
            [$impressions, $clicks, $conversions, $action] = self::PLAN_FIXTURES[$provider];
            if ((int)$row['sample_impressions'] !== $impressions || (int)$row['sample_clicks'] !== $clicks
                || (int)$row['sample_conversions'] !== $conversions || $row['proposed_action'] !== $action) continue;
            $decisionFingerprint = hash('sha256', implode("\0", [$owner, $order, (string)$revision,
                $current['digest'], $provider, (string)$current['media'][$provider], $row['account_fingerprint'],
                $row['source_decision_state'], $row['decision_reason']]));
            $planFingerprint = hash('sha256', implode("\0", ['f423-channel-plan-v1', $owner, $order,
                (string)$revision, $current['digest'], $provider, $decisionFingerprint, '1', '1',
                $row['metric_origin'], (string)$impressions, (string)$clicks, (string)$conversions,
                (string)$current['media'][$provider], $action, $row['plan_state']]));
            if (!hash_equals($decisionFingerprint, $row['decision_fingerprint'])
                || !hash_equals($planFingerprint, $row['plan_fingerprint'])) continue;
            $out[$provider] = ['decision_fingerprint' => $decisionFingerprint,
                'plan_fingerprint' => $planFingerprint, 'approved_by' => $row['approved_by']];
        }
        return $out;
    }

    private static function expectedPayload(
        string $owner, string $order, int $revision, string $provider, array $current, array $plan
    ): array {
        $briefing = $current['briefing'];
        $google = $provider === 'google_ads';
        $definition = [
            'name' => $briefing['business'].($google ? ' | Google Ads' : ' | Meta Ads'),
            'campaign_type' => $google ? 'search' : 'social',
            'objective' => $briefing['goal'],
            'audience' => $briefing['audience'],
            'group_kind' => $google ? 'ad_group' : 'ad_set',
            'group_name' => $google ? 'Grupo inicial' : 'Conjunto inicial',
            'ad_headline' => $briefing['business'],
            'ad_text' => $briefing['goal'],
            'call_to_action' => 'Saiba mais',
            'destination_url' => null,
            'asset_reference' => null,
            'materials_note' => $briefing['materials'],
            'review_requirements' => $google
                ? ['destination', 'search_terms', 'tracking', 'ad_content']
                : ['destination', 'audience_settings', 'creative_asset', 'tracking', 'ad_content'],
        ];
        $definitionDigest = hash('sha256', "f423-channel-definition-v1\0".self::canonicalJson($definition));
        $draftFingerprint = hash('sha256', implode("\0", ['f423-channel-draft-v1', $owner, $order,
            (string)$revision, $current['digest'], $provider, $plan['decision_fingerprint'], '1',
            $plan['plan_fingerprint'], $plan['approved_by'], '1', 'ci_internal_unpublished',
            'ci_approved_synthetic_briefing', 'BRL', (string)$current['media'][$provider],
            'approved_order_channel_total', $definitionDigest]));
        return ['schema' => self::SCHEMA, 'company_id' => $owner, 'order_id' => $order,
            'order_revision' => $revision, 'briefing_sha256' => $current['digest'], 'provider' => $provider,
            'decision_fingerprint' => $plan['decision_fingerprint'], 'plan_version' => 1,
            'plan_fingerprint' => $plan['plan_fingerprint'], 'plan_approved_by' => $plan['approved_by'],
            'draft_version' => 1, 'draft_state' => 'ci_internal_unpublished',
            'draft_origin' => 'ci_approved_synthetic_briefing', 'currency' => 'BRL',
            'media_cents' => $current['media'][$provider], 'budget_scope' => 'approved_order_channel_total',
            'definition' => $definition, 'definition_sha256' => $definitionDigest,
            'draft_fingerprint' => $draftFingerprint, 'published' => false, 'ads_connected' => false,
            'operational_enabled' => false, 'ads_write_enabled' => false, 'billable' => false];
    }

    private static function assertEnvelope(string $owner, string $order, array $p): void
    {
        $keys = ['schema', 'company_id', 'order_id', 'order_revision', 'briefing_sha256', 'provider',
            'decision_fingerprint', 'plan_version', 'plan_fingerprint', 'plan_approved_by',
            'draft_version', 'draft_state', 'draft_origin', 'currency', 'media_cents', 'budget_scope',
            'definition', 'definition_sha256', 'draft_fingerprint', 'published', 'ads_connected',
            'operational_enabled', 'ads_write_enabled', 'billable'];
        if (!self::sameKeys($p, $keys) || $p['schema'] !== self::SCHEMA
            || $p['company_id'] !== $owner || $p['order_id'] !== $order
            || !is_int($p['order_revision']) || !self::validScope($owner, $order, $p['order_revision'])
            || !self::digest($p['briefing_sha256']) || !is_string($p['provider'])
            || !isset(self::MINIMUM_MEDIA_CENTS[$p['provider']])
            || !self::digest($p['decision_fingerprint']) || $p['plan_version'] !== 1
            || !self::digest($p['plan_fingerprint']) || !self::buyer($p['plan_approved_by'])
            || $p['draft_version'] !== 1 || $p['draft_state'] !== 'ci_internal_unpublished'
            || $p['draft_origin'] !== 'ci_approved_synthetic_briefing' || $p['currency'] !== 'BRL'
            || !is_int($p['media_cents']) || $p['media_cents'] < self::MINIMUM_MEDIA_CENTS[$p['provider']]
            || $p['media_cents'] > 100000000 || $p['budget_scope'] !== 'approved_order_channel_total'
            || !is_array($p['definition']) || !self::sameKeys($p['definition'], self::DEFINITION_KEYS)
            || !self::digest($p['definition_sha256']) || !self::digest($p['draft_fingerprint'])
            || $p['published'] !== false || $p['ads_connected'] !== false || $p['operational_enabled'] !== false
            || $p['ads_write_enabled'] !== false || $p['billable'] !== false) {
            throw new RuntimeException('Invalid internal channel draft contract');
        }
    }

    private static function payloadFromRow(array $row): array
    {
        return ['schema' => $row['payload_schema'], 'company_id' => $row['customer_id'],
            'order_id' => $row['order_id'], 'order_revision' => (int)$row['order_revision'],
            'briefing_sha256' => $row['briefing_sha256'], 'provider' => $row['provider'],
            'decision_fingerprint' => $row['decision_fingerprint'], 'plan_version' => (int)$row['plan_version'],
            'plan_fingerprint' => $row['plan_fingerprint'], 'plan_approved_by' => $row['approved_by'],
            'draft_version' => (int)$row['draft_version'], 'draft_state' => $row['draft_state'],
            'draft_origin' => $row['draft_origin'], 'currency' => $row['currency'],
            'media_cents' => (int)$row['media_cents'], 'budget_scope' => $row['budget_scope'],
            'definition' => json_decode((string)$row['definition'], true, 512, JSON_THROW_ON_ERROR),
            'definition_sha256' => $row['definition_sha256'], 'draft_fingerprint' => $row['draft_fingerprint'],
            'published' => !self::isFalse($row['published']), 'ads_connected' => !self::isFalse($row['ads_connected']),
            'operational_enabled' => !self::isFalse($row['operational_enabled']),
            'ads_write_enabled' => !self::isFalse($row['ads_write_enabled']), 'billable' => !self::isFalse($row['billable'])];
    }

    private static function canonicalJson(array $value): string
    {
        return json_encode(self::normalized($value), JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    }

    private static function normalized(mixed $value): mixed
    {
        if (!is_array($value)) return $value;
        if (!array_is_list($value)) ksort($value, SORT_STRING);
        foreach ($value as $key => $child) $value[$key] = self::normalized($child);
        return $value;
    }

    private static function sameKeys(array $value, array $expected): bool
    {
        $actual = array_keys($value);
        sort($actual, SORT_STRING); sort($expected, SORT_STRING);
        return $actual === $expected;
    }

    private static function validScope(string $owner, string $order, int $revision): bool
    {
        return preg_match('/\Ademo-[a-f0-9]{32}\z/D', $owner) === 1
            && preg_match('/\ATEST-[a-f0-9]{32}\z/D', $order) === 1 && $revision >= 1 && $revision <= 100000;
    }

    private static function buyer(mixed $value): bool
    {
        return is_string($value) && preg_match('/\Ademo-[a-z0-9-]{3,40}\z/D', $value) === 1;
    }

    private static function digest(mixed $value): bool
    {
        return is_string($value) && preg_match('/\A[a-f0-9]{64}\z/D', $value) === 1;
    }

    private static function isFalse(mixed $value): bool
    {
        return in_array($value, [false, 'f', 0, '0'], true);
    }
}
