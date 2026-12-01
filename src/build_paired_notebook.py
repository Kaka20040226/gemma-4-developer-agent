"""Embed the current private bundles and evaluator in an importable Kaggle notebook."""

import ast
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--v4', action='store_true', help='Build the v3/v4 comparison on the frozen November 11 panel')
parser.add_argument('--v5', action='store_true', help='Build the v4/v5 output-cap comparison on the November 14 panel')
parser.add_argument('--v6', action='store_true', help='Build the v4/v6 tool-call comparison on the November 14 panel')
parser.add_argument('--v7', action='store_true', help='Build the v6/v7 timeout comparison on the November 20 panel')
parser.add_argument('--v8', action='store_true', help='Build the v6/v8 runtime regression on the inspected November 20 panel')
parser.add_argument('--v9', action='store_true', help='Build the v8/v9 issue-pinning comparison on a fresh December 1 panel')
parser.add_argument('--v10', action='store_true', help='Build the v8/v10 command-only comparison on a separate December 1 panel')
args = parser.parse_args()
if sum((args.v4, args.v5, args.v6, args.v7, args.v8, args.v9, args.v10)) > 1:
    parser.error('Choose one comparison')
if args.v10:
    control, candidate, date = 'v8', 'v10', '20261201'
elif args.v9:
    control, candidate, date = 'v8', 'v9', '20261201'
elif args.v8:
    control, candidate, date = 'v6', 'v8', '20261121'
elif args.v7:
    control, candidate, date = 'v6', 'v7', '20261120'
elif args.v6:
    control, candidate, date = 'v4', 'v6', '20261117'
elif args.v5:
    control, candidate, date = 'v4', 'v5', '20261114'
elif args.v4:
    control, candidate, date = 'v3', 'v4', '20261111'
else:
    control, candidate, date = 'v2', 'v3', '20261110'
run_id = f'{candidate}-paired-{date}'
panel_file = ('v7_panel_20261120.json' if args.v8 else
              'v5_panel_20261114.json' if args.v6 else f'{candidate}_panel_{date}.json')
panel = None if candidate == 'v3' else json.loads((ROOT / 'experiments' / panel_file).read_text())
bundles = {}
for arm in (control, candidate):
    directory = ROOT / 'agent' / ('baseline_' + arm)
    bundles[arm] = {str(p.relative_to(directory)): p.read_text()
                    for p in sorted(directory.rglob('*')) if p.is_file()}

source = (
    f'BUNDLES = {bundles!r}\nRUN_ID = {run_id!r}\nEVAL_PANEL = {panel!r}\n\n'
    + (ROOT / 'src/paired_eval.py').read_text()
)
ast.parse(source)
notebook = {
    'nbformat': 4, 'nbformat_minor': 5,
    'metadata': {'kernelspec': {'name': 'python3', 'display_name': 'Python 3',
                              'language': 'python'}},
    'cells': [
        {'cell_type': 'markdown', 'id': 'instructions', 'metadata': {}, 'source': [
            f'# {control} / {candidate} paired development evaluation\n',
            'Keep this notebook private. Check live GPU quota before running.\n',
            'Fork the official Getting Started notebook first, retaining its competition '
            'BYOD container image, then import this notebook into that fork.\n',
            'Attach competition `gemma-4-developer-agent`, dataset '
            '`metric/gemma-4-developer-agent-wheelhouse`, and model '
            '`google/gemma-4/Other/gemma-4-31b-it-qat-w4a16-ct/2`.\n',
            'Select the competition L4x4 runtime with Internet off. Run in a fresh session.\n',
            'The notebook audits public tasks with the reference and empty patches, '
            'then evaluates both agents on the eligible tasks.\n',
            f'Inspect `{candidate}_paired_eval/experiment_log.json`, `paired_summary.json`, '
            '`metrics.jsonl`, and traces. It creates no competition submission.\n',
            'API reference: [official Getting Started]('
            'https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent).\n',
        ]},
        {'cell_type': 'code', 'id': 'paired-evaluation', 'metadata': {},
         'execution_count': None, 'outputs': [], 'source': source.splitlines(keepends=True)},
    ],
}
destination = ROOT / f'notebooks/baseline_{candidate}_paired_eval.ipynb'
destination.parent.mkdir(exist_ok=True)
destination.write_text(json.dumps(notebook, ensure_ascii=False, indent=1))
print(destination)
