-- Disposable F423 CI: detailed internal drafts after each channel's plan approval.
-- These immutable presentation models never authorize provider access or publication.
BEGIN;
DO $guard$
DECLARE prerequisite text;
BEGIN
 IF current_database()<>'portal_purchase_rehearsal'
    OR current_user<>'postgres'
    OR current_setting('server_version_num')::int NOT BETWEEN 180000 AND 189999
    OR to_regclass('purchase_rehearsal.f423_channel_internal_drafts') IS NOT NULL
    OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='purchase_rehearsal_a'
       AND NOT rolsuper AND NOT rolbypassrls AND NOT rolcreatedb AND NOT rolcreaterole)
 THEN RAISE EXCEPTION 'F423 channel draft requires fresh isolated PG18 and an unprivileged runtime'; END IF;
 FOREACH prerequisite IN ARRAY ARRAY[
   'customers','customer_orders','sandbox_payment_intents','f423_briefing_reviews',
   'f423_performance_decisions','f423_channel_plans','f423_channel_plan_approvals'
 ] LOOP
   IF NOT EXISTS (SELECT 1 FROM pg_class
       WHERE oid=to_regclass('purchase_rehearsal.'||prerequisite)
         AND relkind='r' AND relrowsecurity AND relforcerowsecurity)
   THEN RAISE EXCEPTION 'F423 channel draft requires existing FORCE RLS prerequisite %',prerequisite; END IF;
 END LOOP;
END $guard$;

-- Bind the exact buyer, revision, briefing, provider and plan fingerprint together.
ALTER TABLE purchase_rehearsal.f423_channel_plan_approvals
 ADD CONSTRAINT f423_channel_approval_draft_binding UNIQUE
 (customer_id,order_id,order_revision,provider,plan_version,briefing_sha256,plan_fingerprint,approved_by);

