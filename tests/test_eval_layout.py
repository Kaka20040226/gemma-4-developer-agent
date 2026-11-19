"""Regression: runtime .log files must not contaminate the agent submission."""

import ast
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import yaml


class EvaluationLayoutTests(unittest.TestCase):
    def test_actual_config_keeps_logs_outside_submission(self):
        source = Path(__file__).resolve().parents[1] / 'src/paired_eval.py'
        tree = ast.parse(source.read_text())
        config = next(node for node in ast.walk(tree)
                      if isinstance(node, ast.FunctionDef) and node.name == 'config')
        module = ast.Module(body=[config], type_ignores=[])
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            directory = output / 'v2'
            directory.mkdir()
            (directory / 'eval_config.yaml').write_text('evaluation: {}\n')
            namespace = dict(
                yaml=yaml, OUT=output, DATA=output, dirs={'v2': directory},
                EvalConfig=SimpleNamespace, ContextCacheConfig=SimpleNamespace,
                EventsCompactionConfig=SimpleNamespace, limits=None, constraints=None,
            )
            exec(compile(module, str(source), 'exec'), namespace)
            configuration = namespace['config']('v2', None)
            log = configuration.results_dir / 'logs/task.log'
            log.parent.mkdir(parents=True)
            log.write_text('runtime log')
            self.assertFalse(log.is_relative_to(configuration.submission_dir))
            self.assertEqual(list(directory.glob('**/*.log')), [])


if __name__ == '__main__':
    unittest.main()
