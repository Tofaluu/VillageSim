"""Measure idle and loaded GPU/host working sets with one model resident, same 4K context and editor state."""
import argparse
import json
from pathlib import Path
import time

from village_agent_lock import locked_suite

import compare_local_models as compare
import eval_npc


@locked_suite
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--models', nargs='+', default=['llama3.2:3b','qwen3.5:2b-q4_K_M'])
    args = parser.parse_args()
    path = Path(eval_npc.ROOT)/'Saved'/'eval'/('model_memory_'+time.strftime('%Y%m%d_%H%M%S')+'.json')
    report = {'context':eval_npc.NUM_CTX, 'think':False, 'models':{},
              'note':'Three idle/loaded observations each; host working sets include ollama and llama-server processes. '
                     'GPU used is whole-device memory, including the editor/desktop; this is a steady-state observation, not a peak.'}
    for model in args.models:
        for loaded in compare.api('ps').get('models', []):
            if loaded['name'] not in args.models:
                raise RuntimeError('Unrelated model resident: '+loaded['name'])
            compare.api('generate', {'model':loaded['name'],'keep_alive':0})
        time.sleep(2)
        if compare.api('ps').get('models'):
            raise RuntimeError('Previous model did not unload')
        idle = []
        for _ in range(3):
            idle.append(compare.snapshot(model))
            time.sleep(1)
        for _ in range(2):
            eval_npc.post(model,'Return a short greeting as JSON.',[{'role':'user','content':'Hello.'}],
                          {'type':'object','properties':{'dialogue':{'type':'string'}},'required':['dialogue']},
                          options=compare.COMMON_OPTIONS)
        samples = []
        for _ in range(3):
            samples.append(compare.snapshot(model))
            time.sleep(1)
        assert all(x['ollama'].get('context_length') == eval_npc.NUM_CTX for x in samples)
        report['models'][model] = {'idle':idle,'loaded':samples}
        path.write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(model, 'model VRAM bytes',samples[-1]['ollama'].get('size_vram'),
              '| total GPU MiB',samples[-1]['gpu_total_used_mib'],
              '| host working set bytes',samples[-1]['ollama_process_working_set_bytes'],flush=True)
        compare.api('generate', {'model':model,'keep_alive':0})
    print('Memory report:',path,flush=True)


if __name__ == '__main__':
    main()