CREATE TABLE purchase_rehearsal.f423_channel_internal_drafts (
 payload_schema text NOT NULL CHECK(payload_schema='f423_channel_campaign_draft_ci_v1'),
 customer_id text NOT NULL REFERENCES purchase_rehearsal.customers(id),
 order_id text NOT NULL REFERENCES purchase_rehearsal.customer_orders(id),
 order_revision integer NOT NULL CHECK(order_revision BETWEEN 1 AND 100000),
 briefing_sha256 text NOT NULL CHECK(briefing_sha256 ~ '^[a-f0-9]{64}$'),
 provider text NOT NULL CHECK(provider IN('google_ads','meta_ads')),
 decision_fingerprint text NOT NULL CHECK(decision_fingerprint ~ '^[a-f0-9]{64}$'),
 plan_version integer NOT NULL CHECK(plan_version=1),
 plan_fingerprint text NOT NULL CHECK(plan_fingerprint ~ '^[a-f0-9]{64}$'),
 approved_by text NOT NULL CHECK(approved_by ~ '^demo-[a-z0-9-]{3,40}$'),
 draft_version integer NOT NULL CHECK(draft_version=1),
 draft_state text NOT NULL CHECK(draft_state='ci_internal_unpublished'),
 draft_origin text NOT NULL CHECK(draft_origin='ci_approved_synthetic_briefing'),
 currency text NOT NULL CHECK(currency='BRL'),
 media_cents integer NOT NULL CHECK(media_cents<=100000000
   AND ((provider='google_ads' AND media_cents>=100000)
     OR (provider='meta_ads' AND media_cents>=70000))),
 budget_scope text NOT NULL CHECK(budget_scope='approved_order_channel_total'),
 definition jsonb NOT NULL,
 definition_sha256 text NOT NULL CHECK(definition_sha256 ~ '^[a-f0-9]{64}$'),
 draft_fingerprint text NOT NULL CHECK(draft_fingerprint ~ '^[a-f0-9]{64}$'),
 published boolean NOT NULL DEFAULT false CHECK(NOT published),
 ads_connected boolean NOT NULL DEFAULT false CHECK(NOT ads_connected),
 operational_enabled boolean NOT NULL DEFAULT false CHECK(NOT operational_enabled),
 ads_write_enabled boolean NOT NULL DEFAULT false CHECK(NOT ads_write_enabled),
 billable boolean NOT NULL DEFAULT false CHECK(NOT billable),
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(customer_id,order_id,order_revision,provider,plan_version,draft_version),
 FOREIGN KEY(customer_id,order_id,order_revision,provider,plan_version,briefing_sha256,plan_fingerprint,approved_by)
   REFERENCES purchase_rehearsal.f423_channel_plan_approvals
    (customer_id,order_id,order_revision,provider,plan_version,briefing_sha256,plan_fingerprint,approved_by),
 CONSTRAINT f423_channel_draft_definition_shape CHECK(
   jsonb_typeof(definition)='object'
   AND definition ?& ARRAY['name','campaign_type','objective','audience','group_kind','group_name',
     'ad_headline','ad_text','call_to_action','destination_url','asset_reference','materials_note','review_requirements']
   AND (definition - ARRAY['name','campaign_type','objective','audience','group_kind','group_name',
     'ad_headline','ad_text','call_to_action','destination_url','asset_reference','materials_note','review_requirements'])='{}'::jsonb
   AND jsonb_typeof(definition->'name')='string'
   AND jsonb_typeof(definition->'campaign_type')='string'
   AND jsonb_typeof(definition->'objective')='string'
   AND jsonb_typeof(definition->'audience')='string'
   AND jsonb_typeof(definition->'group_kind')='string'
   AND jsonb_typeof(definition->'group_name')='string'
   AND jsonb_typeof(definition->'ad_headline')='string'
   AND jsonb_typeof(definition->'ad_text')='string'
   AND jsonb_typeof(definition->'call_to_action')='string'
   AND jsonb_typeof(definition->'materials_note')='string'
   AND definition->>'call_to_action'='Saiba mais'
   AND definition->'destination_url'='null'::jsonb
   AND definition->'asset_reference'='null'::jsonb
   AND ((provider='google_ads' AND definition->>'campaign_type'='search'
         AND definition->>'group_kind'='ad_group' AND definition->>'group_name'='Grupo inicial'
         AND definition->'review_requirements'='["destination","search_terms","tracking","ad_content"]'::jsonb)
     OR (provider='meta_ads' AND definition->>'campaign_type'='social'
         AND definition->>'group_kind'='ad_set' AND definition->>'group_name'='Conjunto inicial'
         AND definition->'review_requirements'='["destination","audience_settings","creative_asset","tracking","ad_content"]'::jsonb))
 )
);
ALTER TABLE purchase_rehearsal.f423_channel_internal_drafts ENABLE ROW LEVEL SECURITY;
ALTER TABLE purchase_rehearsal.f423_channel_internal_drafts FORCE ROW LEVEL SECURITY;
CREATE POLICY f423_channel_draft_owner_read ON purchase_rehearsal.f423_channel_internal_drafts
 FOR SELECT TO purchase_rehearsal_a
 USING(purchase_rehearsal.preview_order_allowed(customer_id));
