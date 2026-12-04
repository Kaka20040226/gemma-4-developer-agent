"""Kaggle-only paired evaluation. Run settings are embedded by the notebook builder.

API usage follows the official Getting Started notebook (Ryan Holbrook):
https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent
This is a development screen, not a prediction of the leaderboard score.
"""

import asyncio
import concurrent.futures
import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path


RUN_SEED = 20261110
MODEL = 'gemma-4-31b-it-qat-w4a16-ct'
DATA = Path('/kaggle/input/competitions/gemma-4-developer-agent')
WHEELS = Path('/kaggle/input/datasets/metric/gemma-4-developer-agent-wheelhouse')
OUT = Path('/kaggle/working') / (RUN_ID.split('-')[0] + '_paired_eval')


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, default=str))


def append(name, value):
    with (OUT / name).open('a') as stream:
        stream.write(json.dumps(value, default=str) + '\n')


def run_sync(coroutine):
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coroutine).result()


def trace_diagnostics(path):
    if not path.is_file():
        return {'trace_present': False, 'max_completion_tokens': None,
                'output_limit_nudges': None, 'tool_marker_nudges': None,
                'submit_patch_calls': None, 'llm_calls': None,
                'max_prompt_tokens': None, 'repeated_read_file_calls': None}
    steps = json.loads(path.read_text())['steps']
    reads = [json.dumps(call.get('arguments'), sort_keys=True)
             for step in steps for call in step.get('tool_calls', [])
             if call.get('function_name') == 'read_file']
    nudges = [
        step.get('message', '') for step in steps
        if (step.get('extra') or {}).get('event_type') == 'continuation_nudge'
    ]
    return {
        'trace_present': True,
        'repeated_read_file_calls': len(reads) - len(set(reads)),
        'max_prompt_tokens': max(
            ((step.get('metrics') or {}).get('prompt_tokens') or 0 for step in steps),
            default=0,
        ),
        'submit_patch_calls': sum(
            call.get('function_name') == 'submit_patch'
            for step in steps for call in step.get('tool_calls', [])),
        'llm_calls': sum(step.get('llm_call_count') or 0 for step in steps),
        'max_completion_tokens': max(
            ((step.get('metrics') or {}).get('completion_tokens') or 0 for step in steps),
            default=0,
        ),
        'output_limit_nudges': sum('token limit while thinking' in text for text in nudges),
        'tool_marker_nudges': sum('before the tool call finished closing' in text for text in nudges),
    }


def install_runtime():
    for key, value in {
        'TRANSFORMERS_NO_TF': '1', 'TRANSFORMERS_NO_FLAX': '1',
        'TRANSFORMERS_OFFLINE': '1', 'VLLM_NO_USAGE_STATS': '1',
        'VLLM_WORKER_MULTIPROC_METHOD': 'spawn',
        'VLLM_ENGINE_READY_TIMEOUT_S': '1200',
        'VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS': '1',
        'LITELLM_LOCAL_MODEL_COST_MAP': 'True', 'LITELLM_TELEMETRY': 'False',
        'OTEL_SDK_DISABLED': 'true', 'NCCL_DEBUG': 'WARN',
        'OPENAI_API_KEY': 'EMPTY', 'LOCAL_API_KEY': 'EMPTY',
    }.items():
        os.environ[key] = value
    local_wheels = Path('/tmp') / (RUN_ID + '-wheel-links')
    local_wheels.mkdir()
    for source in sorted(WHEELS.glob('*.whl')):
        if 'cutlass' in source.name.lower():
            continue
        name = source.name
        if 'cu128' in name and '+' not in name:
            name = name.replace('cu128', '+cu128')
        (local_wheels / name).symlink_to(source)
    wheels = sorted(str(p) for p in local_wheels.glob('*.whl'))
    assert wheels, 'Attach metric/gemma-4-developer-agent-wheelhouse'
    subprocess.run(
        [sys.executable, '-m', 'pip', 'install', '-q', '--no-deps',
         '--force-reinstall', *wheels], check=True
    )
    save('runtime.json', {
        'packages': {p: importlib.metadata.version(p) for p in
                     ['swegemma', 'adk-submission', 'google-adk', 'vllm']},
        'wheel_hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in WHEELS.glob('*.whl')
                         if p.name.startswith(('swegemma-', 'adk_submission-'))},
        'server_seed': RUN_SEED, 'max_model_len': 32768,
        'gpu_memory_utilization': 0.90, 'tensor_parallel_size': 4,
        'sandbox': 'subprocess', 'enable_sandbox_testing': True,
    })


