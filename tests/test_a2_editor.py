"""A2 save/selection races and field-by-field review, entirely offline."""
from contextlib import closing
import json
from types import SimpleNamespace

import pytest

from test_annotation_tool import auth, complete, corpus, local, post, save, view
from trustswap.annotate import store, workflow

RATE = 'fixed_leg.fixed_rate'
AMOUNT = 'fixed_leg.notional_amount'


@pytest.fixture
def a2(local):
    import os
    playwright = pytest.importorskip('playwright.sync_api')
    app, path = local
    with closing(store.connect(path)) as db:
        doc = db.execute('SELECT doc FROM cohort WHERE overlap=1 ORDER BY doc').fetchone()[0]
        text = workflow.document(db, doc)['text']
    client = auth(app, 'A2')
    post(client, f'/documents/{doc}/start', mode='blind')
    state = {'selection': False, 'save': False, 'failure': None, 'held': []}
    errors = []
    with playwright.sync_playwright() as runtime:
        try:
            browser = runtime.chromium.launch(executable_path=os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE'), args=['--no-sandbox'])
        except playwright.Error:
            pytest.skip('Install Chromium to run A2 browser regressions')
        page = browser.new_page(offline=True)
        # Also test response guards when cancellation cannot prevent a late response.
        page.add_init_script('window.AbortController = class { abort() {} };')
        page.on('pageerror', lambda error: errors.append(str(error)))
        def fulfill(route, packet):
            route.fulfill(**packet)
        def serve(route):
            request = route.request
            assert request.url.startswith('http://localhost/')
            kind = 'selection' if request.url.endswith('/selection') else 'save' if request.url.endswith('/save') else None
            if kind == 'save' and state['failure']:
                route.fulfill(status=state['failure'], content_type='application/json', body=json.dumps({'error': 'Temporary save problem'}))
                return
            response = client.open(request.url, method=request.method, data=request.post_data or None, follow_redirects=True,
                                   headers={k: v for k, v in request.headers.items() if k in {'content-type', 'x-csrf-token'}})
            response.direct_passthrough = False
            packet = {'status': response.status_code, 'headers': dict(response.headers), 'body': response.get_data()}
            if kind and state[kind]:
                state['held'].append((kind, route, packet, request.post_data_json))
            else:
                fulfill(route, packet)
        page.route('**/*', serve)
        def wait_held(kind, count=1):
            for _ in range(200):
                found = [item for item in state['held'] if item[0] == kind]
                if len(found) >= count:
                    return found
                page.wait_for_timeout(10)
            raise AssertionError(f'No held {kind} request')
        def release(item):
            state['held'].remove(item)
            fulfill(item[1], item[2])
        fixture = SimpleNamespace(page=page, client=client, doc=doc, path=path, text=text,
                                  state=state, held=wait_held, release=release, expect=playwright.expect)
        yield fixture
        browser.close()
        assert not errors


def start(a2):
    a2.page.goto(f'http://localhost/documents/{a2.doc}')
    a2.page.locator('#structure').select_option('fixed_float')


def select(a2, path, quote):
    a2.page.locator(f'[data-path="{path}"] [data-heading]').focus()
    a2.page.locator('#source-text').evaluate('(node, quote) => {const start=node.value.indexOf(quote);node.setSelectionRange(start,start+quote.length)}', quote)
    a2.page.get_by_role('button', name='Use selected text').click()


@pytest.mark.browser
def test_late_selection_cannot_overwrite_manual_correction(a2):
    start(a2)
    a2.state['selection'] = True
    select(a2, RATE, '4 percent')
    pending = a2.held('selection')[0]
    value = a2.page.locator(f'[data-path="{RATE}"] [data-value]')
    value.fill('0.06')
    a2.release(pending)
    a2.expect(value).to_have_value('0.06')
    with a2.page.expect_response(lambda response: response.url.endswith('/save')):
        value.press('Enter')
    assert view(a2.client, a2.doc)['stage'] == 'draft'
    a2.expect(value).to_have_value('0.06')
    a2.page.reload()
    a2.expect(value).to_have_value('0.06')


@pytest.mark.browser
def test_last_span_wins_when_responses_arrive_out_of_order(a2):
    start(a2)
    a2.state['selection'] = True
    select(a2, AMOUNT, '4 percent')
    first = a2.held('selection')[0]
    select(a2, AMOUNT, 'USD 1,000,000')
    second = a2.held('selection', 2)[1]
    a2.release(second)
    value = a2.page.locator(f'[data-path="{AMOUNT}"] [data-value]')
    a2.expect(value).to_have_value('1000000')
    a2.release(first)
    a2.expect(value).to_have_value('1000000')
    with a2.page.expect_response(lambda response: response.url.endswith('/save')):
        value.press('Enter')
    answer = view(a2.client, a2.doc)['form']['fields'][AMOUNT]
    start_index = a2.text.index('USD 1,000,000')
    assert answer['span'] == [start_index, start_index + len('USD 1,000,000')]


@pytest.mark.browser
def test_old_save_ack_does_not_claim_newer_edit_is_saved(a2):
    start(a2)
    # Let the structure change finish before delaying value saves.
    a2.page.get_by_role('button', name='Save now', exact=True).click()
    a2.expect(a2.page.locator('#saved-state')).to_have_text('Saved locally')
    a2.state['save'] = True
    value = a2.page.locator(f'[data-path="{RATE}"] [data-value]')
    value.fill('0.04')
    first = a2.held('save')[0]
    value.fill('0.05')
    a2.release(first)
    a2.expect(value).to_have_value('0.05')
    a2.expect(a2.page.locator('#saved-state')).not_to_have_text('Saved locally')
    second = a2.held('save')[0]
    assert second[3]['form']['fields'][RATE]['value'] == '0.05'
    a2.state['save'] = False
    a2.release(second)
    a2.expect(a2.page.locator('#saved-state')).to_have_text('Saved locally')
    assert view(a2.client, a2.doc)['form']['fields'][RATE]['value'] == '0.05'


@pytest.mark.browser
def test_reload_recovers_edit_made_during_pending_save(a2):
    start(a2)
    a2.state['save'] = True
    value = a2.page.locator(f'[data-path="{RATE}"] [data-value]')
    value.fill('0.04')
    a2.held('save')
    value.fill('0.05')
    a2.state['save'] = False
    backup = a2.page.evaluate("JSON.parse(sessionStorage.getItem(JSON.parse(document.querySelector('#editor-data').textContent).recovery_key))")
    server = view(a2.client, a2.doc)
    assert backup['form']['fields'][RATE]['value'] == '0.05'
    assert backup['sent'] == server['form'], {key: (backup['sent'].get(key), server['form'].get(key)) for key in server['form'] if backup['sent'].get(key) != server['form'].get(key)}
    a2.page.reload()
    a2.expect(value).to_have_value('0.05')
    a2.expect(a2.page.locator('#saved-state')).to_have_text('Saved locally')
    assert view(a2.client, a2.doc)['form']['fields'][RATE]['value'] == '0.05'


@pytest.mark.browser
def test_failed_save_keeps_correction_and_can_retry(a2):
    start(a2)
    a2.state['failure'] = 503
    value = a2.page.locator(f'[data-path="{RATE}"] [data-value]')
    value.fill('0.07')
    a2.expect(a2.page.locator('#saved-state')).to_contain_text('Not saved')
    a2.expect(value).to_have_value('0.07')
    a2.state['failure'] = None
    a2.page.get_by_role('button', name='Save now', exact=True).click()
    a2.expect(a2.page.locator('#saved-state')).to_have_text('Saved locally')
    a2.page.reload()
    a2.expect(value).to_have_value('0.07')


@pytest.mark.browser
def test_sidebar_guides_two_specific_errors_to_completion(a2):
    form = complete(a2.text)
    form['fields'][RATE]['value'] = 'bad-rate'
    form['fields'][AMOUNT]['value'] = 'lots'
    assert save(a2.client, a2.doc, form, submit=True).get_json()['stage'] == 'review'
    original_checks = view(a2.client, a2.doc)['checks']
    a2.page.goto(f'http://localhost/documents/{a2.doc}')
    a2.expect(a2.page.locator('#issue-count')).to_contain_text('2 fields')
    for path, correct, reason in [(RATE, '0.04', 'Re-read the fixed rate'), (AMOUNT, '1000000', 'Re-read the notional')]:
        button = a2.page.locator(f'#issue-list [data-issue-path="{path}"]')
        a2.expect(button).to_contain_text('Cannot parse')
        button.click()
        card = a2.page.locator(f'[data-path="{path}"]')
        a2.expect(card).to_have_class('panel field active')
        heading_box = card.locator('[data-heading]').bounding_box()
        assert 0 <= heading_box['y'] < a2.page.viewport_size['height']
        card.locator('[data-value]').fill(correct)
        card.locator('[data-reason]').fill(reason)
        with a2.page.expect_response(lambda response: response.url.endswith('/save') and
                                     path in response.request.post_data_json['form']['reviewed']):
            card.locator('[data-rechecked]').check()
        a2.expect(button).to_have_count(0)
        a2.expect(card.locator('[data-checker-issues]')).to_be_hidden()
    a2.expect(a2.page.locator('#issue-count')).to_have_text('0 fields · 0 issues remaining')
    a2.page.reload()
    a2.expect(a2.page.locator('#issue-count')).to_have_text('0 fields · 0 issues remaining')
    assert view(a2.client, a2.doc)['checks'] == original_checks
    a2.page.get_by_role('button', name='Finalize labels', exact=True).click()
    a2.expect(a2.page.locator('#saved-state')).to_have_text('Finalized')
    assert view(a2.client, a2.doc)['stage'] == 'final'


@pytest.mark.browser
def test_other_tab_conflict_keeps_latest_edits_for_download(a2):
    start(a2)
    a2.page.get_by_role('button', name='Save now', exact=True).click()
    a2.expect(a2.page.locator('#saved-state')).to_have_text('Saved locally')
    current = view(a2.client, a2.doc)
    newer = current['form']
    newer['fields'][RATE] = {'status': 'explicit', 'value': '0.02', 'span': None, 'note': '', 'confirmed': False}
    assert save(a2.client, a2.doc, newer, current['revision']).status_code == 200
    value = a2.page.locator(f'[data-path="{RATE}"] [data-value]')
    value.fill('0.08')
    a2.expect(a2.page.locator('#saved-state')).to_contain_text('Another tab')
    a2.expect(value).to_have_value('0.08')
    a2.expect(a2.page.locator('#draft-recovery')).to_be_visible()
    value.fill('0.09')
    with a2.page.expect_download() as downloaded:
        a2.page.get_by_role('button', name='Download unsaved corrections', exact=True).click()
    from pathlib import Path
    backup = json.loads(Path(downloaded.value.path()).read_text())
    assert backup['form']['fields'][RATE]['value'] == '0.09'
    assert view(a2.client, a2.doc)['form']['fields'][RATE]['value'] == '0.02'


@pytest.mark.browser
def test_back_forward_cache_refreshes_current_draft(a2):
    start(a2)
    value = a2.page.locator(f'[data-path="{RATE}"] [data-value]')
    with a2.page.expect_response(lambda response: response.url.endswith('/save')):
        value.fill('0.04')
        value.press('Enter')
    a2.expect(a2.page.locator('#saved-state')).to_have_text('Saved locally')
    with a2.page.expect_navigation():
        a2.page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
    a2.expect(value).to_have_value('0.04')
