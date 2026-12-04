"""F423: buyer review and internal Google + Meta drafts for one owned order.

Runs only against the disposable CI Compose database and local HTTP Portal.
The preceding sandbox fixture creates the order and reviews its exact briefing;
this test exercises the separate Performance workers, buyer approvals and restart.
It never calls an advertising or payment provider.
"""

import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from playwright.sync_api import sync_playwright


BASE = "http://127.0.0.1:18083/_preview/portal"
COMPOSE = [
    "docker", "compose",
    "-f", "apps/portal/ops/private-purchase/compose.yaml",
    "-f", "apps/portal/ops/private-purchase/compose.ci.yaml",
]
PASSWORD = "ci-owned-customer-only-2026"
PROVIDERS = {"google_ads", "meta_ads"}


def command(*arguments, timeout=60):
    return subprocess.run(
        COMPOSE + list(arguments), check=True, capture_output=True,
        text=True, timeout=timeout,
    )


def sql(query):
    return command(
        "exec", "-T", "database", "psql", "-X", "-q", "-t", "-A",
        "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d",
        "portal_purchase_rehearsal", "-c", query,
    ).stdout.strip()


def worker(owner, order):
    command("run", "--rm", "-T", "performance-lab", "/lab/channel-worker.php", owner, order)


def draft_worker(owner, order, provider, expected=0):
    result = subprocess.run(
        COMPOSE + ["run", "--rm", "-T", "performance-lab", "/lab/channel-draft-worker.php", owner, order, provider],
        check=False, capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == expected, (
        f"Draft worker for {provider}: expected exit {expected}, got {result.returncode}"
    )


def signed_draft_post(owner, order, payload):
    """Send a legitimately signed negative fixture without exporting its key.

    The PHP process reads only the existing ephemeral S2S key in the isolated
    worker container and returns the HTTP status; secrets never leave it.
    """
    assert re.fullmatch(r"demo-[a-f0-9]{32}", owner)
    assert re.fullmatch(r"TEST-[a-f0-9]{32}", order)
    encoded = base64.b64encode(json.dumps(
        payload, ensure_ascii=False, separators=(",", ":")
    ).encode()).decode()
    path = "/_preview/portal/lab-s2s/orders/" + order + "/channel-drafts"
    program = """
if(getenv('GITHUB_ACTIONS')!=='true'||getenv('PORTAL_PREVIEW_LOOPBACK_TEST')!=='1')exit(1);
$key=trim((string)@file_get_contents('/run/secrets/f423-performance-key'));
if(!preg_match('/\\A[a-f0-9]{64}\\z/D',$key))exit(1);
$company=%s;$path=%s;$body=base64_decode('%s',true);
$stamp=(string)time();$nonce=bin2hex(random_bytes(16));
$message="POST\\n".$path."\\n".$company."\\n".$stamp."\\n".$nonce."\\n".hash('sha256',$body);
$signature=hash_hmac('sha256',$message,hex2bin($key));
$headers=['Content-Type: application/json',"X-F423-Company: $company","X-F423-Timestamp: $stamp","X-F423-Nonce: $nonce","X-F423-Signature: $signature"];
$context=stream_context_create(['http'=>['method'=>'POST','header'=>implode("\\r\\n",$headers),'content'=>$body,'timeout'=>8,'ignore_errors'=>true,'follow_location'=>0]]);
@file_get_contents('http://application:8080'.$path,false,$context);
if(!preg_match('/^HTTP\\/\\S+\\s+(\\d{3})/',$http_response_header[0]??'',$match))exit(1);
echo $match[1]."\\n";
""" % (json.dumps(owner), json.dumps(path), encoded)
    result = command("run", "--rm", "-T", "performance-lab", "-r", program)
    assert result.stdout.strip().isdigit(), "Signed fixture returns only its status"
    return int(result.stdout.strip())


def rehash_draft(payload):
    """Independent implementation of the frozen canonical JSON/hash protocol."""
    definition_json = json.dumps(
        payload["definition"], ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    payload["definition_sha256"] = hashlib.sha256(
        ("f423-channel-definition-v1\0" + definition_json).encode()
    ).hexdigest()
    fields = [
        "f423-channel-draft-v1", payload["company_id"], payload["order_id"],
        str(payload["order_revision"]), payload["briefing_sha256"], payload["provider"],
        payload["decision_fingerprint"], str(payload["plan_version"]), payload["plan_fingerprint"],
        payload["plan_approved_by"], str(payload["draft_version"]), payload["draft_state"],
        payload["draft_origin"], payload["currency"], str(payload["media_cents"]),
        payload["budget_scope"], payload["definition_sha256"],
    ]
    payload["draft_fingerprint"] = hashlib.sha256("\0".join(fields).encode()).hexdigest()
    return payload


def draft_counts(owner, order):
    return int(sql(
        "SELECT count(*) FROM purchase_rehearsal.f423_channel_internal_drafts "
        f"WHERE customer_id='{owner}' AND order_id='{order}'"
    ))


def draft_rows(owner, order):
    return sql(
        "SELECT row_to_json(d)::text FROM purchase_rehearsal.f423_channel_internal_drafts d "
        f"WHERE customer_id='{owner}' AND order_id='{order}' ORDER BY provider"
    )


def draft_definition(provider, briefing):
    google = provider == "google_ads"
    return {
        "name": briefing["business"] + (" | Google Ads" if google else " | Meta Ads"),
        "campaign_type": "search" if google else "social",
        "objective": briefing["goal"], "audience": briefing["audience"],
        "group_kind": "ad_group" if google else "ad_set",
        "group_name": "Grupo inicial" if google else "Conjunto inicial",
        "ad_headline": briefing["business"], "ad_text": briefing["goal"],
        "call_to_action": "Saiba mais", "destination_url": None, "asset_reference": None,
        "materials_note": briefing["materials"],
        "review_requirements": (
            ["destination", "search_terms", "tracking", "ad_content"] if google else
            ["destination", "audience_settings", "creative_asset", "tracking", "ad_content"]
        ),
    }


def assert_draft(draft, provider, source, user):
    assert set(draft) == {
        "schema", "company_id", "order_id", "order_revision", "briefing_sha256", "provider",
        "decision_fingerprint", "plan_version", "plan_fingerprint", "plan_approved_by",
        "draft_version", "draft_state", "draft_origin", "currency", "media_cents", "budget_scope",
        "definition", "definition_sha256", "draft_fingerprint", "published", "ads_connected",
        "operational_enabled", "ads_write_enabled", "billable",
    }
    assert draft["schema"] == "f423_channel_campaign_draft_ci_v1"
    assert draft["company_id"] == source["company_id"] and draft["order_id"] == source["order_id"]
    assert draft["order_revision"] == source["order_revision"]
    assert draft["briefing_sha256"] == source["approved_briefing_sha256"]
    assert draft["provider"] == provider and draft["plan_approved_by"] == user
    assert draft["plan_version"] == draft["draft_version"] == 1
    assert draft["plan_fingerprint"] == source["channel_plans"][provider]["plan_fingerprint"]
    assert draft["decision_fingerprint"] == source["channels"][provider]["decision_fingerprint"]
    assert draft["draft_state"] == "ci_internal_unpublished"
    assert draft["draft_origin"] == "ci_approved_synthetic_briefing"
    assert draft["currency"] == "BRL" and draft["budget_scope"] == "approved_order_channel_total"
    assert draft["media_cents"] == source["channels"][provider]["media_cents"]
    assert draft["definition"] == draft_definition(provider, source["approved_briefing"])
    for key in ("order_revision", "plan_version", "draft_version", "media_cents"):
        assert type(draft[key]) is int
    for flag in ("published", "ads_connected", "operational_enabled", "ads_write_enabled", "billable"):
        assert draft[flag] is False
    expected = rehash_draft(copy.deepcopy(draft))
    assert draft["definition_sha256"] == expected["definition_sha256"]
    assert draft["draft_fingerprint"] == expected["draft_fingerprint"]


def assert_draft_presentation(page, source, providers):
    assert page.locator("form").count() == 0, "Draft preview must not introduce another approval or publish action"
    assert page.locator("button").count() == 0
    assert page.locator("img, script, iframe, [onerror], [onclick]").count() == 0
    assert page.evaluate("typeof window.__f423Unsafe") == "undefined"
    for provider in providers:
        definition = source["channel_campaign_drafts"][provider]["definition"]
        for attribute, key in [
            ("headline", "ad_headline"), ("text", "ad_text"), ("name", "name"),
            ("objective", "objective"), ("audience", "audience"), ("materials", "materials_note"),
        ]:
            assert page.locator(f'[data-draft-{attribute}="{provider}"]').text_content() == definition[key]
        assert page.locator(f'[data-draft-requirements="{provider}"] li').count() == len(definition["review_requirements"])
        draft = source["channel_campaign_drafts"][provider]
        body = page.locator("body").inner_text()
        for key in ("draft_fingerprint", "definition_sha256", "plan_fingerprint", "decision_fingerprint"):
            assert draft[key] not in body, "Internal binding hashes must stay out of product copy"


def login(browser, user):
    context = browser.new_context(viewport={"width": 1440, "height": 1100})
    page = context.new_page()
    response = page.goto(BASE + "/")
    assert response is not None and response.status == 200, "Buyer login page unavailable"
    page.locator("[name=username]").fill(user)
    page.locator("[name=password]").fill(PASSWORD)
    page.get_by_role("button", name="Entrar", exact=True).click()
    assert "/client/" in page.url, "The actual synthetic buyer must authenticate"
    return context, page


def snapshot(context, endpoint, expected_drafts=()):
    response = context.request.get(endpoint)
    assert response.status == 200, f"Buyer snapshot HTTP {response.status}"
    result = response.json()
    assert result["operational_enabled"] is False
    assert result["ads_write_enabled"] is False
    assert result["billable"] is False
    drafts = set(expected_drafts)
    assert set(result["channel_campaign_drafts"]) == drafts
    assert result["channel_campaign_drafts_count"] == result["campaign_drafts_created"] == len(drafts)
    for provider, channel in result["channels"].items():
        assert channel["campaign_state"] == ("internal_draft_unpublished" if provider in drafts else "not_created")
        plan = result["channel_plans"].get(provider) if isinstance(result["channel_plans"], dict) else None
        if plan is not None:
            assert plan["campaign_draft_created"] is (provider in drafts)
    return result


def plan_counts(owner, order):
    return tuple(int(item) for item in sql(
        "SELECT "
        "(SELECT count(*) FROM purchase_rehearsal.f423_channel_plans "
        f" WHERE customer_id='{owner}' AND order_id='{order}'),"
        "(SELECT count(*) FROM purchase_rehearsal.f423_channel_plan_approvals "
        f" WHERE customer_id='{owner}' AND order_id='{order}')"
    ).split("|"))


def approval_payload(form):
    return {
        name: form.locator(f"[name={name}]").input_value()
        for name in ("_token", "order_revision", "plan_version", "plan_fingerprint")
    } | {"ack_plan": "1"}


def main():
    assert os.getenv("GITHUB_ACTIONS") == "true", "Disposable GitHub CI only"
    assert os.getenv("F423_GOOGLE_ONLY") != "1", "This proof requires Google + Meta in the same purchase"
    assert os.getenv("F423_CHANNEL_DRAFTS") == "1", "Create the dedicated synthetic draft briefing for this proof"
    assert sql("SELECT current_database()") == "portal_purchase_rehearsal"
    assert 180000 <= int(sql("SHOW server_version_num")) < 190000

    identity = sql(
        "SELECT b.customer_id||'|'||b.order_id||'|'||b.approved_by||'|'||"
        "b.order_revision||'|'||b.briefing_sha256 "
        "FROM purchase_rehearsal.f423_briefing_reviews b "
        "JOIN purchase_rehearsal.customer_orders o ON o.id=b.order_id "
        "AND o.customer_id=b.customer_id AND o.revision=b.order_revision "
        "WHERE o.offer_snapshot::jsonb->'media_by_channel_cents' ? 'google_ads' "
        "AND o.offer_snapshot::jsonb->'media_by_channel_cents' ? 'meta_ads' "
        "AND NOT EXISTS (SELECT 1 FROM purchase_rehearsal.f423_performance_decisions d "
        "WHERE d.customer_id=b.customer_id AND d.order_id=b.order_id) "
        "ORDER BY b.approved_at DESC,b.order_id DESC LIMIT 1"
    )
    assert identity, "Create a fresh two-channel purchase and approve its briefing before this proof"
    owner, order, user, revision_text, digest = identity.split("|")
    assert re.fullmatch(r"demo-[a-f0-9]{32}", owner)
    assert re.fullmatch(r"TEST-[a-f0-9]{32}", order)
    assert re.fullmatch(r"demo-[a-z0-9-]{3,40}", user)
    assert re.fullmatch(r"[a-f0-9]{64}", digest)
    assert revision_text.isdecimal()
    revision = int(revision_text)
    assert revision >= 1
    assert plan_counts(owner, order) == (0, 0)
    assert draft_counts(owner, order) == 0

    # These guards concern the append-only ledgers used by the feature, not a
    # rerun of unrelated mandate, transport or provider-policy test suites.
    for table in ("f423_channel_plans", "f423_channel_plan_approvals", "f423_channel_internal_drafts"):
        assert sql(
            "SELECT relrowsecurity AND relforcerowsecurity FROM pg_class "
            f"WHERE oid='purchase_rehearsal.{table}'::regclass"
        ) == "t", f"{table} must enforce FORCE RLS"
        assert sql(
            "SELECT NOT ("
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','UPDATE') OR "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','DELETE') OR "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','TRUNCATE') OR "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','REFERENCES') OR "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','TRIGGER') OR "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','MAINTAIN'))"
        ) == "t", f"{table} must stay append-only for the runtime"
        assert sql(
            "SELECT "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','SELECT') AND "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','INSERT')"
        ) == "t", f"{table} requires only its declared read/insert grants"

    endpoint = BASE + "/shop/orders/" + order + "/performance-snapshot"
    review_url = BASE + "/shop/orders/" + order + "/channel-plans"
    draft_url = BASE + "/shop/orders/" + order + "/channel-drafts"
    screenshot_dir = Path(os.environ.get("PORTAL_CHANNEL_PLAN_SHOTS_DIR", "/tmp/portal-channel-plan-shots"))
    screenshot_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=shutil.which("google-chrome") or shutil.which("chromium"),
            headless=True, args=["--no-sandbox"],
        )
        anonymous = browser.new_context()
        assert anonymous.request.get(review_url).status == 403
        assert anonymous.request.get(draft_url).status == 403
        assert anonymous.request.get(endpoint).status == 403
        anonymous.close()

        context, page = login(browser, user)
        assert context.request.get(
            BASE + "/shop/orders/TEST-" + "f" * 32 + "/channel-plans"
        ).status == 404, "Missing or unowned order must not expose channel plans"
        assert context.request.get(
            BASE + "/shop/orders/TEST-" + "f" * 32 + "/channel-drafts"
        ).status == 404, "Missing or unowned order must not expose internal drafts"
        initial = snapshot(context, endpoint)
        assert initial["company_id"] == owner and initial["order_id"] == order
        assert initial["purchase_state"] == "synthetic_confirmed"
        assert initial["briefing_review_actor"] == user
        assert initial["approved_briefing_revision"] == revision
        assert initial["approved_briefing_sha256"] == digest
        assert initial["approved_briefing"] == {
            "business": "Café Horizonte & Filhos",
            "goal": "Apresentar cafés especiais para pedidos online",
            "audience": 'Pessoas que procuram "cafés especiais" & presentes',
            "materials": 'Catálogo fictício <img src=x onerror="window.__f423Unsafe=1"> <script>window.__f423Unsafe=2</script>',
        }
        assert set(initial["channels"]) == PROVIDERS
        assert not initial["channel_plans"]
        assert initial["channel_plans_approved"] is False
        assert initial["approved_channel_plans_count"] == 0
        assert page.goto(review_url).status == 200
        assert page.locator("[data-channel]").count() == 2
        assert page.locator("[data-channel-approval]").count() == 0
        assert page.locator("#channel-approval-summary").inner_text() == "0 de 2 planos aprovados"
        assert page.goto(draft_url).status == 200
        assert page.locator("#channel-draft-summary").inner_text() == "0 de 2 rascunhos preparados"
        assert page.locator("[data-channel-draft]").count() == 2
        assert page.locator("[data-draft-headline]").count() == 0
        assert_draft_presentation(page, initial, ())
        for provider in PROVIDERS:
            assert page.locator(f'[data-draft-status="{provider}"]').inner_text() == "Aguardando aprovação do plano"

        worker(owner, order)
        first = snapshot(context, endpoint)
        assert set(first["channel_plans"]) == PROVIDERS
        assert first["channel_plans_approved"] is False
        assert first["approved_channel_plans_count"] == 0
        assert plan_counts(owner, order) == (2, 0)
        assert sql(
            "SELECT count(*) FROM purchase_rehearsal.f423_performance_decisions "
            f"WHERE customer_id='{owner}' AND order_id='{order}' "
            "AND decision_state='internal_review_only'"
        ) == "2"
        expected = {
            "google_ads": (100000, 1000, 40, 2, "review_search_terms_only"),
            "meta_ads": (70000, 2000, 60, 3, "review_creative_audience_only"),
        }
        fingerprints = {}
        for provider, values in expected.items():
            plan = first["channel_plans"][provider]
            assert plan["state"] == "awaiting_separate_approval"
            assert plan["plan_version"] == plan["diagnostic_version"] == 1
            assert plan["metric_origin"] == "ci_synthetic_fixture_no_ads"
            assert (plan["media_cents"], plan["sample_impressions"], plan["sample_clicks"],
                    plan["sample_conversions"], plan["proposed_action"]) == values
            assert plan["buyer_plan_approved"] is False
            assert plan["plan_approval_state"] == "not_approved"
            assert plan["operational_enabled"] is False
            assert plan["campaign_draft_created"] is False
            assert re.fullmatch(r"[a-f0-9]{64}", plan["plan_fingerprint"])
            fingerprints[provider] = plan["plan_fingerprint"]
        assert len(set(fingerprints.values())) == 2, "Plan fingerprints must bind the exact channel"

        # A fresh worker process must read the same SQL-backed order and leave
        # both decisions and plans unchanged instead of duplicating them.
        worker(owner, order)
        assert snapshot(context, endpoint) == first
        assert plan_counts(owner, order) == (2, 0)
        for provider in PROVIDERS:
            draft_worker(owner, order, provider, expected=1)
        assert draft_counts(owner, order) == 0, "A persisted plan alone must not authorize its draft"
        assert snapshot(context, endpoint) == first

        assert page.goto(review_url).status == 200
        assert page.locator("[data-channel-approval]").count() == 2
        sample_labels = [
            " ".join(text.split())
            for text in page.locator(".sample-label").all_text_contents()
        ]
        assert sample_labels == ["Amostra demonstrativa", "Amostra demonstrativa"], (
            "Each channel must identify its sample as demonstrative, independent of CSS capitalization"
        )
        assert "R$ 1.000,00" in page.locator('[data-channel="google_ads"]').inner_text()
        assert "R$ 700,00" in page.locator('[data-channel="meta_ads"]').inner_text()
        assert all(value not in page.locator("body").inner_text() for value in fingerprints.values()), (
            "Binding digests belong to hidden form fields, not product copy"
        )

        google_form = page.locator('[data-channel-approval="google_ads"]')
        meta_form = page.locator('[data-channel-approval="meta_ads"]')
        google_url = google_form.get_attribute("action")
        meta_url = meta_form.get_attribute("action")
        google_payload = approval_payload(google_form)
        meta_payload = approval_payload(meta_form)
        assert google_url != meta_url
        assert google_payload["plan_fingerprint"] == fingerprints["google_ads"]
        assert meta_payload["plan_fingerprint"] == fingerprints["meta_ads"]
        assert context.request.post(
            google_url, form=google_payload | {"plan_fingerprint": fingerprints["meta_ads"]}
        ).status == 409, "A Meta fingerprint must never approve Google"
        assert context.request.post(
            google_url, form=google_payload | {"order_revision": str(revision + 1)}
        ).status == 409, "Approval of another revision must fail"
        assert context.request.post(
            google_url, form={key: value for key, value in google_payload.items() if key != "_token"},
            headers={"Accept": "application/json"},
        ).status == 419, "A buyer cookie alone does not authorize a POST"
        assert context.request.post(
            google_url, form={key: value for key, value in google_payload.items() if key != "ack_plan"},
            headers={"Accept": "application/json"},
        ).status == 422, "Each channel requires its own explicit acknowledgement"
        assert plan_counts(owner, order) == (2, 0)
        assert snapshot(context, endpoint)["approved_channel_plans_count"] == 0

        google_form.locator("[name=ack_plan]").check()
        google_form.get_by_role("button", name="Aprovar plano Google Ads", exact=True).click()
        assert page.locator('[data-channel-status="google_ads"]').inner_text() == "Plano aprovado"
        assert page.locator('[data-channel-status="meta_ads"]').inner_text() == "Aguardando sua aprovação"
        assert page.locator("#channel-approval-summary").inner_text() == "1 de 2 planos aprovados"
        partial = snapshot(context, endpoint)
        assert partial["channel_plans"]["google_ads"]["buyer_plan_approved"] is True
        assert partial["channel_plans"]["meta_ads"]["buyer_plan_approved"] is False
        assert partial["channel_plans_approved"] is False
        assert partial["approved_channel_plans_count"] == 1
        assert plan_counts(owner, order) == (2, 1)
        assert context.request.post(google_url, form=google_payload).status == 200
        assert plan_counts(owner, order) == (2, 1), "Exact approval replay must stay idempotent"
        assert snapshot(context, endpoint) == partial

        page.screenshot(path=str(screenshot_dir / "channel-plans-desktop.png"), full_page=True)
        page.set_viewport_size({"width": 375, "height": 812})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (
            "Both channel cards and their controls must fit a 375px viewport"
        )
        page.screenshot(path=str(screenshot_dir / "channel-plans-mobile.png"), full_page=True)
        page.set_viewport_size({"width": 1440, "height": 1100})

        assert page.goto(draft_url).status == 200
        assert page.locator('[data-draft-status="google_ads"]').inner_text() == "Aguardando preparação"
        assert page.locator('[data-draft-status="meta_ads"]').inner_text() == "Aguardando aprovação do plano"
        assert page.locator("#channel-draft-summary").inner_text() == "0 de 2 rascunhos preparados"
        assert_draft_presentation(page, partial, ())

        # Only Google's separately approved plan authorizes its own draft.
        draft_worker(owner, order, "google_ads")
        google_draft = snapshot(context, endpoint, {"google_ads"})
        assert google_draft["approved_channel_plans_count"] == 1
        assert google_draft["channel_plans_approved"] is False
        assert_draft(google_draft["channel_campaign_drafts"]["google_ads"], "google_ads", google_draft, user)
        assert draft_counts(owner, order) == 1
        google_draft_rows = draft_rows(owner, order)
        draft_worker(owner, order, "meta_ads", expected=1)

        # A valid signature and all correct Meta hashes still cannot bypass
        # the missing approval. This request differs only in authorization.
        premature_meta = copy.deepcopy(google_draft["channel_campaign_drafts"]["google_ads"])
        premature_meta.update({
            "provider": "meta_ads",
            "decision_fingerprint": google_draft["channels"]["meta_ads"]["decision_fingerprint"],
            "plan_fingerprint": fingerprints["meta_ads"],
            "media_cents": google_draft["channels"]["meta_ads"]["media_cents"],
            "definition": draft_definition("meta_ads", google_draft["approved_briefing"]),
        })
        assert signed_draft_post(owner, order, rehash_draft(premature_meta)) == 409
        assert draft_counts(owner, order) == 1
        draft_worker(owner, order, "google_ads")
        assert snapshot(context, endpoint, {"google_ads"}) == google_draft
        assert draft_rows(owner, order) == google_draft_rows, "Worker replay must preserve the entire draft row"

        assert page.goto(draft_url).status == 200
        assert page.locator("#channel-draft-summary").inner_text() == "1 de 2 rascunhos preparados"
        assert page.locator('[data-draft-status="google_ads"]').inner_text() == "Rascunho interno"
        assert page.locator('[data-draft-status="meta_ads"]').inner_text() == "Aguardando aprovação do plano"
        assert page.locator('[data-draft-headline="meta_ads"]').count() == 0
        assert_draft_presentation(page, google_draft, {"google_ads"})
        page.screenshot(path=str(screenshot_dir / "channel-drafts-desktop.png"), full_page=True)
        page.set_viewport_size({"width": 375, "height": 812})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (
            "Draft copy and literal HTML text must fit a 375px viewport"
        )
        page.screenshot(path=str(screenshot_dir / "channel-drafts-mobile.png"), full_page=True)
        page.set_viewport_size({"width": 1440, "height": 1100})
        assert page.goto(review_url).status == 200
        google_draft_link = page.locator('[data-channel-draft-link="google_ads"]')
        assert google_draft_link.inner_text() == "Ver rascunho de Google Ads"
        assert google_draft_link.get_attribute("href").endswith("/channel-drafts#channel-draft-google_ads")
        assert page.locator('[data-channel-draft-link="meta_ads"]').count() == 0

        current_meta = page.locator('[data-channel-approval="meta_ads"]')
        current_meta.locator("[name=ack_plan]").check()
        current_meta.get_by_role("button", name="Aprovar plano Meta Ads", exact=True).click()
        assert page.locator("#channel-approval-summary").inner_text() == "2 de 2 planos aprovados"
        assert page.locator("[data-channel-approval]").count() == 0
        approved = snapshot(context, endpoint, {"google_ads"})
        assert approved["channel_plans_approved"] is True
        assert approved["approved_channel_plans_count"] == 2
        for provider in PROVIDERS:
            plan = approved["channel_plans"][provider]
            assert plan["buyer_plan_approved"] is True
            assert plan["plan_approval_state"] == "synthetic_buyer_approved"
            assert plan["plan_fingerprint"] == fingerprints[provider]
        assert plan_counts(owner, order) == (2, 2)
        assert context.request.post(meta_url, form=meta_payload).status == 200
        assert plan_counts(owner, order) == (2, 2)
        expected_rows = sql(
            "SELECT provider||'|'||plan_fingerprint||'|'||approved_by "
            "FROM purchase_rehearsal.f423_channel_plan_approvals "
            f"WHERE customer_id='{owner}' AND order_id='{order}' ORDER BY provider"
        )
        assert expected_rows.splitlines() == [
            "google_ads|" + fingerprints["google_ads"] + "|" + user,
            "meta_ads|" + fingerprints["meta_ads"] + "|" + user,
        ]
        page.screenshot(path=str(screenshot_dir / "channel-plans-approved.png"), full_page=True)

        draft_worker(owner, order, "meta_ads")
        approved = snapshot(context, endpoint, PROVIDERS)
        assert approved["channel_plans_approved"] is True
        assert approved["approved_channel_plans_count"] == 2
        assert approved["channel_campaign_drafts"]["google_ads"] == google_draft["channel_campaign_drafts"]["google_ads"]
        for provider in PROVIDERS:
            assert_draft(approved["channel_campaign_drafts"][provider], provider, approved, user)
            assert approved["channel_plans"][provider]["plan_fingerprint"] == fingerprints[provider]
        assert draft_counts(owner, order) == 2
        expected_draft_rows = draft_rows(owner, order)
        for provider in PROVIDERS:
            draft_worker(owner, order, provider)
        assert snapshot(context, endpoint, PROVIDERS) == approved
        assert draft_rows(owner, order) == expected_draft_rows

        # Recompute every integrity hash so these tests prove the source
        # binding, not merely rejection of a malformed hash or signature.
        base_draft = approved["channel_campaign_drafts"]["google_ads"]
        budget_tamper = copy.deepcopy(base_draft)
        budget_tamper["media_cents"] += 1
        content_tamper = copy.deepcopy(base_draft)
        content_tamper["definition"]["ad_text"] = "Texto diferente do briefing aprovado"
        provider_tamper = copy.deepcopy(base_draft)
        provider_tamper["provider"] = "meta_ads"
        reviewer_tamper = copy.deepcopy(base_draft)
        reviewer_tamper["plan_approved_by"] = "demo-other-buyer"
        for label, candidate in [
            ("budget", budget_tamper), ("content", content_tamper),
            ("provider", provider_tamper), ("approval reviewer", reviewer_tamper),
        ]:
            assert signed_draft_post(owner, order, rehash_draft(candidate)) == 409, (
                f"A validly signed change to the {label} binding must be rejected"
            )
        assert snapshot(context, endpoint, PROVIDERS) == approved
        assert draft_rows(owner, order) == expected_draft_rows

        assert page.goto(draft_url).status == 200
        assert page.locator("#channel-draft-summary").inner_text() == "2 de 2 rascunhos preparados"
        assert_draft_presentation(page, approved, PROVIDERS)
        for provider in PROVIDERS:
            assert page.locator(f'[data-draft-status="{provider}"]').inner_text() == "Rascunho interno"
        page.screenshot(path=str(screenshot_dir / "channel-drafts-approved.png"), full_page=True)

        # A payment hold hides current approvals/drafts and prevents new
        # persistence while retaining the exact append-only history.
        sql(
            "UPDATE purchase_rehearsal.customer_orders SET payment_hold=true "
            f"WHERE customer_id='{owner}' AND id='{order}' AND revision={revision}"
        )
        held = snapshot(context, endpoint)
        assert held["purchase_state"] == "pending_or_unverified"
        assert not held["channel_plans"]
        for provider in PROVIDERS:
            draft_worker(owner, order, provider, expected=1)
        assert signed_draft_post(owner, order, base_draft) == 409
        assert draft_rows(owner, order) == expected_draft_rows
        sql(
            "UPDATE purchase_rehearsal.customer_orders SET payment_hold=false "
            f"WHERE customer_id='{owner}' AND id='{order}' AND revision={revision}"
        )
        assert snapshot(context, endpoint, PROVIDERS) == approved
        assert draft_rows(owner, order) == expected_draft_rows
        context.close()

        # Restart the real disposable PG18 and Laravel processes, preserving
        # their data volume. A new buyer login avoids relying on tmpfs sessions.
        command("restart", "database", "application")
        probe = browser.new_context()
        last_status = None
        for _ in range(40):
            try:
                assert sql("SELECT 1") == "1"
                last_status = probe.request.get(BASE + "/", timeout=3000).status
                if last_status == 200:
                    break
            except Exception:
                pass
            time.sleep(1)
        else:
            raise AssertionError(f"Portal did not recover after process restart; last HTTP {last_status}")
        probe.close()
        context, page = login(browser, user)
        restored = snapshot(context, endpoint, PROVIDERS)
        assert restored["channel_plans"] == approved["channel_plans"]
        assert restored["channel_campaign_drafts"] == approved["channel_campaign_drafts"]
        assert restored["channel_plans_approved"] is True
        assert restored["approved_channel_plans_count"] == 2
        assert plan_counts(owner, order) == (2, 2)
        assert draft_counts(owner, order) == 2
        assert draft_rows(owner, order) == expected_draft_rows
        assert sql(
            "SELECT provider||'|'||plan_fingerprint||'|'||approved_by "
            "FROM purchase_rehearsal.f423_channel_plan_approvals "
            f"WHERE customer_id='{owner}' AND order_id='{order}' ORDER BY provider"
        ) == expected_rows
        assert page.goto(review_url).status == 200
        assert page.locator("#channel-approval-summary").inner_text() == "2 de 2 planos aprovados"
        assert page.locator("[data-channel-approval]").count() == 0
        assert page.goto(draft_url).status == 200
        assert page.locator("#channel-draft-summary").inner_text() == "2 de 2 rascunhos preparados"
        assert_draft_presentation(page, restored, PROVIDERS)

        # Existing broad CI creates another buyer. Reuse it when present;
        # do not create accounts or relax login throttling just for this check.
        previous_file = Path("/tmp/portal-customer-ci.json")
        if previous_file.is_file():
            previous = json.loads(previous_file.read_text())
            assert re.fullmatch(r"demo-a-[0-9a-f]{10}", previous["user"])
            other_user = previous["user"].replace("demo-a-", "demo-b-", 1)
            other_context, _ = login(browser, other_user)
            assert other_context.request.get(review_url).status == 404, "Unrelated buyer must not read this order"
            assert other_context.request.get(draft_url).status == 404, "Unrelated buyer must not read these drafts"
            other_context.close()

        # Finally advance only this synthetic order revision via the CI owner.
        # Old rows remain an immutable history, but no current approval may leak.
        assert page.goto(BASE + "/client/overview").status == 200
        fresh_token = page.locator('form[action$="/logout"] [name=_token]').input_value()
        sql(
            "UPDATE purchase_rehearsal.customer_orders SET revision=revision+1 "
            f"WHERE customer_id='{owner}' AND id='{order}' AND revision={revision}"
        )
        stale = snapshot(context, endpoint)
        assert stale["order_revision"] == revision + 1
        assert not stale["channel_plans"]
        assert stale["channel_plans_approved"] is False
        assert stale["approved_channel_plans_count"] == 0
        assert stale["approved_briefing"] is None
        assert context.request.post(
            google_url, form=google_payload | {"_token": fresh_token}
        ).status == 409, "An old plan cannot be reapproved after the order revision changes"
        assert page.goto(review_url).status == 200
        assert page.locator("[data-channel-approval]").count() == 0
        assert page.locator("#channel-approval-summary").inner_text() == "0 de 2 planos aprovados"
        for provider in PROVIDERS:
            draft_worker(owner, order, provider, expected=1)
        assert signed_draft_post(owner, order, base_draft) == 409
        assert page.goto(draft_url).status == 200
        assert page.locator("#channel-draft-summary").inner_text() == "0 de 2 rascunhos preparados"
        assert page.locator("[data-draft-headline]").count() == 0
        assert_draft_presentation(page, stale, ())
        assert plan_counts(owner, order) == (2, 2), "Stale reviews must not alter immutable history"
        assert draft_counts(owner, order) == 2
        assert draft_rows(owner, order) == expected_draft_rows, "Stale drafts remain immutable but invisible"
        context.close()
        browser.close()

    print(
        "PASS F423 CHANNEL PLANS AND DRAFTS: same SQL-backed purchase, independent buyer approvals, "
        "per-channel unpublished drafts, signed source-binding negatives, escaped briefing preview, "
        "immutable replay, payment hold, PG18/application restart and stale revision denial; "
        "desktop/mobile rendering, no published campaigns, provider calls or charges"
    )


if __name__ == "__main__":
    main()
