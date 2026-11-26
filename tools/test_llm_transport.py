"""X2: provider request contract, independent of any model's preferred wording."""
import json
from unittest.mock import patch

import eval_npc


class Response:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return json.dumps({'message': {'content': '{"dialogue":"Hello."}', 'thinking': 'private reasoning'},
                           'eval_count': 10, 'eval_duration': 500000000, 'load_duration': 100000000,
                           'prompt_eval_count': 20, 'prompt_eval_duration': 250000000}).encode()


def main():
    with patch('eval_npc.urllib.request.urlopen', return_value=Response()) as call:
        content, duration, rate = eval_npc.post('test-model', 'system', [{'role':'user','content':'hello'}], {'type':'object'})
        body = json.loads(call.call_args.args[0].data)
        assert body.get('think') is False, 'X2 interactive requests must explicitly disable thinking'
        assert body['options']['num_ctx'] == 4096 and body['options']['num_predict'] == 220
        assert body['format'] == {'type':'object'} and body['messages'][0]['role'] == 'system'
        assert '"type":"object"' in body['messages'][0]['content'], 'Schema must be included in system prompt when constrained decoding is used'
        assert content == '{"dialogue":"Hello."}' and rate == 20 and duration >= 0
        metrics = {}
        eval_npc.post('test-model', 'system', [], {}, metrics=metrics, options={'top_k':40})
        assert json.loads(call.call_args.args[0].data)['messages'][0]['content'] == 'system'
        assert metrics['eval_count'] == 10 and metrics['prompt_eval_count'] == 20
        assert metrics['load_duration'] == 100000000 and metrics['seconds'] >= 0
        assert json.loads(call.call_args.args[0].data)['options']['top_k'] == 40
    print('PASS X2 explicit non-thinking, context/token limits, schema, final content and provider metrics')


if __name__ == '__main__':
    main()
