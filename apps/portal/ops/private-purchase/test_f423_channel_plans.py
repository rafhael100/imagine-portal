"""F423: buyer review of persisted Google + Meta plans for one owned order.

Runs only against the disposable CI Compose database and local HTTP Portal.
The preceding sandbox fixture creates the order and reviews its exact briefing;
this test exercises the separate Performance worker, buyer approvals and restart.
It never calls an advertising or payment provider.
"""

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


def snapshot(context, endpoint):
    response = context.request.get(endpoint)
    assert response.status == 200, f"Buyer snapshot HTTP {response.status}"
    result = response.json()
    assert result["operational_enabled"] is False
    assert result["ads_write_enabled"] is False
    assert result["billable"] is False
    assert result["campaign_drafts_created"] == 0, "Plan review does not create campaign drafts"
    assert all(c["campaign_state"] == "not_created" for c in result["channels"].values())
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

    # These guards concern the two NEW ledgers used by the feature, not a
    # rerun of unrelated mandate, transport or provider-policy test suites.
    for table in ("f423_channel_plans", "f423_channel_plan_approvals"):
        assert sql(
            "SELECT relrowsecurity AND relforcerowsecurity FROM pg_class "
            f"WHERE oid='purchase_rehearsal.{table}'::regclass"
        ) == "t", f"{table} must enforce FORCE RLS"
        assert sql(
            "SELECT NOT ("
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','UPDATE') OR "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','DELETE') OR "
            f"has_table_privilege('purchase_rehearsal_a','purchase_rehearsal.{table}','TRUNCATE'))"
        ) == "t", f"{table} must stay append-only for the runtime"

    endpoint = BASE + "/shop/orders/" + order + "/performance-snapshot"
    review_url = BASE + "/shop/orders/" + order + "/channel-plans"
    screenshot_dir = Path(os.environ.get("PORTAL_CHANNEL_PLAN_SHOTS_DIR", "/tmp/portal-channel-plan-shots"))
    screenshot_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=shutil.which("google-chrome") or shutil.which("chromium"),
            headless=True, args=["--no-sandbox"],
        )
        anonymous = browser.new_context()
        assert anonymous.request.get(review_url).status == 403
        assert anonymous.request.get(endpoint).status == 403
        anonymous.close()

        context, page = login(browser, user)
        assert context.request.get(
            BASE + "/shop/orders/TEST-" + "f" * 32 + "/channel-plans"
        ).status == 404, "Missing or unowned order must not expose channel plans"
        initial = snapshot(context, endpoint)
        assert initial["company_id"] == owner and initial["order_id"] == order
        assert initial["purchase_state"] == "synthetic_confirmed"
        assert initial["briefing_review_actor"] == user
        assert initial["approved_briefing_revision"] == revision
        assert initial["approved_briefing_sha256"] == digest
        assert set(initial["channels"]) == PROVIDERS
        assert not initial["channel_plans"]
        assert initial["channel_plans_approved"] is False
        assert initial["approved_channel_plans_count"] == 0
        assert page.goto(review_url).status == 200
        assert page.locator("[data-channel]").count() == 2
        assert page.locator("[data-channel-approval]").count() == 0
        assert page.locator("#channel-approval-summary").inner_text() == "0 de 2 planos aprovados"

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

        current_meta = page.locator('[data-channel-approval="meta_ads"]')
        current_meta.locator("[name=ack_plan]").check()
        current_meta.get_by_role("button", name="Aprovar plano Meta Ads", exact=True).click()
        assert page.locator("#channel-approval-summary").inner_text() == "2 de 2 planos aprovados"
        assert page.locator("[data-channel-approval]").count() == 0
        approved = snapshot(context, endpoint)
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
        restored = snapshot(context, endpoint)
        assert restored["channel_plans"] == approved["channel_plans"]
        assert restored["channel_plans_approved"] is True
        assert restored["approved_channel_plans_count"] == 2
        assert plan_counts(owner, order) == (2, 2)
        assert sql(
            "SELECT provider||'|'||plan_fingerprint||'|'||approved_by "
            "FROM purchase_rehearsal.f423_channel_plan_approvals "
            f"WHERE customer_id='{owner}' AND order_id='{order}' ORDER BY provider"
        ) == expected_rows
        assert page.goto(review_url).status == 200
        assert page.locator("#channel-approval-summary").inner_text() == "2 de 2 planos aprovados"
        assert page.locator("[data-channel-approval]").count() == 0

        # Existing broad CI creates another buyer. Reuse it when present;
        # do not create accounts or relax login throttling just for this check.
        previous_file = Path("/tmp/portal-customer-ci.json")
        if previous_file.is_file():
            previous = json.loads(previous_file.read_text())
            assert re.fullmatch(r"demo-a-[0-9a-f]{10}", previous["user"])
            other_user = previous["user"].replace("demo-a-", "demo-b-", 1)
            other_context, _ = login(browser, other_user)
            assert other_context.request.get(review_url).status == 404, "Unrelated buyer must not read this order"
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
        assert context.request.post(
            google_url, form=google_payload | {"_token": fresh_token}
        ).status == 409, "An old plan cannot be reapproved after the order revision changes"
        assert page.goto(review_url).status == 200
        assert page.locator("[data-channel-approval]").count() == 0
        assert page.locator("#channel-approval-summary").inner_text() == "0 de 2 planos aprovados"
        assert plan_counts(owner, order) == (2, 2), "Stale reviews must not alter immutable history"
        context.close()
        browser.close()

    print(
        "PASS F423 CHANNEL PLANS: same two-channel SQL-backed purchase, separate signed worker, "
        "independent buyer approvals, immutable replay, PG18/application restart, stale revision denial, "
        "and desktop/mobile rendering; no campaigns, provider calls or charges"
    )


if __name__ == "__main__":
    main()
