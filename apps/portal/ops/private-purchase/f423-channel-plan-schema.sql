-- F423 disposable CI: independent Google/Meta plan review for the same order.
-- No provider consent, credential, campaign, charge or operational authority.
BEGIN;
DO $guard$
BEGIN
 IF current_database()<>'portal_purchase_rehearsal'
    OR current_user<>'postgres'
    OR current_setting('server_version_num')::int NOT BETWEEN 180000 AND 189999
    OR to_regclass('purchase_rehearsal.f423_performance_decisions') IS NULL
    OR to_regclass('purchase_rehearsal.f423_briefing_reviews') IS NULL
    OR to_regclass('purchase_rehearsal.f423_channel_plans') IS NOT NULL
    OR to_regclass('purchase_rehearsal.f423_channel_plan_approvals') IS NOT NULL
    OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='purchase_rehearsal_a'
       AND NOT rolsuper AND NOT rolbypassrls AND NOT rolcreatedb AND NOT rolcreaterole)
 THEN RAISE EXCEPTION 'F423 channel plan: fresh isolated PG18 and reviewed-decision ledger required'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_class WHERE oid='purchase_rehearsal.f423_performance_decisions'::regclass
       AND relrowsecurity AND relforcerowsecurity)
    OR NOT EXISTS (SELECT 1 FROM pg_class WHERE oid='purchase_rehearsal.f423_briefing_reviews'::regclass
       AND relrowsecurity AND relforcerowsecurity)
 THEN RAISE EXCEPTION 'F423 channel plan: forced row-level security required'; END IF;
END $guard$;

-- Full composite references prevent a valid order key from laundering a different
-- provider, digest, decision, budget or buyer. Existing rows/permissions are unchanged.
ALTER TABLE purchase_rehearsal.f423_performance_decisions
 ADD CONSTRAINT f423_decision_channel_plan_binding UNIQUE
 (customer_id,order_id,order_revision,provider,briefing_sha256,
  decision_fingerprint,media_cents,decision_state);
ALTER TABLE purchase_rehearsal.f423_briefing_reviews
 ADD CONSTRAINT f423_briefing_channel_plan_binding UNIQUE
 (customer_id,order_id,order_revision,briefing_sha256);
ALTER TABLE purchase_rehearsal.f423_briefing_reviews
 ADD CONSTRAINT f423_briefing_channel_buyer_binding UNIQUE
 (customer_id,order_id,order_revision,briefing_sha256,approved_by);

