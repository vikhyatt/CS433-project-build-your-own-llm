"""Package the audited 51.40% PT25 checkpoint using independently rebuilt manifests."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from scripts.experiments import digest, inventory, tree_hash
from scripts.make_submission import data_lineage


def stage_package(attempt, rebuild, output, runner, card):
    if output.exists():
        raise FileExistsError(output)
    tag = attempt.name + '-short-rl'
    model_path = attempt / 'base/chatrl_checkpoints' / tag
    meta_name = 'meta_000438.json'
    weight_name = 'model_000438.pt'
    index = json.loads((attempt / 'artifacts.json').read_text())
    for name in (meta_name, weight_name):
        path = model_path / name
        entry = index[path.relative_to(attempt).as_posix()]
        if {'sha256': digest(path), 'bytes': path.stat().st_size} != entry:
            raise ValueError(f'Original artifact hash mismatch for {name}')
    meta = json.loads((model_path / meta_name).read_text())
    ledger = meta['compute_ledger']
    if [stage['step'] for stage in ledger['stages']] != [5176, 768, 60, 438]:
        raise ValueError('Unexpected selected lineage')
    if ledger['train_flops'] > 3e18:
        raise ValueError('Selected exploration checkpoint is over budget')
    tokenizer = attempt / 'base/tokenizer'
    tokenizer_hash = tree_hash(tokenizer)
    if tokenizer_hash != tree_hash(rebuild / 'submission/policy/tokenizer'):
        raise ValueError('The fixed tokenizer differs between evaluation and the rebuilt package')

    with tempfile.TemporaryDirectory(prefix='stage-pt25-', dir=output.parent) as temporary:
        temp = Path(temporary)
        base = temp / 'base'
        shutil.copytree(tokenizer, base / 'tokenizer')
        fingerprints = {}
        for (kind, name), expected in data_lineage([meta]).items():
            relative = Path('data', name, 'manifest.json') if kind == 'pretrain' else Path('data', kind, name, 'manifest.json')
            source = rebuild / relative
            fingerprint = json.loads(source.read_text())['fingerprint']
            if fingerprint != expected:
                raise ValueError(f'Rebuilt {kind} {name} does not match the original checkpoint')
            destination = base / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            fingerprints[f'{kind}/{name}'] = fingerprint
        package = temp / 'submission'
        completed = subprocess.run([sys.executable, '-m', 'scripts.make_submission',
                                    '--model', f'{model_path}:438', '--runner', str(runner),
                                    '--data-card', str(card), '--out', str(package)],
                                   env={**os.environ, 'NANOCHAT_BASE_DIR': str(base)},
                                   capture_output=True, text=True, check=True)
        if 'WARNING' in completed.stdout + completed.stderr:
            raise ValueError(completed.stdout + completed.stderr)
        manifests = json.loads((package / 'data_manifest.json').read_text())
        packaged_card = json.loads((package / 'data_card.json').read_text())
        if manifests['problems'] or any(not s['how_used'] or s['how_used']=='<fill in>' for s in packaged_card['sources']):
            raise ValueError('Package has incomplete lineage or card notes')
        files = inventory(package)
        for name in (meta_name, weight_name):
            if files[f'policy/{name}'] != index[(model_path/name).relative_to(attempt).as_posix()]:
                raise ValueError(f'Packaged checkpoint mismatch for {name}')
        package.rename(output)
    return {'package':str(output), 'source_attempt':attempt.name, 'step':438, 'compute_ledger':ledger,
            'files':files, 'data_fingerprints':fingerprints, 'tokenizer_tree_sha256':tokenizer_hash,
            'packager_stdout':completed.stdout, 'packager_stderr':completed.stderr}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('attempt', 'rebuild', 'output', 'runner', 'card'):
        parser.add_argument('--'+name, required=True, type=lambda value: Path(value).resolve())
    args = parser.parse_args()
    print(json.dumps(stage_package(**vars(args)), indent=2))


if __name__ == '__main__':
    main()
