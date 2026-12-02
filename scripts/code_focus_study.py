"""Admission and recipe pinning for three independent code-focused treatments.

No model, optimizer, training loader, catalog, evaluation or source text changes.
"""
import argparse
import copy
import json
import math
from pathlib import Path

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify
from scripts.pretrain_data_study import rows_from_lengths, final_audit

CONTROL = '20261201-vagrawal-webmathcode-01-data-a02'
PREP = '20261202-vagrawal-codefocus-01-prep-a01'
TOK = 'a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db'
ALLOCATION = 'configs/allocations/20261202-codefocus-v1.json'
SHARES = 'configs/sft/20261202-python-focus-v1.json'


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def check_identity(base):
    if tree_hash(base / 'tokenizer') != TOK:
        raise ValueError('Fixed tokenizer differs')
    reference = ROOT / 'experiments/records' / CONTROL / 'base/data'
    for name in ['fineweb', 'finemath', 'codeparrot']:
        expected = json.loads((reference / name / 'manifest.json').read_text())
        actual = json.loads((base / 'data' / name / 'manifest.json').read_text())
        if actual != expected:
            raise ValueError('Pretraining source identity differs: ' + name)
    reference = ROOT / 'experiments/records/20261201-vagrawal-sftscale-384-sft-a02/base/data/sft'
    for name in json.loads((ROOT / SHARES).read_text()):
        if json.loads((base / 'data/sft' / name / 'manifest.json').read_text()) != json.loads((reference / name / 'manifest.json').read_text()):
            raise ValueError('SFT document pool changed: ' + name)


def capacity(output):
    from nanochat.common import get_base_dir
    from nanochat.dataloader import _source_batches
    from nanochat.tokenizer import get_tokenizer
    base = Path(get_base_dir())
    check_identity(base)
    manifest = json.loads((base / 'data/codeparrot/manifest.json').read_text())
    if len(manifest['inputs']) != 10:
        raise ValueError('Require all ten standard catalog CodeParrot files')
    tokenizer = get_tokenizer()
    counters = {}
    first_repeat_row = None
    rows = 0
    allocation = json.loads((ROOT / ALLOCATION).read_text())
    parent = json.loads((ROOT / 'experiments/records' / CONTROL / 'base/base_checkpoints' / CONTROL / 'meta_005176.json').read_text())
    for source in ['fineweb', 'finemath']:
        needed = allocation['pretraining_steps'] * 512 * 1024 * allocation['source_weights'][source] / 7
        if parent['dataloader_state_dict']['sources'][source]['epoch'] != 1 or parent['source_tokens_consumed'][source] + 1024 < needed:
            raise ValueError('Missing demonstrated unique-data capacity for ' + source)
    target = math.ceil(allocation['pretraining_steps'] * 512 * 1024 * 2 / 7)
    required = target + 524288  # full global batch of loader/prefetch headroom
    def lengths():
        nonlocal first_repeat_row
        for texts, state in _source_batches('codeparrot', 'train', None, 128):
            epoch = state['epoch']
            if epoch > 2:
                raise ValueError('Code target requires more than two catalog passes; stop before training')
            if epoch == 2 and first_repeat_row is None:
                first_repeat_row = rows
            ids = tokenizer.encode(texts, prepend=tokenizer.get_bos_token_id(), num_threads=4)
            c = counters.setdefault(str(epoch), dict(documents=0, encoded_tokens=0))
            c['documents'] += len(ids)
            c['encoded_tokens'] += sum(map(len, ids))
            yield [len(x) for x in ids]
    stream = rows_from_lengths(lengths())
    while rows * 1024 < required:
        next(stream)
        rows += 1
        if rows % 100000 == 0:
            print('Code capacity rows:', rows, 'epochs:', counters, flush=True)
    # At wrap, the source iterator must have read the full unique train pool.
    if first_repeat_row is not None and counters['1']['documents'] != manifest['counts']['train']:
        raise ValueError('Repeated before complete catalog train traversal')
    write(output, dict(source_fingerprint=manifest['fingerprint'], tokenizer_sha256=TOK,
                       catalog_files=10, unique_train_documents=manifest['counts']['train'],
                       source_epochs_read=counters, first_repeat_started_after_output_rows=first_repeat_row,
                       target_training_positions=target, verified_packed_positions=rows * 1024,
                       maximum_allowed_code_epochs=2,
                       limits='Length-only admission reproduces best-fit/crop decisions; reader enters next epoch with a buffered tail, so first-repeat row is not an exact corpus token boundary. No model training or quality result.'))


def pin_recipe(archive, kind, out):
    archive = Path(archive)
    verify(archive)
    run = json.loads((archive / 'run.json').read_text())
    if run['id'] != PREP or run['status'] != 'executed':
        raise ValueError('Require successful sealed preparation')
    if run['recipe'] != load_recipe(ROOT / 'configs/experiments/20261202-vagrawal-codefocus-01-prep.json'):
        raise ValueError('Preparation recipe differs')
    for name, expected in json.loads((archive / 'source_hashes.json').read_text()).items():
        if name.endswith('.py') or name == 'uv.lock' or name.startswith('data/val/'):
            if digest(ROOT / name) != expected:
                raise ValueError('Executable/suite drift since preparation: ' + name)
    template = 'codefocus-01' if kind == 'pretrain' else 'python-' + kind[3:]
    recipe = copy.deepcopy(load_recipe(ROOT / f'configs/experiments/20261202-vagrawal-{template}-template.json'))
    proof = 'code_capacity.json' if kind == 'pretrain' else 'sft_allocation.json'
    if kind != 'pretrain':
        allocation = json.loads((archive / 'metrics' / proof).read_text())
        if kind[3:] not in allocation['packing']:
            raise ValueError('Missing SFT horizon audit')
        for stage in recipe['stages']:
            stage['args'] = [arg.replace('--mixture=RESOLVED', '--mixture=' + allocation['mixture']) for arg in stage['args']]
    path = archive / 'metrics' / proof
    recipe['inputs'].append(dict(source=str(path), destination='audit/' + proof,
                                 sha256=tree_hash(path), producer_run=PREP, uri=archive.as_uri()))
    write(out, recipe)


