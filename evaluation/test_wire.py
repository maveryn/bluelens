"""No network, credentials or lab services needed."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'evaluation'))
from bluelens_eval.adapter import parse_call, ProtocolError
from wire import envelope, for_receipts, object_calls


def params(value):
    return dict(threadId='a', turnId='b', tool='benchmark_call',
                arguments={'method':'search','args_json':value})


class WireTest(unittest.TestCase):
    def test_lossless(self):
        value = {'source protagonist': 'x', 'terms': ['"\\', 'Réunion'], 'limit': 2, 'nested': [False, None]}
        original = params(value)
        adapted = envelope(original)
        self.assertEqual(parse_call(adapted, ['search'], 'a','b'), ('search',value))
        self.assertEqual(original, params(value))
        self.assertEqual(json.loads(adapted['arguments']['args_json']),value)

    def test_rejections(self):
        for value in ([], 1, None, 'not json', '"string"', {'x':'a'*32768}):
            with self.assertRaises(ProtocolError):
                parse_call(envelope(params(value)),['search'],'a','b')
        for change in ({'tool':'other'}, {'turnId':'wrong'}, {'namespace':'other'}):
            with self.assertRaises(ProtocolError):
                parse_call(envelope({**params({}),**change}),['search'],'a','b')
        with self.assertRaises(ProtocolError):
            parse_call(envelope(params({})),['finish'],'a','b')

    def test_receipts(self):
        raw = params(' { "limit": 2 }')
        self.assertIs(envelope(raw),raw)
        item = dict(params({'limit':2}),id='x',type='dynamicToolCall')
        rec = dict(events=[dict(method='item/'+phase,params=dict(item=item))
                           for phase in ('started','completed')])
        self.assertEqual(object_calls(rec),['x'])
        view = for_receipts(rec)
        self.assertEqual(view['events'][1]['params']['item']['arguments']['args_json'],'{"limit":2}')
        self.assertEqual(item['arguments']['args_json'],{'limit':2})


if __name__ == '__main__':
    unittest.main()
