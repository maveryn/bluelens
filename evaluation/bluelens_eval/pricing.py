"""API-equivalent estimates for observed Codex usage; never actual billing."""
from copy import deepcopy
from decimal import Decimal
import hashlib
import json

LUNA_STANDARD = {
    'id': 'gpt-6-luna-standard-2026-11-16', 'model': 'gpt-6-luna',
    'verified_on': '2026-11-16', 'currency': 'USD', 'unit': 'per_million_tokens',
    'service_tier': 'standard', 'cache_write_ttl_assumption': '30m',
    'regional_premium': False,
    'rates': {'input': '0.10', 'cached_input': '0.01', 'cache_write': '0.125', 'output': '0.50'},
    'long_context': {'above_input_tokens': 272000, 'input_multiplier': '2', 'output_multiplier': '1.5'},
    'sources': ['https://developers.openai.com/api/docs/models/gpt-6-luna',
                'https://developers.openai.com/api/docs/pricing',
                'https://developers.openai.com/api/docs/guides/prompt-caching'],
}
FIELDS = ('inputTokens', 'cachedInputTokens', 'cacheWriteInputTokens', 'outputTokens')
SOL_STANDARD = deepcopy(LUNA_STANDARD)
SOL_STANDARD.update(id='gpt-6-sol-standard-2026-11-16', model='gpt-6-sol',
    rates={'input': '2.00', 'cached_input': '0.20', 'cache_write': '2.50', 'output': '10.00'},
    sources=['https://developers.openai.com/api/docs/models/gpt-6-sol',
             'https://developers.openai.com/api/docs/pricing',
             'https://developers.openai.com/api/docs/guides/prompt-caching'])
PRICE_CARDS = {'gpt-6-luna': LUNA_STANDARD, 'gpt-6-sol': SOL_STANDARD}
for model, rates in (
    ('gpt-6.1-sol', {'input': '2.00', 'cached_input': '0.10', 'cache_write': '2.50', 'output': '10.00'}),
    ('gpt-6.1-terra', {'input': '1.00', 'cached_input': '0.05', 'cache_write': '1.25', 'output': '5.00'}),
):
    card = deepcopy(LUNA_STANDARD)
    card.update(id=model + '-standard-2026-11-19', model=model, verified_on='2026-11-19',
                rates=rates, sources=['https://developers.openai.com/api/docs/models/' + model,
                                      'https://developers.openai.com/api/docs/pricing',
                                      'https://developers.openai.com/api/docs/guides/prompt-caching'])
    PRICE_CARDS[model] = card


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def counts(raw):
    if not isinstance(raw, dict):
        raise ValueError('missing_usage_breakdown')
    # The pinned app-server schema defaults the cache-write field to zero.
    result = {key: raw.get(key, 0 if key == 'cacheWriteInputTokens' else None) for key in FIELDS}
    if any(type(v) is not int or v < 0 for v in result.values()):
        raise ValueError('invalid_or_missing_usage_counts')
    if result['cachedInputTokens'] + result['cacheWriteInputTokens'] > result['inputTokens']:
        raise ValueError('cache_counts_exceed_input')
    if 'reasoningOutputTokens' in raw and (type(raw['reasoningOutputTokens']) is not int
            or not 0 <= raw['reasoningOutputTokens'] <= result['outputTokens']):
        raise ValueError('invalid_reasoning_subset')
    if 'totalTokens' in raw and (type(raw['totalTokens']) is not int
            or raw['totalTokens'] != result['inputTokens'] + result['outputTokens']):
        raise ValueError('inconsistent_total_tokens')
    return result


