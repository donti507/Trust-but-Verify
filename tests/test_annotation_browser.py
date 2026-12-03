"""Optional Chromium check for annotation controls using only WSGI fixtures."""
from contextlib import closing
import os

import pytest

from test_annotation_tool import auth, corpus, local, post
from trustswap.annotate import store


@pytest.mark.browser
def test_editor_selection_keyboard_and_resume(local):
    playwright = pytest.importorskip("playwright.sync_api")
    app, path = local
    with closing(store.connect(path)) as db:
        doc = db.execute("SELECT doc FROM cohort WHERE control=0 ORDER BY doc").fetchone()[0]
    client = auth(app, "A1")
    post(client, f"/documents/{doc}/start", mode="blind")
    with playwright.sync_playwright() as runtime:
        executable = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
        try:
            browser = runtime.chromium.launch(executable_path=executable, args=["--no-sandbox"])
        except playwright.Error:
            pytest.skip("Install Playwright Chromium to run the offline annotation browser test")
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def serve(route):
            assert route.request.url.startswith("http://localhost/")
            response = client.open(route.request.url, method=route.request.method,
                                   data=route.request.post_data or None, follow_redirects=True,
                                   headers={key: val for key, val in route.request.headers.items()
                                            if key in {"content-type", "x-csrf-token"}})
            response.direct_passthrough = False
            route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.get_data())

        page.route("**/*", serve)
        page.goto(f"http://localhost/documents/{doc}")
        source = page.locator("#source-text")
        date_card = page.locator('[data-path="trade_date"]')
        effective = page.locator('[data-path="effective_date"]')
        page.locator("#structure").select_option("fixed_float")
        playwright.expect(date_card).to_be_visible()
        date_card.locator("[data-heading]").focus()
        source.evaluate("(node) => { const i = node.value.indexOf('04-Jan-2024'); node.setSelectionRange(i, i + 11); }")
        page.get_by_role("button", name="Use selected text").click()
        playwright.expect(date_card.locator("[data-value]")).to_have_value("2024-01-04")
        date_card.locator("[data-heading]").focus()
        page.keyboard.press("Tab")
        playwright.expect(effective.locator("[data-heading]")).to_be_focused()
        page.keyboard.press("a")
        playwright.expect(effective.locator("[data-status]")).to_have_value("absent")
        effective.locator("[data-note]").fill("Still checking the terms")
        playwright.expect(page.locator("#saved-state")).to_have_text("Saved locally")
        page.reload()
        playwright.expect(effective.locator("[data-note]")).to_have_value("Still checking the terms")
        playwright.expect(date_card.locator("[data-value]")).to_have_value("2024-01-04")
        date_card.locator("[data-value]").press("Enter")
        playwright.expect(page.locator("#editor-error")).to_contain_text("Choose a field status")
        assert not errors
        browser.close()


@pytest.mark.browser
@pytest.mark.parametrize("edit", ["value", "span"])
def test_edit_clears_only_stale_field_issues_and_preserves_review(local, edit):
    """Warnings describe the submitted answer, not the human's edited draft."""
    from test_annotation_tool import RATE, complete, save, view
    from trustswap.annotate import workflow

    playwright = pytest.importorskip("playwright.sync_api")
    app, path = local
    other = "fixed_leg.notional_amount"
    with closing(store.connect(path)) as db:
        doc = db.execute("SELECT doc FROM cohort WHERE control=0 ORDER BY doc").fetchone()[0]
        text = workflow.document(db, doc)["text"]
    client = auth(app, "A1")
    post(client, f"/documents/{doc}/start", mode="blind")
    form = complete(text)
    form["cursor"] = RATE
    form["fields"][other]["value"] = "unparseable"
    if edit == "value":
        form["fields"][RATE]["value"] = "unparseable"
    else:
        start = text.index("04-Jan-2024")
        form["fields"][RATE]["span"] = [start, start + 11]
    assert save(client, doc, form, submit=True).get_json()["stage"] == "review"
    original_checks = view(client, doc)["checks"]
    assert RATE in original_checks and other in original_checks

    with playwright.sync_playwright() as runtime:
        try:
            browser = runtime.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"),
                                              args=["--no-sandbox"])
        except playwright.Error:
            pytest.skip("Install Playwright Chromium to run the offline annotation browser test")
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def serve(route):
            assert route.request.url.startswith("http://localhost/")
            response = client.open(route.request.url, method=route.request.method,
                                   data=route.request.post_data or None, follow_redirects=True,
                                   headers={key: val for key, val in route.request.headers.items()
                                            if key in {"content-type", "x-csrf-token"}})
            response.direct_passthrough = False
            route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.get_data())

        page.route("**/*", serve)
        page.goto(f"http://localhost/documents/{doc}")
        card = page.locator(f'[data-path="{RATE}"]')
        issue = card.locator("[data-checker-issues]")
        untouched = page.locator(f'[data-path="{other}"] [data-checker-issues]')
        playwright.expect(issue).to_be_visible()
        playwright.expect(untouched).to_be_visible()
        card.locator("[data-note]").fill("Re-reading the source")
        playwright.expect(issue).to_be_visible()  # a note edit is not a value/span correction
        with page.expect_response(lambda response: response.url.endswith(f"/documents/{doc}/save")):
            if edit == "value":
                card.locator("[data-value]").fill("0.04")
            else:
                card.locator("[data-heading]").focus()
                page.locator("#source-text").evaluate(
                    "node => { const i = node.value.indexOf('4 percent'); node.setSelectionRange(i, i + 9); }")
                page.get_by_role("button", name="Use selected text").click()
            playwright.expect(issue).to_be_hidden()
            playwright.expect(untouched).to_be_visible()
        page.reload()
        playwright.expect(issue).to_be_hidden()
        playwright.expect(untouched).to_be_visible()
        assert view(client, doc)["checks"] == original_checks  # immutable findings still require re-check
        playwright.expect(card.locator("[data-rechecked]")).to_be_visible()
        assert not errors
        browser.close()
