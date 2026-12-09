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
        with page.expect_response(lambda response: response.url.endswith(f"/documents/{doc}/save") and
                                  response.request.post_data_json["form"]["fields"].get("effective_date", {}).get("note") == "Still checking the terms"):
            effective.locator("[data-note]").fill("Still checking the terms")
        playwright.expect(page.locator("#saved-state")).to_have_text("Saved locally")
        page.reload()
        playwright.expect(effective.locator("[data-note]")).to_have_value("Still checking the terms")
        playwright.expect(date_card.locator("[data-value]")).to_have_value("2024-01-04")
        with page.expect_response(lambda response: response.url.endswith(f"/documents/{doc}/save")):
            date_card.locator("[data-value]").press("Enter")
        playwright.expect(page.locator("#editor-error")).to_be_hidden()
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
        expected_start = text.index("4 percent")
        with page.expect_response(lambda response: response.url.endswith(f"/documents/{doc}/save") and
                                  response.request.post_data_json["form"]["fields"].get(RATE, {}).get("value") == "0.04" and
                                  response.request.post_data_json["form"]["fields"][RATE]["span"] == [expected_start, expected_start + 9]):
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


@pytest.mark.browser
def test_search_navigation_selects_original_text_without_saving_spans(local):
    from test_annotation_tool import save, view
    from trustswap.annotate import labels, workflow
    from trustswap.common.hashing import sha256_bytes
    import json

    playwright = pytest.importorskip("playwright.sync_api")
    app, path = local
    # Long fictional text with Unicode before the first hit and uneven whitespace.
    text = "📄 Fictional search fixture\n" + "\n".join(
        f"Section {i}\n" + ("Unrelated text " * 12 + "\n") * 25 +
        ("Trade   \n\tDate" if i == 0 else "TRADE DATE" if i == 1 else "Trade Date")
        for i in range(5)) + "\nFixed Rate: 4 percent\n<script>literal only</script>\n"
    with closing(store.connect(path)) as db, store.transaction(db):
        doc = db.execute("SELECT doc FROM cohort WHERE control=0 ORDER BY doc").fetchone()[0]
        offsets = json.dumps([[i, i + 1] for i in range(len(text))])
        db.execute("UPDATE documents SET text=?,text_hash=?,offsets=? WHERE id=?",
                   (text, sha256_bytes(text.encode()), offsets, doc))
    client = auth(app, "A1")
    post(client, f"/documents/{doc}/start", mode="blind")
    initial = labels.empty_form()
    initial["structure"] = "fixed_float"
    quote = text.splitlines()[0]
    initial["fields"]["notice_address"] = {"status": "explicit", "value": quote, "span": [0, len(quote)],
                                               "note": "Fictional prior annotation", "confirmed": False}
    assert save(client, doc, initial).status_code == 200

    with playwright.sync_playwright() as runtime:
        try:
            browser = runtime.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"),
                                              args=["--no-sandbox"])
        except playwright.Error:
            pytest.skip("Install Playwright Chromium to run the offline annotation browser test")
        page = browser.new_page(offline=True)
        errors, selection_calls = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def serve(route):
            assert route.request.url.startswith("http://localhost/")
            if route.request.url.endswith("/selection"):
                selection_calls.append(route.request.post_data_json)
            response = client.open(route.request.url, method=route.request.method,
                                   data=route.request.post_data or None, follow_redirects=True,
                                   headers={key: val for key, val in route.request.headers.items()
                                            if key in {"content-type", "x-csrf-token"}})
            response.direct_passthrough = False
            route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.get_data())

        page.route("**/*", serve)
        page.goto(f"http://localhost/documents/{doc}")
        source = page.locator("#source-text")
        query = page.get_by_role("searchbox", name="Find in document")
        count = page.locator("#source-search-count")
        highlights = page.locator("#source-highlights")
        playwright.expect(query).to_be_visible()
        assert query.bounding_box()["y"] < page.locator("#source-title").bounding_box()["y"]
        query.fill("trade   date")
        playwright.expect(count).to_have_text("1 of 5")
        assert highlights.locator("mark").count() == 5
        assert source.evaluate("s => s.value.slice(s.selectionStart, s.selectionEnd)") == "Trade   \n\tDate"
        playwright.expect(query).to_be_focused()  # typing must not jump to the textarea
        query.press("Enter")
        playwright.expect(count).to_have_text("2 of 5")
        assert source.evaluate("s => s.value.slice(s.selectionStart, s.selectionEnd)") == "TRADE DATE"
        query.press("Shift+Enter")
        playwright.expect(count).to_have_text("1 of 5")
        page.get_by_role("button", name="Previous match", exact=True).click()
        playwright.expect(count).to_have_text("5 of 5")
        assert source.evaluate("s => s.scrollTop") > 0
        page.set_viewport_size({"width": 1000, "height": 760})
        page.get_by_role("button", name="Next match", exact=True).click()
        page.get_by_role("button", name="Previous match", exact=True).click()
        playwright.expect(count).to_have_text("5 of 5")
        layout = source.evaluate("s => ({actual:s.scrollHeight, mirror:document.querySelector('#source-highlights').scrollHeight, line:parseFloat(getComputedStyle(s).lineHeight)})")
        assert abs(layout["actual"] - layout["mirror"]) <= 2 * layout["line"]
        box = highlights.locator("[data-current-match]").bounding_box()
        viewport = source.bounding_box()
        assert viewport["y"] <= box["y"] and box["y"] + box["height"] <= viewport["y"] + viewport["height"]
        page.get_by_role("button", name="Next match", exact=True).click()
        playwright.expect(count).to_have_text("1 of 5")
        assert source.input_value() == text
        assert highlights.text_content() == text
        assert not selection_calls  # search never invokes the selection/annotation API
        saved = view(client, doc)["form"]["fields"]
        assert saved["notice_address"] == initial["fields"]["notice_address"]
        assert all(answer["span"] is None for path, answer in saved.items() if path != "notice_address")
        for term in ["Trade Date", "Effective Date", "Termination Date", "Notional", "Fixed Rate", "Spread", "Business Day", "Day Count", "Payer"]:
            playwright.expect(page.get_by_role("button", name=term, exact=True)).to_be_visible()
        query.fill("does not exist")
        playwright.expect(count).to_have_text("0 of 0")
        playwright.expect(page.get_by_role("button", name="Next match", exact=True)).to_be_disabled()
        assert highlights.locator("mark").count() == 0
        query.fill("")
        playwright.expect(count).to_have_text("0 of 0")
        query.fill("<script>")
        assert highlights.locator("script").count() == 0
        assert highlights.text_content() == text
        # A search match can be used without changing the active field.
        page.locator("#structure").select_option("fixed_float")
        rate = page.locator('[data-path="fixed_leg.fixed_rate"]')
        rate.locator("[data-heading]").focus()
        query.fill("4 percent")
        with page.expect_response(lambda response: response.url.endswith(f"/documents/{doc}/selection")):
            page.get_by_role("button", name="Use selected text").click()
        playwright.expect(rate.locator("[data-value]")).to_have_value("0.04")
        start = text.index("4 percent")
        assert selection_calls[-1]["span"] == [start, start + len("4 percent")]
        page.get_by_role("button", name="Trade Date", exact=True).click()
        playwright.expect(query).to_have_value("Trade Date")
        playwright.expect(count).to_have_text("1 of 5")
        assert source.input_value() == text
        with closing(store.connect(path)) as db:
            record = workflow.document(db, doc)
            assert record["text"] == text
            assert record["text_hash"] == sha256_bytes(text.encode())
            assert record["offsets"] == offsets
        assert not errors
        browser.close()
