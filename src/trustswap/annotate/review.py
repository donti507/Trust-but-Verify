"""Current annotation guidance, separate from immutable first-submit findings."""
from trustswap.annotate import checker, labels


def _parse_error(path, value):
    try:
        checker.scalar(path, value, label=True)
    except (ValueError, ArithmeticError) as error:
        name = path.rsplit('.', 1)[-1]
        hint = ('Use a date such as 20-Mar-2012 or 2012-03-20.' if name in checker.DATE_NAMES else
                'Use a decimal (0.04) or an explicit rate (4%, 25 bps).' if name in checker.RATES else
                'Use an amount such as USD 1,000,000.' if name == 'notional_amount' else
                'Use a currency code such as USD.' if name == 'notional_currency' else
                'Use a frequency such as 3M, 6M, quarterly or annual.' if name.endswith('_frequency') else
                'Use an explicit day count such as ACT/360 or ACT/365.FIXED.' if name == 'day_count_fraction' else
                'Use a convention such as MODFOLLOWING or Modified Following.' if name == 'business_day_convention' else
                'Use a supported index code such as USD-SOFR.' if name == 'floating_rate_option' else
                'Use a supported calendar code or name, such as USNY or New York.')
        return f'Cannot parse {value!r}: {error}. {hint}'
    return None


def _finding(path, message, item, text, fields):
    value = item['value']
    if message == 'The value could not be parsed.':
        return _parse_error(path, value) or message
    if message == 'The selected text does not support this value.':
        start, end = item['span']
        quote = text[start:end]
        if len(quote) > 160:
            quote = quote[:157] + '…'
        return f'Value {value!r} does not match selected text {quote!r}. Correct the value or select its evidence again.'
    if message == 'A labelled term in the document has a different value.':
        candidates = sorted({str(candidate) for candidate, _ in checker.candidates(path, text)})
        return f'Your value is {value!r}; the labelled document term gives {", ".join(candidates[:3])}. Check the row and leg.'
    if 'trade date ≤' in message:
        dates = {}
        for name in checker.DATE_NAMES:
            if name in fields and fields[name]['status'] == 'explicit':
                try:
                    dates[name] = checker.scalar(name, fields[name]['value'], label=True)
                except ValueError:
                    pass
        trade, effective, termination = (dates.get(name) for name in checker.DATE_NAMES)
        failures = []
        if trade and effective and trade > effective:
            failures.append(f'Trade date {trade} is after effective date {effective}')
        if effective and termination and effective >= termination:
            failures.append(f'Termination date {termination} is not later than effective date {effective}')
        if trade and termination and trade >= termination:
            failures.append(f'Termination date {termination} is not later than trade date {trade}')
        return '; '.join(failures) + '.'
    return message


def collect(text, form, *, stage, mode, original=None, checks=None):
    """Report all current issues without changing forms, audit findings or labels."""
    issues, current_checks = {}, {}
    def add(path, message):
        message = message.rstrip('.') + '.'
        messages = issues.setdefault(path, [])
        if message not in messages:
            messages.append(message)
    if not isinstance(form, dict):
        return {'issues': {}, 'checks': {}}
    structure = form.get('structure')
    if not isinstance(structure, str) or structure not in labels.STRUCTURES:
        return {'issues': {'structure': ['Choose the swap structure to see its required fields.']}, 'checks': {}}
    fields = form.get('fields', {})
    if not isinstance(fields, dict):
        return {'issues': {'structure': ['The field form has an invalid format.']}, 'checks': {}}
    valid, typed_errors = {}, {}
    for path in labels.paths(structure):
        item = fields.get(path)
        if item is None:
            add(path, 'Choose a field status.')
            continue
        try:
            labels.answer(item, text, complete=True)
        except ValueError as error:
            if isinstance(item, dict) and item.get('status') == 'explicit' and isinstance(item.get('value'), str) and (not item['value'].strip() or item.get('span') is None):
                if not item['value'].strip():
                    add(path, 'Enter the value.')
                if item.get('span') is None:
                    add(path, 'Select the exact source text.')
            elif isinstance(item, dict) and isinstance(item.get('status'), str) and item.get('status') in {'absent', 'ambiguous'} and isinstance(item.get('note'), str) and not item['note'].strip():
                add(path, 'Explain why this field is absent or ambiguous.')
            else:
                add(path, str(error))
            continue
        valid[path] = item
        if stage == 'draft' and mode == 'prefill' and not item['confirmed']:
            add(path, 'Confirm this field after checking the source.')
        if stage == 'review':
            try:
                labels.typed(path, item)
            except ValueError as error:
                typed_errors[path] = _parse_error(path, item['value']) or str(error)
    if not form.get('flags_reviewed'):
        add('flags', 'Confirm the document characteristics, including when none apply.')
    if stage == 'review':
        reviewed = form.get('reviewed', [])
        if not isinstance(reviewed, list):
            reviewed = []
        if mode != 'control':
            for path, messages in checker.check(text, valid).items():
                if path not in reviewed:
                    current_checks[path] = [_finding(path, message, valid[path], text, valid) for message in messages]
                    for message in current_checks[path]:
                        add(path, message)
        for path, error in typed_errors.items():
            if not any(message.startswith('Cannot parse ') for message in current_checks.get(path, [])):
                add(path, error)
        for path in checks or {}:
            if path not in reviewed:
                add(path, 'Confirm that you re-checked this field.')
        if original:
            for path, before in original['fields'].items():
                after = fields.get(path)
                if path in valid and labels.raw_identity(before) != labels.raw_identity(after):
                    reasons = form.get('reasons', {})
                    reason = reasons.get(path, '') if isinstance(reasons, dict) else ''
                    if not isinstance(reason, str) or not reason.strip():
                        add(path, 'Enter a reason for changing this field.')
    return {'issues': issues, 'checks': current_checks}


def for_work(text, work):
    data = work['data']
    return collect(text, data['form'], stage=work['stage'], mode=data['mode'],
                   original=data.get('submitted'), checks=data.get('checks'))