CREATE TABLE purchase_rehearsal.f423_channel_plans (
 customer_id text NOT NULL REFERENCES purchase_rehearsal.customers(id),
 order_id text NOT NULL REFERENCES purchase_rehearsal.customer_orders(id),
 order_revision integer NOT NULL CHECK(order_revision>0),
 briefing_sha256 text NOT NULL CHECK(briefing_sha256 ~ '^[a-f0-9]{64}$'),
 provider text NOT NULL CHECK(provider IN('google_ads','meta_ads')),
 diagnostic_version integer NOT NULL CHECK(diagnostic_version=1),
 plan_version integer NOT NULL CHECK(plan_version=1),
 decision_fingerprint text NOT NULL CHECK(decision_fingerprint ~ '^[a-f0-9]{64}$'),
 decision_state text NOT NULL DEFAULT 'internal_review_only' CHECK(decision_state='internal_review_only'),
 metric_origin text NOT NULL CHECK(metric_origin='ci_synthetic_fixture_no_ads'),
 sample_impressions integer NOT NULL,
 sample_clicks integer NOT NULL,
 sample_conversions integer NOT NULL,
 media_cents integer NOT NULL CHECK(media_cents<=100000000),
 proposed_action text NOT NULL,
 plan_state text NOT NULL CHECK(plan_state='awaiting_separate_approval'),
 plan_fingerprint text NOT NULL CHECK(plan_fingerprint ~ '^[a-f0-9]{64}$'),
 operational_enabled boolean NOT NULL DEFAULT false CHECK(NOT operational_enabled),
 campaign_draft_created boolean NOT NULL DEFAULT false CHECK(NOT campaign_draft_created),
 billable boolean NOT NULL DEFAULT false CHECK(NOT billable),
 created_at timestamptz NOT NULL DEFAULT now(),
 CONSTRAINT f423_channel_fixture CHECK(
    (provider='google_ads' AND sample_impressions=1000 AND sample_clicks=40
      AND sample_conversions=2 AND media_cents>=100000 AND proposed_action='review_search_terms_only')
    OR (provider='meta_ads' AND sample_impressions=2000 AND sample_clicks=60
      AND sample_conversions=3 AND media_cents>=70000 AND proposed_action='review_creative_audience_only')
 ),
 PRIMARY KEY(customer_id,order_id,order_revision,provider,plan_version),
 UNIQUE(customer_id,order_id,order_revision,provider,plan_version,briefing_sha256,plan_fingerprint),
 FOREIGN KEY(customer_id,order_id,order_revision,provider,briefing_sha256,
   decision_fingerprint,media_cents,decision_state)
   REFERENCES purchase_rehearsal.f423_performance_decisions
    (customer_id,order_id,order_revision,provider,briefing_sha256,
     decision_fingerprint,media_cents,decision_state),
 FOREIGN KEY(customer_id,order_id,order_revision,briefing_sha256)
   REFERENCES purchase_rehearsal.f423_briefing_reviews
    (customer_id,order_id,order_revision,briefing_sha256)
);
ALTER TABLE purchase_rehearsal.f423_channel_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE purchase_rehearsal.f423_channel_plans FORCE ROW LEVEL SECURITY;
CREATE POLICY f423_channel_plan_owner_read ON purchase_rehearsal.f423_channel_plans
 FOR SELECT TO purchase_rehearsal_a
 USING(purchase_rehearsal.preview_order_allowed(customer_id));
CREATE POLICY f423_channel_plan_owner_insert ON purchase_rehearsal.f423_channel_plans
 FOR INSERT TO purchase_rehearsal_a
 WITH CHECK(purchase_rehearsal.preview_order_allowed(customer_id)
  AND EXISTS (SELECT 1 FROM purchase_rehearsal.customer_orders o
    WHERE o.customer_id=f423_channel_plans.customer_id AND o.id=f423_channel_plans.order_id
      AND o.revision=f423_channel_plans.order_revision AND o.product='performance'
      AND o.payment='approved' AND o.payment_source='asaas_sandbox' AND NOT o.payment_hold
      AND (o.offer_snapshot::jsonb->'media_by_channel_cents'->>f423_channel_plans.provider)
            = f423_channel_plans.media_cents::text
      AND (o.offer_snapshot::jsonb->>'activation_per_channel_cents')='49000'
      AND EXISTS (SELECT 1 FROM purchase_rehearsal.sandbox_payment_intents i
           WHERE i.order_id=o.id AND i.state='approved'))
  AND EXISTS (SELECT 1 FROM purchase_rehearsal.f423_performance_decisions d
    WHERE d.customer_id=f423_channel_plans.customer_id AND d.order_id=f423_channel_plans.order_id
      AND d.order_revision=f423_channel_plans.order_revision AND d.provider=f423_channel_plans.provider
      AND d.briefing_sha256=f423_channel_plans.briefing_sha256
      AND d.decision_fingerprint=f423_channel_plans.decision_fingerprint
      AND d.media_cents=f423_channel_plans.media_cents AND d.decision_state='internal_review_only'));
REVOKE ALL ON purchase_rehearsal.f423_channel_plans FROM PUBLIC;
GRANT SELECT,INSERT ON purchase_rehearsal.f423_channel_plans TO purchase_rehearsal_a;

