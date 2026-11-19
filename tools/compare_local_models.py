"""Run unchanged game evaluations serially with controlled sampling and record memory/provider metrics.

python tools/compare_local_models.py
Results and raw suite output: Saved/eval/model_compare_<timestamp>/
No saves, prompts, score thresholds or default game model are changed.
"""
import argparse
import contextlib
import importlib
import io
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time
import urllib.request

from village_agent_lock import locked_suite

import eval_npc

COMMON_OPTIONS = {'top_k':40, 'top_p':0.9, 'repeat_penalty':1.1, 'presence_penalty':0.0, 'frequency_penalty':0.0}
SUITES = [
    ('appraisal', 'eval_appraisal', ['--runs','2']),
    ('fairness', 'eval_fairness', ['--runs','2']),
    ('thoughts', 'eval_think', ['--runs','2']),
    ('conversations', 'sim_npc', ['--runs','1','--scenarios','greetings','terse','redemption','task_flow','buy','broke','prices','recall_days']),
    ('heldout', 'eval_general', []),
]


def api(path, body=None):
    url = eval_npc.URL.rsplit('/api/',1)[0] + '/api/' + path
    req = urllib.request.Request(url, None if body is None else json.dumps(body).encode(), {'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def snapshot(model):
    loaded = api('ps').get('models', [])
    row = next((x for x in loaded if x.get('name') == model or x.get('model') == model), {})
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    gpu = subprocess.run(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],
                         capture_output=True, text=True, creationflags=flags)
    # Working sets are host RAM observations, not model allocation or dedicated VRAM.
    ram = subprocess.run(['powershell','-NoProfile','-Command',
                          '(Get-Process -Name "ollama*","llama-server*" -ErrorAction SilentlyContinue | Measure-Object WorkingSet64 -Sum).Sum'],
                         capture_output=True, text=True, creationflags=flags)
    return {'ollama':row, 'gpu_total_used_mib':gpu.stdout.strip(), 'ollama_process_working_set_bytes':ram.stdout.strip()}


def percent(values, p):
    return sorted(values)[max(0, math.ceil(len(values)*p)-1)] if values else None


@locked_suite
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--models', nargs='+', default=['llama3.2:3b','qwen3.5:2b-q4_K_M'])
    parser.add_argument('--suites', nargs='+', choices=[s[0] for s in SUITES], default=[s[0] for s in SUITES])
    args = parser.parse_args()
    folder = Path(eval_npc.ROOT)/'Saved'/'eval'/('model_compare_'+time.strftime('%Y%m%d_%H%M%S'))
    folder.mkdir(parents=True)
    original = eval_npc.post
    report = {'context':eval_npc.NUM_CTX, 'think':False, 'sampling':COMMON_OPTIONS, 'ollama_version':api('version'),
              'note':'Suites/thresholds unchanged. One model at a time. Editor stays open; no PIE or parallel inference.', 'models':{}}
    print('Report:', folder, flush=True)
    for model in args.models:
        for loaded in api('ps').get('models', []):
            # Do not evict someone else's unrelated model.
            if loaded['name'] not in args.models:
                raise RuntimeError('Unrelated model is resident; stop comparison to avoid disturbing it: '+loaded['name'])
            api('generate', {'model':loaded['name'], 'keep_alive':0})
        print('Loading', model, flush=True)
        detail = api('show', {'model':model})
        metrics = {}
        original(model, 'Return the requested JSON.', [{'role':'user','content':'Say hello.'}],
                 {'type':'object','properties':{'dialogue':{'type':'string'}},'required':['dialogue']},
                 metrics=metrics, options=COMMON_OPTIONS)
        result = {'details':{k:detail.get(k) for k in ('details','capabilities','thinking','parameters')},
                  'cold_request':metrics, 'memory_before':snapshot(model), 'suites':{}}
        report['models'][model] = result
        for key, module_name, options in SUITES:
            if key not in args.suites:
                continue
            calls = []
            def observed(*a, **kw):
                data = {}
                kw.update(metrics=data, options=COMMON_OPTIONS)
                response = original(*a, **kw)
                calls.append(data)
                return response
            eval_npc.post = observed
            output = io.StringIO()
            before = time.perf_counter()
            try:
                module = importlib.import_module(module_name)
                with contextlib.redirect_stdout(output):
                    sys.argv = [module_name,'--model',model] + options
                    status = module.main()
            finally:
                eval_npc.post = original
            seconds = [x['seconds'] for x in calls]
            text = output.getvalue()
            name = model.replace(':','_').replace('/','_')+'_'+key+'.txt'
            (folder/name).write_text(text, encoding='utf-8')
            result['suites'][key] = {'exit_code':status, 'wall_seconds':time.perf_counter()-before,
                                      'calls':calls, 'median_seconds':statistics.median(seconds) if seconds else None,
                                      'p95_seconds':percent(seconds,.95), 'memory_after':snapshot(model), 'output':name}
            (folder/'results.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
            print(model, key, 'exit',status, '|',len(calls),'calls | median',round(statistics.median(seconds),3),
                  '| p95',round(percent(seconds,.95),3), flush=True)
            for line in text.splitlines():
                if line.startswith(('PASS ','FAIL ','F1 ','TH5 ','GEN','P1 detail:')):
                    print(' ',line, flush=True)
        api('generate', {'model':model, 'keep_alive':0})
    print('Finished:',folder,flush=True)
    return 0  # Results include unmet requirements; this is a comparison runner, not a new pass threshold.


if __name__ == '__main__':
    raise SystemExit(main())