def admission(run_dir, kind):
    run = Path(run_dir)
    base = run / 'base'
    recipe = json.loads((run / 'recipe.json').read_text())
    if kind == 'pretrain':
        # Includes the original four-source SFT pool, intentionally not new SFT.
        if tree_hash(base / 'tokenizer') != TOK:
            raise ValueError('Tokenizer differs')
        control = load_recipe(ROOT / 'experiments/records' / CONTROL / 'recipe.json')
        for name in ['pretrain', 'sft', 'evaluate']:
            current = next(s for s in recipe['stages'] if s['name'] == name)
            prior = next(s for s in control['stages'] if s['name'] == name)
            normalize = lambda args: [a for a in args if not a.startswith('--mixture=')] if name == 'pretrain' else args
            if normalize(current['args']) != normalize(prior['args']):
                raise ValueError('Unexpected command change versus control: ' + name)
        allocation = json.loads((ROOT / ALLOCATION).read_text())
        mixture = json.loads((ROOT / allocation['mixture']).read_text())['sources']
        if mixture != allocation['source_weights']:
            raise ValueError('Mixture/allocation mismatch')
        proof = json.loads((base / 'audit/code_capacity.json').read_text())
        if proof['verified_packed_positions'] < math.ceil(5176 * 512 * 1024 * 2 / 7) + 524288:
            raise ValueError('Insufficient code capacity')
        for source in ['fineweb','finemath','codeparrot','sft/gsm8k','sft/mbpp','sft/tinygsm','sft/smoltalk']:
            reference = ROOT / 'experiments/records' / CONTROL / 'base/data' / source / 'manifest.json'
            if json.loads((base / 'data' / source / 'manifest.json').read_text()) != json.loads(reference.read_text()):
                raise ValueError('Source changed: ' + source)
        if proof['source_fingerprint'] != json.loads((base / 'data/codeparrot/manifest.json').read_text())['fingerprint']:
            raise ValueError('Code proof fingerprint differs')
    else:
        from scripts.sft_scale_study import SOURCES
        if tree_hash(base / 'tokenizer') != TOK:
            raise ValueError('Tokenizer differs')
        for source in SOURCES:
            reference = ROOT / 'experiments/records/20261201-vagrawal-sftscale-384-sft-a02/base/data/sft' / source / 'manifest.json'
            if json.loads((base / 'data/sft' / source / 'manifest.json').read_text()) != json.loads(reference.read_text()):
                raise ValueError('SFT source pool changed')
        proof = json.loads((base / 'audit/sft_allocation.json').read_text())
        if proof['desired_occupied_position_shares'] != json.loads((ROOT / SHARES).read_text()):
            raise ValueError('Wrong allocation targets')
        for report in proof['packing'].values():
            for source, target in proof['desired_occupied_position_shares'].items():
                if abs(report['occupied_position_shares'][source] - target) > max(.0005, .05 * target):
                    raise ValueError('Realized allocation outside declared admission tolerance')
        stage = next(s for s in recipe['stages'] if s['name'] == 'sft')
        prior = next(s for s in load_recipe(ROOT / 'experiments/records' / recipe['control'] / 'recipe.json')['stages'] if s['name'] == 'sft')
        norm = lambda args: [a for a in args if not a.startswith('--mixture=')]
        if norm(stage['args']) != norm(prior['args']) or '--mixture=' + proof['mixture'] not in stage['args']:
            raise ValueError('Only SFT mixture may change versus matched-horizon control')
    write(run / 'metrics/input_admission.json', dict(kind=kind, status='passed', limits='Pretraining/SFT factor separation and source identity, not quality verification'))


def check_pretrain(run_dir):
    final_audit(run_dir, ROOT / ALLOCATION)
    run = Path(run_dir)
    meta = json.loads((run / 'base/base_checkpoints' / run.name / 'meta_005176.json').read_text())
    epochs = {n: s['epoch'] for n, s in meta['dataloader_state_dict']['sources'].items()}
    if epochs['fineweb'] != 1 or epochs['finemath'] != 1 or epochs['codeparrot'] > 2:
        raise ValueError('Unexpected source repetition')
    write(run / 'metrics/source_epoch_audit.json', dict(last_reader_epochs=epochs, limits='Reader state includes prefetch; source compute comes from consumed counters'))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    q = sub.add_parser('capacity'); q.add_argument('--output', required=True)
    q = sub.add_parser('recipe'); q.add_argument('--archive', required=True); q.add_argument('--kind', choices=['pretrain','sft384','sft768'], required=True); q.add_argument('--out', required=True)
    q = sub.add_parser('admission'); q.add_argument('--run-dir', required=True); q.add_argument('--kind', choices=['pretrain','sft384','sft768'], required=True)
    q = sub.add_parser('check-pretrain'); q.add_argument('--run-dir', required=True)
    a = p.parse_args()
    if a.command == 'capacity': capacity(a.output)
    elif a.command == 'recipe': pin_recipe(a.archive, a.kind, a.out)
    elif a.command == 'admission': admission(a.run_dir, a.kind)
    else: check_pretrain(a.run_dir)


if __name__ == '__main__':
    main()
