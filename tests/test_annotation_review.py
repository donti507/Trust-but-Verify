"""Current guidance never replaces original checker findings or human labels."""
from copy import deepcopy

from test_annotation_tool import complete
from trustswap.annotate import review

TEXT = ('Trade Date: 2024-01-04\nEffective Date: 2024-01-08\nTermination Date: 2029-01-08\n'
        'Fixed Rate: 4 percent\nNotional Amount: USD 1,000,000\n')
RATE = 'fixed_leg.fixed_rate'
AMOUNT = 'fixed_leg.notional_amount'


def test_current_review_is_specific_complete_and_does_not_mutate():
    form = complete(TEXT)
    form['fields'][RATE]['value'] = 'wrong-rate'
    form['fields'][AMOUNT]['value'] = 'lots'
    original = deepcopy(form)
    checks = {RATE: ['The value could not be parsed.'], AMOUNT: ['The value could not be parsed.']}
    result = review.collect(TEXT, form, stage='review', mode='blind', original=original, checks=checks)
    assert set(result['issues']) == {RATE, AMOUNT}
    assert "'wrong-rate'" in result['checks'][RATE][0]
    assert 'Invalid rate' in result['checks'][RATE][0]
    assert "'lots'" in result['checks'][AMOUNT][0]
    form['fields'][RATE]['value'] = '0.04'
    form['reviewed'] = [RATE]
    form['reasons'][RATE] = 'Re-read the rate line'
    result = review.collect(TEXT, form, stage='review', mode='blind', original=original, checks=checks)
    assert RATE not in result['issues'] and AMOUNT in result['issues']
    assert checks[RATE] == ['The value could not be parsed.']
    assert original['fields'][RATE]['value'] == 'wrong-rate'


def test_draft_and_controls_never_run_checker(monkeypatch):
    monkeypatch.setattr(review.checker, 'check', lambda *args: (_ for _ in ()).throw(AssertionError('blind checker leak')))
    form = complete(TEXT)
    assert review.collect(TEXT, form, stage='draft', mode='blind')['checks'] == {}
    assert review.collect(TEXT, form, stage='review', mode='control')['checks'] == {}


def test_specific_span_mismatch_and_all_required_fields():
    form = complete(TEXT)
    form['fields'][RATE]['value'] = '0.05'
    result = review.collect(TEXT, form, stage='review', mode='blind')
    assert any("'0.05'" in message and "'4 percent'" in message for message in result['checks'][RATE])
    form['fields'][RATE]['span'] = None
    form['fields']['effective_date']['status'] = ''
    result = review.collect(TEXT, form, stage='review', mode='blind')
    assert 'Select the exact source text.' in result['issues'][RATE]
    assert 'effective_date' in result['issues']


def test_malformed_form_guidance_does_not_crash():
    for value in (None, [], 'invalid', {}, {'structure': 'fixed_float', 'fields': []},
                  {'structure': 'fixed_float', 'fields': {RATE: 'invalid'}}):
        assert isinstance(review.collect(TEXT, value, stage='review', mode='blind'), dict)


def test_invalid_value_still_has_specific_help_after_recheck():
    form = complete(TEXT)
    form['fields'][RATE]['value'] = 'bad-rate'
    form['reviewed'] = [RATE]
    result = review.collect(TEXT, form, stage='review', mode='blind')
    assert result['checks'] == {}
    assert any("'bad-rate'" in message and '4%, 25 bps' in message for message in result['issues'][RATE])


def test_temporal_finding_identifies_actual_dates():
    form = complete(TEXT)
    form['fields']['trade_date']['value'] = '2024-01-09'
    result = review.collect(TEXT, form, stage='review', mode='blind')
    assert any('2024-01-09 is after effective date 2024-01-08' in message
               for message in result['checks']['trade_date'])


def test_checker_compares_canonical_codes_with_document_wording():
    examples = [
        ('payment_frequency', '6M', 'semi-annual'),
        ('reset_frequency', '3M', '3 months'),
        ('day_count_fraction', 'ACT/360', 'Actual/360'),
        ('day_count_fraction', 'ACT/365.FIXED', 'Actual/365 (Fixed)'),
        ('business_day_convention', 'MODFOLLOWING', 'Modified Following Business Day Convention'),
        ('floating_rate_option', 'USD-SOFR', 'USD SOFR'),
    ]
    for name, value, quote in examples:
        path = 'floating_leg.' + name
        item = {'status': 'explicit', 'value': value, 'span': [0, len(quote)], 'note': '', 'confirmed': True}
        assert review.checker.check(quote, {path: item}) == {}, (path, value, quote)
        mismatched = 'not a supported value'
        item['span'] = [0, len(mismatched)]
        assert review.checker.check(mismatched, {path: item}) == {path: ['The selected text does not support this value.']}
