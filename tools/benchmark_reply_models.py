"""Benchmark reply replacements with the existing 3B model handling every other job.

Pull candidates first, then run serially with an idle editor (no PIE):
    python tools/benchmark_reply_models.py
    python tools/benchmark_reply_models.py --resume Saved/eval/reply_compare_<timestamp>

This changes no game settings, saves, prompts or evaluation thresholds. Runner completion
is not a quality pass: inspect each suite's exit code and unrounded counts in its output.
"""
import argparse
import contextlib
import importlib
import io
import json
from pathlib import Path
import statistics
import sys
import time

from village_agent_lock import locked_suite

import compare_local_models as compare
import eval_npc

BASE = 'llama3.2:3b'
MODELS = [BASE, 'llama3.1:8b', 'qwen3.5:9b-q4_K_M', 'gemma4:12b-it-q4_K_M']


def is_reply(schema):
    return {'dialogue', 'emotion', 'audio_bark'} <= set(schema.get('properties', {}))


def memory():
    result = compare.snapshot(BASE)
    result['all_models'] = compare.api('ps').get('models', [])
    return result


def save(folder, report):
    staged = folder / 'results.json.tmp'
    staged.write_text(json.dumps(report, indent=2), encoding='utf-8')
    staged.replace(folder / 'results.json')


def unload_candidates(models):
    loaded = compare.api('ps').get('models', [])
    unrelated = [row['name'] for row in loaded if row['name'] not in models]
    if unrelated:
        raise RuntimeError('Unrelated resident models; leave them undisturbed: ' + ', '.join(unrelated))
    for row in loaded:
        compare.api('generate', {'model': row['name'], 'keep_alive': 0})


@locked_suite
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models', nargs='+', default=MODELS, help='Reply models; quick jobs always use ' + BASE)
    parser.add_argument('--resume', type=Path, help='Resume an existing report without rerunning completed models')
    parser.add_argument('--runs', type=int, default=1, help='Seeds per conversation scenario')
    parser.add_argument('--scenarios', nargs='+', help='Optional subset of the existing conversation scenarios')
    parser.add_argument('--suites', nargs='+', choices=['fairness', 'conversations', 'heldout'],
                        default=['fairness', 'conversations', 'heldout'])
    args = parser.parse_args()
    models = list(dict.fromkeys(args.models))
    folder = args.resume or Path(eval_npc.ROOT) / 'Saved' / 'eval' / ('reply_compare_' + time.strftime('%Y%m%d_%H%M%S'))
    folder.mkdir(parents=True, exist_ok=True)
    config = {'baseline': BASE, 'reply_models': models, 'context': eval_npc.NUM_CTX,
              'think': False, 'sampling': compare.COMMON_OPTIONS}
    if args.runs < 1:
        parser.error('--runs must be positive')
    path = folder / 'results.json'
    report = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {
        **config, 'models': {},
        'note': 'Existing conversation/generalisation suites, unchanged scoring; see runs/scenarios metadata. Reply-schema routing only. '
                'Editor open, no PIE. Existing guards do not comprehensively measure semantic truth or natural voice.'}
    for key, value in config.items():
        if report.get(key) != value:
            raise ValueError('Resume configuration differs: ' + key)
    for key, value, default in [('conversation_runs', args.runs, 1), ('scenarios', args.scenarios, None),
                                ('suite_selection', args.suites, ['fairness', 'conversations', 'heldout'])]:
        if path.exists() and report.get(key, default) != value:
            raise ValueError('Resume configuration differs: ' + key)
        report[key] = value
    report.setdefault('ollama_version', compare.api('version'))
    schema = json.loads((Path(eval_npc.ROOT) / 'schemas' / 'npc_action_schema.json').read_text(encoding='utf-8'))
    schema.pop('$schema', None)
    original = eval_npc.post
    allowed = list(dict.fromkeys([BASE] + models))
    print('Report:', folder, flush=True)
    for candidate in models:
        required = set(args.suites) - ({'fairness'} if candidate != BASE else set())
        if required <= set(report['models'].get(candidate, {}).get('suites', {})):
            print('Keeping completed result:', candidate, flush=True)
            continue
        detail = compare.api('show', {'model': candidate})  # Missing downloads fail before evicting anything.
        unload_candidates(allowed)
        print('Replies:', candidate, '| all quick jobs:', BASE, flush=True)
        cold = []
        for model in dict.fromkeys([BASE, candidate]):
            metrics = {}
            original(model, 'Reply briefly in JSON.', [{'role': 'user', 'content': 'Hello.'}], schema,
                     metrics=metrics, options=compare.COMMON_OPTIONS)
            cold.append({'model': model, **metrics})
        result = {'details': detail.get('details'), 'cold': cold, 'co_resident_before': memory(), 'suites': {}}
        report['models'][candidate] = result
        save(folder, report)
        conversation_args = ['--runs', str(args.runs)]
        if args.scenarios:
            conversation_args += ['--scenarios'] + args.scenarios
        suites = [('conversations', 'sim_npc', conversation_args), ('heldout', 'eval_general', [])]
        if candidate == BASE:
            suites.insert(0, ('fairness', 'eval_fairness', ['--runs', '2']))
        for name, module_name, options in suites:
            if name not in args.suites:
                continue
            calls = []

            def routed(model, system, messages, output_schema, **kwargs):
                reply = is_reply(output_schema)
                actual = candidate if reply else BASE
                metrics = {}
                kwargs.update(metrics=metrics, options=compare.COMMON_OPTIONS)
                content, seconds, rate = original(actual, system, messages, output_schema, **kwargs)
                row = {'role': 'reply' if reply else 'quick', 'model': actual, **metrics}
                if reply:
                    row.update(system=system, messages=list(messages), content=content)
                calls.append(row)
                return content, seconds, rate

            output = io.StringIO()
            started = time.perf_counter()
            previous_argv = sys.argv
            eval_npc.post = routed
            try:
                module = importlib.import_module(module_name)
                with contextlib.redirect_stdout(output):
                    sys.argv = [module_name, '--model', BASE] + options
                    status = module.main()
            finally:
                eval_npc.post = original
                sys.argv = previous_argv
            assert all(row['model'] == BASE for row in calls if row['role'] == 'quick')
            text = output.getvalue()
            filename = candidate.replace(':', '_').replace('/', '_') + '_' + name + '.txt'
            header = 'Reply model: ' + candidate + '\nQuick-job model: ' + BASE + '\nCLI model below is overridden by schema routing.\n\n'
            (folder / filename).write_text(header + text, encoding='utf-8')
            times = [row['seconds'] for row in calls if row['role'] == 'reply']
            result['suites'][name] = {'exit_code': status, 'wall_seconds': time.perf_counter() - started, 'calls': calls,
                                     'reply_median': statistics.median(times) if times else None,
                                     'reply_p95': compare.percent(times, .95), 'memory_after': memory(), 'output': filename}
            save(folder, report)
            print(candidate, name, 'exit', status, '| reply median', result['suites'][name]['reply_median'],
                  '| reply p95', result['suites'][name]['reply_p95'], flush=True)
        unload_candidates(allowed)
    print('Finished:', folder, flush=True)
    return 0  # Comparison completion, not an assertion that every quality requirement passes.


if __name__ == '__main__':
    raise SystemExit(main())
