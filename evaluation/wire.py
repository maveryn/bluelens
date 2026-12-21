"""Losslessly serialize object-valued args_json. All validation remains in the pinned adapter."""
import json


def envelope(params):
    args = params.get('arguments')
    if (params.get('tool') != 'benchmark_call' or not isinstance(args, dict)
            or not isinstance(args.get('args_json'), dict)):
        return params
    wire = json.dumps(args['args_json'], ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    return {**params, 'arguments': {**args, 'args_json': wire}}


def for_receipts(record):
    # Keep the original Codex events on disk. Only the historical string reader needs a view.
    events = []
    for event in record['events']:
        item = event.get('params', {}).get('item', {})
        if item.get('type') == 'dynamicToolCall':
            event = {**event, 'params': {**event['params'], 'item': envelope(item)}}
        events.append(event)
    return {**record, 'events': events}


def object_calls(record):
    return [e['params']['item']['id'] for e in record['events'] if e['method'] == 'item/started'
            and e['params']['item'].get('type') == 'dynamicToolCall'
            and envelope(e['params']['item']) is not e['params']['item']]