CREATE TABLE purchase_rehearsal.f423_channel_plan_approvals (
 customer_id text NOT NULL REFERENCES purchase_rehearsal.customers(id),
 order_id text NOT NULL REFERENCES purchase_rehearsal.customer_orders(id),
 order_revision integer NOT NULL CHECK(order_revision>0),
 briefing_sha256 text NOT NULL CHECK(briefing_sha256 ~ '^[a-f0-9]{64}$'),
 provider text NOT NULL CHECK(provider IN('google_ads','meta_ads')),
 plan_version integer NOT NULL CHECK(plan_version=1),
 plan_fingerprint text NOT NULL CHECK(plan_fingerprint ~ '^[a-f0-9]{64}$'),
 approved_by text NOT NULL CHECK(approved_by ~ '^demo-[a-z0-9-]{3,40}$'),
 review_kind text NOT NULL DEFAULT 'ci_explicit_buyer_channel_plan_approval'
   CHECK(review_kind='ci_explicit_buyer_channel_plan_approval'),
 approved_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(customer_id,order_id,order_revision,provider,plan_version),
 FOREIGN KEY(customer_id,order_id,order_revision,provider,plan_version,briefing_sha256,plan_fingerprint)
   REFERENCES purchase_rehearsal.f423_channel_plans
    (customer_id,order_id,order_revision,provider,plan_version,briefing_sha256,plan_fingerprint),
 FOREIGN KEY(customer_id,order_id,order_revision,briefing_sha256,approved_by)
   REFERENCES purchase_rehearsal.f423_briefing_reviews
    (customer_id,order_id,order_revision,briefing_sha256,approved_by)
);
ALTER TABLE purchase_rehearsal.f423_channel_plan_approvals ENABLE ROW LEVEL SECURITY;
ALTER TABLE purchase_rehearsal.f423_channel_plan_approvals FORCE ROW LEVEL SECURITY;
CREATE POLICY f423_channel_plan_approval_owner_read ON purchase_rehearsal.f423_channel_plan_approvals
 FOR SELECT TO purchase_rehearsal_a
 USING(purchase_rehearsal.preview_order_allowed(customer_id));
CREATE POLICY f423_channel_plan_approval_owner_insert ON purchase_rehearsal.f423_channel_plan_approvals
 FOR INSERT TO purchase_rehearsal_a
 WITH CHECK(purchase_rehearsal.preview_order_allowed(customer_id)
  AND EXISTS (SELECT 1 FROM purchase_rehearsal.customer_orders o
    WHERE o.customer_id=f423_channel_plan_approvals.customer_id AND o.id=f423_channel_plan_approvals.order_id
      AND o.revision=f423_channel_plan_approvals.order_revision AND o.product='performance'
      AND o.payment='approved' AND o.payment_source='asaas_sandbox' AND NOT o.payment_hold
      AND EXISTS (SELECT 1 FROM purchase_rehearsal.sandbox_payment_intents i
         WHERE i.order_id=o.id AND i.state='approved'))
  AND EXISTS (SELECT 1 FROM purchase_rehearsal.f423_channel_plans p
    WHERE p.customer_id=f423_channel_plan_approvals.customer_id
      AND p.order_id=f423_channel_plan_approvals.order_id
      AND p.order_revision=f423_channel_plan_approvals.order_revision
      AND p.briefing_sha256=f423_channel_plan_approvals.briefing_sha256
      AND p.provider=f423_channel_plan_approvals.provider
      AND p.plan_version=f423_channel_plan_approvals.plan_version
      AND p.plan_fingerprint=f423_channel_plan_approvals.plan_fingerprint
      AND p.plan_state='awaiting_separate_approval')
  AND EXISTS (SELECT 1 FROM purchase_rehearsal.f423_briefing_reviews b
    WHERE b.customer_id=f423_channel_plan_approvals.customer_id
      AND b.order_id=f423_channel_plan_approvals.order_id
      AND b.order_revision=f423_channel_plan_approvals.order_revision
      AND b.briefing_sha256=f423_channel_plan_approvals.briefing_sha256
      AND b.approved_by=f423_channel_plan_approvals.approved_by));
REVOKE ALL ON purchase_rehearsal.f423_channel_plan_approvals FROM PUBLIC;
GRANT SELECT,INSERT ON purchase_rehearsal.f423_channel_plan_approvals TO purchase_rehearsal_a;
-- Append-only runtime grants; no mutation of legacy Google plans or approvals.
COMMIT;