def estimate(record):
    card = deepcopy(PRICE_CARDS.get(record.get('resolved_model', record.get('model'))))
    result = {'kind': 'hypothetical_api_equivalent', 'currency': 'USD', 'estimated_usd': None,
        'uncached_estimated_usd': None, 'status': 'unavailable', 'coverage': 'unknown',
        'price_card': card, 'price_card_hash': fingerprint(card) if card else None,
        'assumptions': ['Standard API tier, 30-minute cache writes, no regional premium or external tool fees.',
            'Apply API prices to observed Codex usage; API caching and request construction may differ.',
            'Reasoning tokens are a subset of outputTokens and are not charged twice.',
            'An omitted cacheWriteInputTokens uses the pinned protocol default of zero.']}
    if record.get('provider') == 'offline_fixture':
        result.update(status='offline_fixture', coverage='not_applicable', reason='No model inference; fixture tokens are not priced')
        return result
    if card is None:
        result['reason'] = 'No verified price card for the resolved model'
        return result
    updates = [e.get('params', {}).get('tokenUsage', {}) for e in record.get('events', [])
               if e.get('method') == 'thread/tokenUsage/updated']
    if not updates and record.get('usage') is not None:
        updates = [{'total': record['usage']}]
    if not updates:
        result['reason'] = 'No observed token usage'
        return result
    previous = dict.fromkeys(FIELDS, 0)
    breakdown = dict.fromkeys(('input', 'cached_input', 'cache_write', 'output'), Decimal(0))
    uncached = Decimal(0)
    intervals = 0
    try:
        for update in updates:
            current = counts(update.get('total'))
            delta = {k: current[k] - previous[k] for k in FIELDS}
            if any(v < 0 for v in delta.values()):
                raise ValueError('cumulative_usage_decreased')
            if not any(delta.values()):
                continue  # Repeated cumulative notifications are not additional usage.
            counts(delta)
            long_context = False
            if delta['inputTokens'] > card['long_context']['above_input_tokens']:
                # A large cumulative jump could cover many short requests. Only a matching
                # per-request breakdown establishes the long-context price for this jump.
                if counts(update.get('last')) != delta:
                    raise ValueError('request_boundaries_unknown_for_long_context_pricing')
                long_context = True
            in_mult = Decimal(card['long_context']['input_multiplier']) if long_context else Decimal(1)
            out_mult = Decimal(card['long_context']['output_multiplier']) if long_context else Decimal(1)
            token_counts = {'input': delta['inputTokens'] - delta['cachedInputTokens'] - delta['cacheWriteInputTokens'],
                'cached_input': delta['cachedInputTokens'], 'cache_write': delta['cacheWriteInputTokens'],
                'output': delta['outputTokens']}
            for key, amount in token_counts.items():
                multiplier = out_mult if key == 'output' else in_mult
                breakdown[key] += Decimal(amount) * Decimal(card['rates'][key]) * multiplier / Decimal(1000000)
            uncached += (Decimal(delta['inputTokens']) * Decimal(card['rates']['input']) * in_mult
                         + Decimal(delta['outputTokens']) * Decimal(card['rates']['output']) * out_mult) / Decimal(1000000)
            previous = current
            intervals += 1
        if record.get('usage') is not None and counts(record['usage']) != previous:
            raise ValueError('final_usage_differs_from_notifications')
    except (ValueError, TypeError, KeyError) as exc:
        result['reason'] = str(exc)
        return result
    result.update(status='estimated', coverage='complete' if record.get('usage_complete') else 'partial',
        estimated_usd=float(sum(breakdown.values())), uncached_estimated_usd=float(uncached),
        breakdown_usd={key: float(value) for key, value in breakdown.items()},
        observed_tokens=previous, usage_intervals=intervals)
    return result


def summarize(runs):
    """Summarize frozen estimates; do not silently reprice historical artifacts."""
    groups = {}
    skipped = {}
    seen = set()
    for run in runs:
        if run['id'] in seen:
            raise ValueError('Duplicate run ID in cost report')
        seen.add(run['id'])
        record = run.get('model_record', {})
        if fingerprint(record) != run.get('model_record_hash'):
            raise ValueError('Model record integrity check failed')
        cost = record.get('cost', {}).get('api_equivalent', {})
        if cost.get('status') != 'estimated':
            status = cost.get('status', 'not_recorded')
            skipped[status] = skipped.get(status, 0) + 1
            continue
        key = cost['price_card_hash']
        group = groups.setdefault(key, {'price_card': cost['price_card'], 'price_card_hash': key,
            'runs': 0, 'complete_usage_runs': 0, 'partial_usage_runs': 0,
            'estimated_usd': Decimal(0), 'uncached_estimated_usd': Decimal(0)})
        group['runs'] += 1
        group['complete_usage_runs' if cost['coverage'] == 'complete' else 'partial_usage_runs'] += 1
        group['estimated_usd'] += Decimal(str(cost['estimated_usd']))
        group['uncached_estimated_usd'] += Decimal(str(cost['uncached_estimated_usd']))
    for group in groups.values():
        for field in ('estimated_usd', 'uncached_estimated_usd'):
            group[field] = float(group[field])
    return {'kind': 'hypothetical_api_equivalent', 'actual_charges': 'not_measured',
            'groups': list(groups.values()), 'unpriced_runs': skipped,
            'note': 'Partial estimates cover observed usage only; unpriced runs are not treated as zero cost.'}