def main():
    if OUT.exists():
        raise RuntimeError('Output already exists. Use a fresh Kaggle session for a new run.')
    OUT.mkdir(parents=True)
    started = time.perf_counter()
    control, candidate = BUNDLES
    experiment = {'run_id': RUN_ID, 'status': 'starting',
                  'seed': RUN_SEED, 'model': MODEL, 'scored': False}
    save('experiment_log.json', experiment)
    server = None
    try:
        install_runtime()
        import litellm
        import torch
        import yaml
        from adk_submission import VllmConfig, VllmServer, validate_directory
        from google.adk.agents.context_cache_config import ContextCacheConfig
        from google.adk.apps._configs import EventsCompactionConfig
        from swegemma.config import EvalConfig, build_submission_limits
        from swegemma.context import SwegemmaContext
        from swegemma.deduplication import resolve_task_snapshot_paths
        from swegemma.evaluate import Evaluator
        from swegemma.harness.verification import verify_task
        from swegemma.models import load_tasks
        from swegemma.results import append_task_result

        litellm.drop_params = True
        assert torch.cuda.device_count() >= 4, 'Select the competition L4x4 runtime'
        model_path = Path('/kaggle/input/models/google/gemma-4/other') / MODEL / '2'
        assert model_path.exists(), 'Attach google/gemma-4/Other/' + MODEL + '/2'
        limits, constraints = build_submission_limits()
        dirs = {}
        for arm, files in BUNDLES.items():
            directory = OUT / arm
            for name, text in files.items():
                path = directory / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            validate_directory(directory, limits=limits)
            dirs[arm] = directory
        save('bundle_hashes.json', {
            arm: {name: hashlib.sha256(text.encode()).hexdigest()
                  for name, text in files.items()} for arm, files in BUNDLES.items()
        })

        def config(arm, models):
            budget = yaml.safe_load((dirs[arm] / 'eval_config.yaml').read_text())['evaluation']
            return EvalConfig(
                tasks_path=DATA / 'tasks.jsonl', snapshots_dir=DATA / 'snapshots',
                results_dir=OUT / 'results' / arm, submission_dir=dirs[arm], models=models,
                sandbox='subprocess', wheels_dir=DATA / 'wheels',
                graph_dir=str(DATA / 'graphs'), embeddings_dir=str(DATA / 'embeddings'),
                verification_timeout_seconds=300, enable_sandbox_testing=True,
                limits=limits, generation_constraints=constraints,
                context_cache_config=ContextCacheConfig(
                    min_tokens=2048, ttl_seconds=1800, cache_intervals=10),
                events_compaction_config=EventsCompactionConfig(
                    compaction_interval=15, overlap_size=2,
                    token_threshold=14336, event_retention_size=5),
                verbose=False, **budget,
            )

        # The explicit panel was frozen before inference and excludes the previous panel.
        groups = defaultdict(list)
        for task in load_tasks(DATA / 'tasks.jsonl'):
            groups[task.repo].append(task)
        if EVAL_PANEL is None:
            panel = []
            for repo in sorted(groups):
                ranked = sorted(groups[repo], key=lambda t: hashlib.sha256(
                    (str(RUN_SEED) + t.instance_id).encode()).hexdigest())
                panel.extend(ranked[:3])
            max_valid_per_repo = 3
        else:
            data_hash = hashlib.sha256((DATA / 'tasks.jsonl').read_bytes()).hexdigest()
            assert data_hash == EVAL_PANEL['tasks_sha256'], 'Public task file changed'
            tasks_by_id = {task.instance_id: task for tasks in groups.values() for task in tasks}
            ids = EVAL_PANEL['candidate_ids']
            assert len(set(ids)) == len(ids) and not set(ids) & set(EVAL_PANEL['previous_panel'])
            panel = [tasks_by_id[task_id] for task_id in ids]
            max_valid_per_repo = EVAL_PANEL['max_valid_per_repo']
            save('panel_selection.json', EVAL_PANEL)
        save('panel.json', [t.instance_id for t in panel])

        # CPU verification first: exclude tasks where the reference fails or empty passes.
        audit_cfg = config(control, None)
        audit_cfg.results_dir = OUT / 'audit'
        audit = Evaluator(audit_cfg)
        valid = []
        valid_counts = defaultdict(int)
        for task in panel:
            if valid_counts[task.repo] >= max_valid_per_repo:
                continue
            snapshot, base, delta = resolve_task_snapshot_paths(
                DATA / 'snapshots', task.instance_id, task.repo)
            results = {}
            for label, patch in [('empty', ''), ('reference', task.patch)]:
                result = run_sync(verify_task(
                    audit.docker, audit_cfg, task, snapshot,
                    base_snapshot_path=base, patch_path=delta,
                    agent_patch=patch, start_time=time.perf_counter(),
                ))
                results[label] = bool(result.resolved)
                append_task_result(result, OUT / 'audit' / label)
            keep = bool(task.patch.strip()) and not results['empty'] and results['reference']
            audit_row = {'id': task.instance_id, **results, 'valid': keep}
            append('audit.jsonl', audit_row)
            print('Audit', json.dumps(audit_row), flush=True)
            if keep:
                valid.append(task)
                valid_counts[task.repo] += 1
        assert valid, 'No valid public tasks; inspect audit logs before inference'
        save('valid_panel.json', [t.instance_id for t in valid])

        server = VllmServer(VllmConfig(
            model=str(model_path), port=8000, host='127.0.0.1',
            tool_call_parser='gemma4', reasoning_parser='gemma4',
            max_model_len=32768, dtype='bfloat16', gpu_memory_utilization=0.90,
            enable_auto_tool_choice=True, enable_lora=False,
            scheduler_reserve_full_isl=False, tensor_parallel_size=4,
            startup_timeout=1200, extra_args=('--seed', str(RUN_SEED)),
        ))
        server.start()
        registry = server.create_model_registry(
            aliases=[MODEL], model_prefix='openai/', api_key='EMPTY')
        evaluators = {arm: Evaluator(config(arm, registry)) for arm in dirs}
        for arm, evaluator in evaluators.items():
            assert not evaluator.config.results_dir.resolve().is_relative_to(
                dirs[arm].resolve()), 'Evaluation outputs must stay outside agent configs'
        # Alternate arm order. An empty patch is a measured outcome.
        print(f'Comparing {control} and {candidate} on {len(valid)} tasks', flush=True)
        records = []
        for index, task in enumerate(valid):
            for arm in ((control, candidate) if index % 2 == 0 else (candidate, control)):
                evaluator = evaluators[arm]
                context = SwegemmaContext(
                    docker_manager=evaluator.docker, container_id='',
                    problem_statement=task.problem_statement, hints_text=task.hints_text,
                    task=task, repo=task.repo,
                    graph_dir=evaluator.config.graph_dir,
                    embeddings_dir=evaluator.config.embeddings_dir,
                    budget=evaluator.config.budget, harness=evaluator.config.harness,
                )
                result = run_sync(evaluator.evaluate_task(
                    task=task, task_index=index + 1, total_tasks=len(valid), context=context))
                result_dir = OUT / 'results' / arm
                append_task_result(result, result_dir)
                diagnostics = trace_diagnostics(
                    result_dir / 'traces' / f'trace_{task.instance_id}.json')
                row = {'id': task.instance_id, 'repo': task.repo, 'arm': arm,
                       'resolved': bool(result.resolved), 'tool_calls': result.tool_calls,
                       'patch_chars': len(result.agent_patch or ''),
                       'agent_elapsed_seconds': context.agent_elapsed_seconds,
                       'duration_seconds': result.duration_seconds,
                       'error': result.error, 'test_exit_code': result.test_exit_code,
                       **diagnostics}
                records.append(row)
                append('metrics.jsonl', row)
                print(json.dumps(row), flush=True)
        pairs = defaultdict(dict)
        for row in records:
            pairs[row['id']][row['arm']] = row['resolved']
        save('paired_summary.json', {
            'tasks': len(pairs),
            f'{control}_resolved': sum(p[control] for p in pairs.values()),
            f'{candidate}_resolved': sum(p[candidate] for p in pairs.values()),
            f'{candidate}_wins': sum(p[candidate] and not p[control] for p in pairs.values()),
            f'{candidate}_losses': sum(p[control] and not p[candidate] for p in pairs.values()),
            'mean_agent_seconds': {
                arm: sum(r['agent_elapsed_seconds'] for r in records if r['arm'] == arm)
                     / len(pairs) for arm in dirs},
            'scope': 'one engine seed; public validated subset; not an LB estimate',
        })
        experiment['status'] = 'completed'
    except Exception as error:
        experiment.update(status='failed', error=repr(error))
        raise
    finally:
        if server is not None:
            server.stop()
        experiment['elapsed_seconds'] = time.perf_counter() - started
        save('experiment_log.json', experiment)
        save('artifacts_manifest.json', {
            'files': sorted(str(p.relative_to(OUT)) for p in OUT.rglob('*')
                            if p.is_file() and 'wheel_links' not in p.parts),
        })


if __name__ == '__main__':
    main()