CREATE POLICY f423_channel_draft_owner_insert ON purchase_rehearsal.f423_channel_internal_drafts
 FOR INSERT TO purchase_rehearsal_a
 WITH CHECK(purchase_rehearsal.preview_order_allowed(customer_id)
  AND EXISTS (SELECT 1 FROM purchase_rehearsal.customer_orders o
    WHERE o.customer_id=f423_channel_internal_drafts.customer_id AND o.id=f423_channel_internal_drafts.order_id
      AND o.revision=f423_channel_internal_drafts.order_revision AND o.product='performance'
      AND o.payment='approved' AND o.payment_source='asaas_sandbox' AND NOT o.payment_hold
      AND (o.offer_snapshot::jsonb->'media_by_channel_cents' ? f423_channel_internal_drafts.provider)
      AND (o.offer_snapshot::jsonb->'media_by_channel_cents'->>f423_channel_internal_drafts.provider)
          =f423_channel_internal_drafts.media_cents::text
      AND (o.offer_snapshot::jsonb->>'activation_per_channel_cents')='49000'
      AND jsonb_typeof(o.briefing::jsonb)='object'
      AND o.briefing::jsonb ?& ARRAY['business','goal','audience','materials']
      AND (o.briefing::jsonb - ARRAY['business','goal','audience','materials'])='{}'::jsonb
      AND jsonb_typeof(o.briefing::jsonb->'business')='string'
      AND jsonb_typeof(o.briefing::jsonb->'goal')='string'
      AND jsonb_typeof(o.briefing::jsonb->'audience')='string'
      AND jsonb_typeof(o.briefing::jsonb->'materials')='string'
      AND char_length(o.briefing::jsonb->>'business') BETWEEN 1 AND 200
      AND char_length(o.briefing::jsonb->>'goal') BETWEEN 1 AND 200
      AND char_length(o.briefing::jsonb->>'audience') BETWEEN 1 AND 200
      AND char_length(o.briefing::jsonb->>'materials') BETWEEN 1 AND 200
      AND f423_channel_internal_drafts.definition=jsonb_build_object(
        'name',(o.briefing::jsonb->>'business') ||
          CASE WHEN f423_channel_internal_drafts.provider='google_ads' THEN ' | Google Ads' ELSE ' | Meta Ads' END,
        'campaign_type',CASE WHEN f423_channel_internal_drafts.provider='google_ads' THEN 'search' ELSE 'social' END,
        'objective',o.briefing::jsonb->>'goal',
        'audience',o.briefing::jsonb->>'audience',
        'group_kind',CASE WHEN f423_channel_internal_drafts.provider='google_ads' THEN 'ad_group' ELSE 'ad_set' END,
        'group_name',CASE WHEN f423_channel_internal_drafts.provider='google_ads' THEN 'Grupo inicial' ELSE 'Conjunto inicial' END,
        'ad_headline',o.briefing::jsonb->>'business',
        'ad_text',o.briefing::jsonb->>'goal',
        'call_to_action','Saiba mais',
        'destination_url',NULL,
        'asset_reference',NULL,
        'materials_note',o.briefing::jsonb->>'materials',
        'review_requirements',CASE WHEN f423_channel_internal_drafts.provider='google_ads'
          THEN '["destination","search_terms","tracking","ad_content"]'::jsonb
          ELSE '["destination","audience_settings","creative_asset","tracking","ad_content"]'::jsonb END)
      AND EXISTS (SELECT 1 FROM purchase_rehearsal.sandbox_payment_intents i
        WHERE i.order_id=o.id AND i.state='approved'))
  AND EXISTS (SELECT 1 FROM purchase_rehearsal.f423_channel_plan_approvals a
    JOIN purchase_rehearsal.f423_channel_plans p
      ON p.customer_id=a.customer_id AND p.order_id=a.order_id AND p.order_revision=a.order_revision
     AND p.provider=a.provider AND p.plan_version=a.plan_version
     AND p.briefing_sha256=a.briefing_sha256 AND p.plan_fingerprint=a.plan_fingerprint
    JOIN purchase_rehearsal.f423_briefing_reviews b
      ON b.customer_id=a.customer_id AND b.order_id=a.order_id AND b.order_revision=a.order_revision
     AND b.briefing_sha256=a.briefing_sha256 AND b.approved_by=a.approved_by
    JOIN purchase_rehearsal.f423_performance_decisions d
      ON d.customer_id=p.customer_id AND d.order_id=p.order_id AND d.order_revision=p.order_revision
     AND d.provider=p.provider AND d.briefing_sha256=p.briefing_sha256
     AND d.decision_fingerprint=p.decision_fingerprint AND d.media_cents=p.media_cents
    WHERE a.customer_id=f423_channel_internal_drafts.customer_id AND a.order_id=f423_channel_internal_drafts.order_id
      AND a.order_revision=f423_channel_internal_drafts.order_revision AND a.provider=f423_channel_internal_drafts.provider
      AND a.plan_version=f423_channel_internal_drafts.plan_version
      AND a.briefing_sha256=f423_channel_internal_drafts.briefing_sha256
      AND a.plan_fingerprint=f423_channel_internal_drafts.plan_fingerprint
      AND a.approved_by=f423_channel_internal_drafts.approved_by
      AND a.review_kind='ci_explicit_buyer_channel_plan_approval'
      AND p.decision_fingerprint=f423_channel_internal_drafts.decision_fingerprint
      AND p.media_cents=f423_channel_internal_drafts.media_cents
      AND p.plan_state='awaiting_separate_approval' AND p.decision_state='internal_review_only'
      AND NOT p.operational_enabled AND NOT p.campaign_draft_created AND NOT p.billable
      AND d.decision_state='internal_review_only'
      AND d.decision_reason='synthetic_gate_accepted_for_internal_review'));
REVOKE ALL ON purchase_rehearsal.f423_channel_internal_drafts FROM PUBLIC;
GRANT SELECT,INSERT ON purchase_rehearsal.f423_channel_internal_drafts TO purchase_rehearsal_a;
-- Runtime history is append-only. Current-order visibility is revalidated by the store.
COMMIT;
