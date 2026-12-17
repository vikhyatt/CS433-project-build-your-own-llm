"""CPU-only submission checks; no model loading, training or generated-code execution."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CARD = ROOT / 'configs/submission/source_identity_v1.json'


def digest_stream(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
        h.update(block)
    return h.hexdigest()


def digest(path):
    with Path(path).open('rb') as stream:
        return digest_stream(stream)


def check_sources(root=ROOT, card=None):
    card = card or json.loads(CARD.read_text())
    for group in ('protected_files', 'recipe_files'):
        for name, expected in card[group].items():
            if digest(root / name) != expected:
                raise ValueError(f'{group} source mismatch: {name}')
    return {key: len(card[key]) for key in ('protected_files', 'recipe_files')}


def check_runner():
    subprocess.run(['bash', '-n', 'runs/experiment.sh'], cwd=ROOT, check=True)
    plans = {}
    with tempfile.TemporaryDirectory(prefix='cs433-runner-dry-') as directory:
        for nproc in (1, 4):
            env = dict(os.environ, DRY_RUN='1', NPROC=str(nproc),
                       NANOCHAT_BASE_DIR=directory, WANDB_RUN='dummy')
            env.pop('REPRO_SCALE', None)
            output = subprocess.check_output(['bash', 'runs/experiment.sh'], cwd=ROOT, env=env, text=True)
            commands = [line[2:] for line in output.splitlines() if line.startswith('+ ')]
            if not commands:
                raise ValueError('Runner produced no commands')
            for command in commands:
                argv = shlex.split(command)
                if '-m' in argv:
                    module = argv[argv.index('-m') + 1]
                    if not (ROOT / (module.replace('.', '/') + '.py')).is_file():
                        raise ValueError(f'Runner module missing: {module}')
                for arg in argv:
                    if arg.startswith(('--config=', '--mixture=')):
                        value = arg.split('=', 1)[1]
                        if value.startswith('configs/') and not (ROOT / value).is_file():
                            raise ValueError(f'Runner config missing: {value}')
            plans[nproc] = commands
    if plans[1] != plans[4]:
        raise ValueError('Runner behavior changed: review its NPROC contract')
    return {'commands_checked': len(plans[1]), 'supported_training_gpus': 1,
            'NPROC4_behavior': 'Same single-GPU commands; requested count is not honored.'}


def check_report():
    report = ROOT / 'experiments/report'
    sources = json.loads((report / 'figure_sources.json').read_text())
    for name, expected in sources.items():
        if digest(ROOT / name) != expected:
            raise ValueError(f'Report evidence mismatch: {name}')
    rows = list(csv.DictReader((report / 'results.csv').open()))
    for row in rows:
        score = 25 * sum(int(row[k]) / n for k, n in zip('AGPM', (200, 147, 200, 91)))
        if not math.isclose(score, float(row['score_percent']), rel_tol=0, abs_tol=1e-8):
            raise ValueError(f'Report aggregation mismatch: {row["run"]}')
    text = (report / 'main.tex').read_text()
    labels = re.findall(r'\\label\{([^}]+)\}', text)
    if len(labels) != len(set(labels)) or set(re.findall(r'\\ref\{([^}]+)\}', text)) - set(labels):
        raise ValueError('Report cross-reference error')
    keys = set(re.findall(r'@\w+\s*\{([^,]+),', (report / 'references.bib').read_text()))
    citations = {key.strip() for group in re.findall(r'\\cite\{([^}]+)\}', text) for key in group.split(',')}
    if citations - keys:
        raise ValueError('Missing bibliography entries')
    return {'endpoints': len(rows), 'evidence_hashes': len(sources), 'citations': len(citations)}


def check_archive(path, card):
    expected = card['package']
    if Path(path).stat().st_size != expected['bytes'] or digest(path) != expected['sha256']:
        raise ValueError('Downloaded archive checksum/size mismatch')
    contents = {}
    with tarfile.open(path) as archive:
        for member in archive.getmembers():
            name = PurePosixPath(member.name)
            if name.is_absolute() or '..' in name.parts or member.issym() or member.islnk():
                raise ValueError('Unsafe archive member')
            if member.isdir():
                continue
            if not member.isfile() or name.parts[0] != 'submission-v1':
                raise ValueError('Unexpected archive member')
            relative = str(PurePosixPath(*name.parts[1:]))
            if relative in contents or relative not in expected['files']:
                raise ValueError('Duplicate/unexpected payload')
            entry = expected['files'][relative]
            with archive.extractfile(member) as stream:
                actual = digest_stream(stream)
            if actual != entry['sha256'] or member.size != entry['bytes']:
                raise ValueError(f'Package payload mismatch: {relative}')
            if relative.endswith('.json') or relative == 'experiment.sh':
                contents[relative] = archive.extractfile(member).read()
            else:
                contents[relative] = None
    if set(contents) != set(expected['files']):
        raise ValueError('Missing package payload')
    if contents['experiment.sh'] != (ROOT / 'runs/experiment.sh').read_bytes():
        raise ValueError('Packaged runner differs from source')
    ledger = json.loads(contents['policy/meta_000441.json'])['compute_ledger']
    if [stage['step'] for stage in ledger['stages']] != [5176, 768, 60, 441]:
        raise ValueError('Wrong selected lineage')
    if not math.isclose(sum(stage['flops'] for stage in ledger['stages']), ledger['train_flops'], rel_tol=0, abs_tol=512):
        raise ValueError('Ledger stage sum mismatch')
    if ledger['train_flops'] != card['selected']['train_flops'] or ledger['train_flops'] > 3e18:
        raise ValueError('Unexpected or over-budget lineage')
    manifest = json.loads(contents['data_manifest.json'])
    data_card = json.loads(contents['data_card.json'])
    if manifest['problems'] or not data_card.get('notes') or data_card['data_flops'] != 0:
        raise ValueError('Package manifest/card incomplete')
    fingerprints = {(item['kind'], item['name']): item['fingerprint'] for item in manifest['sources']}
    observed = {(kind, name): value for stage in ledger['stages']
                for kind, entries in stage['data'].items() for name, value in entries.items()}
    if fingerprints != observed:
        raise ValueError('Lineage/source fingerprints do not match')
    if any(not item.get('how_used', '').strip() for item in data_card['sources']):
        raise ValueError('Source explanation missing')
    return {'payload_files': len(contents), 'source_fingerprints': len(fingerprints),
            'selected_step': 441, 'total_flops': ledger['train_flops'],
            'budget_percent': 100 * ledger['train_flops'] / 3e18,
            'limit': 'Integrity and recorded evidence check; no new inference.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    card = json.loads(CARD.read_text())
    result = {'sources': check_sources(card=card), 'runner': check_runner(), 'report': check_report()}
    if args.archive:
        result['package'] = check_archive(args.archive, card)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
