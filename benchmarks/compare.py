"""Isolated, paired baselines. Mixed admission and memory qualification are separate."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def host():
    return dict(utc=datetime.now(timezone.utc).isoformat(), load=os.getloadavg(),
                cpu_pressure=Path('/proc/pressure/cpu').read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', type=Path, required=True)
    parser.add_argument('--research-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    root, probe, output = args.research_root.resolve(), args.probe.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    protected = json.loads((root / 'results/checkpoint21-manifest.json').read_text())['protected_inputs']
    for name, sha in protected.items():
        assert digest(root / name) == sha, name
    env = dict(os.environ)
    assert not any(k.startswith(('LD_', 'CPUPROFILE', 'MIMALLOC_', 'MALLOC_')) or
                   k in ('ARROW_DEFAULT_MEMORY_POOL', 'ARROW_RESEARCH_CPUPROFILE') for k in env)
    env['ARROW_DEFAULT_MEMORY_POOL'] = 'system'
    fixture = root / 'data/checkpoint1-scan.parquet'
    variants = {}
    for shape, mode in [('memory', 'project'), ('parquet', 'sum')]:
        for engine in ['quixote', 'tbb'] + (['acero'] if shape == 'memory' else []):
            variants[shape, engine] = ['taskset', '-c', '0-63', str(probe), f'--engine={engine}',
                f'--input={shape}', f'--mode={mode}', f'--path={fixture}', '--cpu=5', '--io=3', '--contexts=8']
    for name, control, cpu in [('stock', 'stock', 7), ('same-split', 'stock', 5), ('page', 'borrowed', 5)]:
        command = json.loads((root / f'results/checkpoint20-runs/main-file-0-arrow-{control}.json').read_text())['command']
        variants['parquet', name] = [arg for arg in command if not arg.startswith(('--iterations=', '--threads=', '--io-threads='))]
        variants['parquet', name] += [f'--threads={cpu}', f'--io-threads={1 if name == "stock" else 3}']
    seeds = [2026101803, 2026101804]
    manifest = dict(start=host(), probe_sha256=digest(probe), driver_sha256=digest(Path(__file__)),
        protected_inputs=protected, seeds=seeds, blocks=7, affinity='0-63',
        allocator='system (Quixote new_delete_resource; Arrow system pool)',
        note='Warm file, isolated queries, no profiler or trace. Not the full slice 2 gate: mixed/admission/tail and comparable memory remain.',
        compiler=subprocess.check_output(['g++', '--version'], text=True),
        libraries=subprocess.check_output(['ldd', str(probe)], text=True))
    (output / 'environment.json').write_text(json.dumps(manifest, indent=2) + '\n')

    def run(shape, variant, phase, series, block):
        count = 1 if phase == 'check' else 512 if shape == 'memory' else 242
        command = variants[shape, variant] + [f'--iterations={count}']
        before = host()
        p = subprocess.run(command, env=env, text=True, capture_output=True, timeout=180)
        record = dict(shape=shape, variant=variant, phase=phase, series=series, block=block,
                      command=command, before=before, after=host(), returncode=p.returncode,
                      stdout=p.stdout, stderr=p.stderr)
        (output / f'{phase}-{series}-{block}-{shape}-{variant}.json').write_text(json.dumps(record, indent=2) + '\n')
        assert p.returncode == 0 and not p.stderr, (command, p.stderr)
        result = json.loads(p.stdout)
        assert result['rows'] == 4194304 and result['iterations'] == count, result
        if variant in ('stock', 'same-split', 'page'):
            assert result['memory_pool'] == 'system' and result['aggregate_sum'] == 1609564160, result
            assert not result['trace_enabled'] and result['task_metrics'] == 'off', result
            assert result['selected_rows'] == 2097152 and result['parquet_row_groups'] == 32, result
        else:
            assert result['allocator'] == 'system' and result['result_sum'] == 1609564160, result
            assert result['result_rows'] == (2097152 if shape == 'memory' else 1), result
        print(phase, series, block, shape, variant, round(result['elapsed_s'], 3), flush=True)

    for shape, variant in variants:
        run(shape, variant, 'check', 0, 0)
    if not args.check_only:
        for series, seed in enumerate(seeds):
            rng = random.Random(seed)
            cases = list(variants)
            for block in range(7):
                rng.shuffle(cases)
                for shape, variant in cases:
                    run(shape, variant, 'main', series, block)
    for name, sha in protected.items():
        assert digest(root / name) == sha, name
    assert digest(probe) == manifest['probe_sha256'], 'probe changed during timing'
    (output / 'end.json').write_text(json.dumps(host(), indent=2) + '\n')


if __name__ == '__main__':
    main()
