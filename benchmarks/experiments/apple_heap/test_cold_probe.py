"""Exercise fresh-input allocation capture through the actual native observer."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from accounting import analyze

PROBE, FIXTURE, WORK = map(Path, sys.argv[1:4])
del sys.argv[1:4]


class ColdProbe(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=WORK)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.prefix = self.root / 'heap'
        self.copy = self.root / 'input.parquet'

    def run_probe(self, *args):
        return subprocess.run(
            [str(PROBE), '--engine=quixote', '--input=parquet',
             f'--path={FIXTURE}', '--mode=sum', '--iterations=1', '--clients=1',
             '--cpu=1', '--io=1', '--contexts=1', '--query-mib=512', *args],
            env=os.environ | {'QUIXOTE_HEAP_PREFIX': str(self.prefix)},
            capture_output=True, text=True, timeout=60)

    def check_result(self, result, cache):
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value['input_cache'], cache)
        self.assertEqual(value['result_rows'], 1)
        self.assertEqual(value['result_sum'], 1609564160)
        self.assertEqual(value['result_nulls'], 0)
        self.assertEqual(value['working_bytes'], 0)
        capture = analyze(self.prefix)
        self.assertGreater(capture['event_count'], 0)
        self.assertLessEqual(capture['peak_bytes_lower'], capture['peak_bytes_upper'])
        return value

    def test_warm(self):
        self.check_result(self.run_probe(), 'warm')

    def test_fresh_copy(self):
        value = self.check_result(
            self.run_probe(f'--cold-copy={self.copy}'), 'fresh-uncached-copy')
        self.assertGreaterEqual(value['storage_read_bytes'], 64 * 1024 * 1024)
        self.assertFalse(self.copy.exists())

    def test_existing_destination(self):
        self.copy.write_bytes(b'preserve existing input\n')
        result = self.run_probe(f'--cold-copy={self.copy}')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('open', result.stderr)
        self.assertEqual(self.copy.read_bytes(), b'preserve existing input\n')
        self.assertFalse(self.prefix.with_suffix('.events').exists())

    def test_reject_repeated_cold_queries(self):
        result = self.run_probe(f'--cold-copy={self.copy}', '--iterations=2')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('cold-copy requires', result.stderr)
        self.assertFalse(self.copy.exists())

    def test_reject_empty_destination(self):
        result = self.run_probe('--cold-copy=')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('cold-copy requires', result.stderr)
        self.assertFalse(self.prefix.with_suffix('.events').exists())


if __name__ == '__main__':
    unittest.main()
