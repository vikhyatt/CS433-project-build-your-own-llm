"""Recorded selection, admission and recipe pinning for the four SFT follow-ups.

Only catalog selection and orchestration live here. Training, rendering, packing,
optimizers, evaluation and compute accounting remain the original implementations.
"""
import argparse
import copy
from functools import lru_cache
import json
import math
from pathlib import Path
import re

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify
from scripts.sft_scale_study import SOURCES, TOK_HASH, audit_packing, epoch_weight

SPEC = ROOT / 'configs/studies/20261202-sft-quality-v2.json'
CONTROL = '20261201-vagrawal-sftscale-768-sft-a02'
PARENT = '20261201-vagrawal-webmathcode-01-data-a02'
CODE_PARENT = '20261202-vagrawal-codefocus-01-data-a01'
PREP = '20261202-vagrawal-sftquality-02-prep-a01'
STEP_FLOPS = 405721225101312


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def fits_context(document, tokenizer):
    """Select an entire conversation; never shorten or otherwise mutate it."""
    if document['messages'][-1]['role'] != 'assistant':
        return False
    ids, mask = tokenizer.render_conversation(document, max_tokens=1026)
    return len(ids) <= 1025 and any(mask[1:])


@lru_cache(maxsize=1)
def fixed_tokenizer():
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    if tree_hash(Path(get_base_dir()) / 'tokenizer') != TOK_HASH:
        raise ValueError('Selection requires the fixed four-shard tokenizer')
    return get_tokenizer()


def complete_conversation(document, record):
    """Standard pipeline filter hook, identical for chat and code selections."""
    return fits_context(document, fixed_tokenizer())


def profile(output):
    from nanochat.common import get_base_dir
    from scripts.sft_forensics import read_conversations
    base = Path(get_base_dir())
    tok = fixed_tokenizer()
    reference = read(base / 'reference/sft_allocation.json')
    expected_mixture = next(s for s in load_recipe(ROOT / 'experiments/records' / CONTROL / 'recipe.json')['stages'] if s['name'] == 'sft')['args']
    if '--mixture=' + reference['mixture'] not in expected_mixture:
        raise ValueError('Allocation proof differs from measured control')
    lengths, profiles = {}, {}
    for name in [*SOURCES, 'smoltalk_complete', 'magicoder_complete']:
        manifest = read(base / 'data/sft' / name / 'manifest.json')
        lengths[name] = []
        zero = long = 0
        for row in read_conversations(base / 'data/sft' / name / 'train.jsonl'):
            doc = row if 'messages' in row else dict(messages=[dict(role='user', content=row['question']), dict(role='assistant', content=row['answer'])])
            ids, mask = tok.render_conversation(doc, max_tokens=1026)
            long += len(ids) > 1025
            zero += not any(mask[1:1025])
            lengths[name].append(min(len(ids), 1025))
            if name.endswith('_complete') and not fits_context(doc, tok):
                raise ValueError('Selected conversation is not complete: ' + name)
        if len(lengths[name]) != manifest['counts']['train']:
            raise ValueError('Manifest/document count mismatch')
        if name.endswith('_complete'):
            spec = read(ROOT / read(SPEC)['data_config'])['sft'][name]
            if manifest['spec'] != spec or len(lengths[name]) != spec['max_docs']:
                raise ValueError('Insufficient eligible pool or wrong selection: ' + name)
        else:
            expected = read(ROOT / 'experiments/records/20261201-vagrawal-sftscale-02-prep-a01/base/data/sft' / name / 'manifest.json')
            if manifest != expected:
                raise ValueError('Unchanged SFT pool drift: ' + name)
        profiles[name] = dict(train_documents=len(lengths[name]), fingerprint=manifest['fingerprint'],
                              clipped_documents=long, zero_target_documents=zero,
                              retained_tokens=sum(lengths[name]))
        print('Source profile:', name, profiles[name], flush=True)
    reports = {}
    original_weights = dict(part.split(':') for part in reference['mixture'].split(','))
    for kind, design in read(SPEC)['designs'].items():
        changed = design.get('selected_source')
        shares = {s + '_complete' if s == changed else s: v for s, v in SOURCES.items()}
        weights = dict(original_weights)
        if changed:
            weights[changed + '_complete'] = f'{epoch_weight(lengths[changed + "_complete"], reference["nominal_tokens"][changed])[0]:.12f}'
            del weights[changed]
        if kind == 'scale90':
            positions = design['sft_steps'] * 512 * 1024 * 1.2
            weights = {s: f'{epoch_weight(lengths[s], positions * share)[0]:.12f}' for s, share in shares.items()}
        # Preserve source ordering as well as every unchanged source's epoch weight.
        mixture = ','.join(f'{s}:{weights[s]}' for s in shares)
        if kind == 'codeparent' and mixture != reference['mixture']:
            raise ValueError('Cached-parent treatment must use exact original SFT stream')
        packing = audit_packing(mixture, tok, horizons=(design['sft_steps'],), source_shares=shares)
        realized = packing[str(design['sft_steps'])]['occupied_position_shares']
        for source, target in shares.items():
            if abs(realized[source] - target) > max(.0005, .05 * target):
                raise ValueError('Source allocation outside declared tolerance: ' + source)
        reports[kind] = dict(mixture=mixture, desired_shares=shares, packing=packing)
    write(output, dict(profiles=profiles, designs=reports, tokenizer_sha256=TOK_HASH,
                       selection_code_sha256=digest(Path(__file__)),
                       limits='CPU replay, not training quality. Selected pools are refilled from identical raw catalog caches; selection changes source holdouts and shuffled stream. Long SFT uses a larger finite epoch pool and a new native LR horizon.'))


def capacity(output):
    """Check the scaled web prefix exactly; reuse sealed larger math/code proofs."""
    from nanochat.common import get_base_dir
    from nanochat.dataloader import _source_batches
    from scripts.pretrain_data_study import rows_from_lengths
    base = Path(get_base_dir())
    tok = fixed_tokenizer()
    steps = read(SPEC)['designs']['scale90']['pretrain_steps']
    targets = {s: math.ceil(steps * 512 * 1024 * w / 7) for s, w in {'fineweb': 4, 'finemath': 2, 'codeparrot': 1}.items()}
    control_sources = ROOT / 'experiments/records' / PARENT / 'base/data'
    for source in targets:
        if read(base / 'data' / source / 'manifest.json') != read(control_sources / source / 'manifest.json'):
            raise ValueError('Pretraining pool differs: ' + source)
    proofs = {}
    for source, run_id, n in [('finemath', '20261201-vagrawal-webmath-01-data-a02', 5040), ('codeparrot', CODE_PARENT, 5176)]:
        folder = ROOT / 'experiments/records' / run_id
        for name in ['scripts/base_train.py', 'nanochat/dataloader.py', 'nanochat/compute_mixture.py']:
            if read(folder / 'source_hashes.json')[name] != digest(ROOT / name):
                raise ValueError('Capacity proof loader drift')
        meta = read(folder / 'base/base_checkpoints' / run_id / f'meta_{n:06d}.json')
        epoch = meta['dataloader_state_dict']['sources'][source]['epoch']
        if meta['source_tokens_consumed'][source] < targets[source] + 524288 or epoch > (2 if source == 'codeparrot' else 1):
            raise ValueError('Insufficient prior prefix capacity: ' + source)
        proofs[source] = dict(run_id=run_id, verified_positions=meta['source_tokens_consumed'][source], reader_epoch=epoch)
    encoded = documents = 0
    def lengths():
        nonlocal encoded, documents
        for texts, state in _source_batches('fineweb', 'train', None, 128):
            if state['epoch'] != 1:
                raise ValueError('Original FineWeb lacks first-pass capacity; stop, do not substitute')
            rows = tok.encode(texts, prepend=tok.get_bos_token_id(), num_threads=4)
            documents += len(rows)
            encoded += sum(map(len, rows))
            yield [len(row) for row in rows]
    stream = rows_from_lengths(lengths())
    required = math.ceil((targets['fineweb'] + 524288) / 1024)
    for index in range(required):
        next(stream)
        if (index + 1) % 250000 == 0:
            print('FineWeb first-pass admission rows:', index + 1, flush=True)
    proofs['fineweb'] = dict(verified_positions=required * 1024, reader_epoch=1, encoded_tokens=encoded, documents_encoded=documents)
    write(output, dict(target_positions=targets, proofs=proofs, tokenizer_sha256=TOK_HASH,
                       limits='Length-packing admission includes one global batch headroom; reader prefetch differs from consumed counters. No policy updates.'))


def artifact(archive, relative, destination=None):
    path = Path(archive) / relative
    return dict(source=str(path), destination=destination or relative.removeprefix('base/'),
                sha256=tree_hash(path), producer_run=Path(archive).name, uri=Path(archive).as_uri())


def build_recipe(kind, proof=None, archive=None):
    """Build from immutable measured control commands, overriding declared fields only."""
    spec = read(SPEC)['designs'][kind]
    recipe = copy.deepcopy(load_recipe(ROOT / 'experiments/records' / CONTROL / 'recipe.json'))
    recipe.update(track=spec['track'], control=CONTROL, hypothesis=spec['hypothesis'], changes=spec['changes'],
                  selection_rule=f'Predeclared final SFT step {spec["sft_steps"]}; full official638 evaluation, one GPU/batch256. Retain all checkpoints. Independent scientific review pending.', inputs=[])
    parent = CODE_PARENT if kind == 'codeparent' else PARENT
    parent_step = spec.get('pretrain_steps', 5176)
    mixture = proof['designs'][kind]['mixture'] if proof else 'RESOLVED'
    plan = 'configs/plans/20261202-scale90-v1.json' if kind == 'scale90' else 'configs/plans/20261201-sftscale-768.json'
    stages = [s for s in recipe['stages'] if s['name'] != 'execution-audit']
    for stage in stages:
        if stage['name'] in ('budget', 'budget-detail'):
            stage['args'] = ['--plan=' + plan]
        if stage['name'] == 'sft':
            overrides = {'mixture': mixture, 'model-tag': '{run_id}' if kind == 'scale90' else parent,
                         'model-step': str(parent_step), 'num-iterations': str(spec['sft_steps'])}
            stage['args'] = ['--' + a[2:].split('=', 1)[0] + '=' + overrides.get(a[2:].split('=', 1)[0], a.split('=', 1)[1]) for a in stage['args']]
    if kind == 'scale90':
        original = load_recipe(ROOT / 'experiments/records' / PARENT / 'recipe.json')
        pretrain = copy.deepcopy(next(s for s in original['stages'] if s['name'] == 'pretrain'))
        pretrain['args'] = ['--num-iterations=' + str(parent_step) if a.startswith('--num-iterations=') else a for a in pretrain['args']]
        stages.insert(next(i for i, s in enumerate(stages) if s['name'] == 'sft'), pretrain)
        stages.insert(next(i for i, s in enumerate(stages) if s['name'] == 'sft'), dict(name='source-allocation', module='scripts.check_source_allocation', distributed=False, args=['--run-dir={run_dir}', '--allocation=' + plan, '--output={run_dir}/metrics/source_allocation.json']))
        stages.insert(0, dict(name='pretraining-capacity', module='scripts.sft_quality_study', distributed=False, args=['capacity', '--output={run_dir}/metrics/pretrain_capacity.json']))
    stages.insert(0, dict(name='input-admission', module='scripts.sft_quality_study', distributed=False, args=['admission', '--run-dir={run_dir}', '--kind=' + kind]))
    stages.append(dict(name='execution-audit', module='scripts.sft_quality_study', distributed=False, args=['audit', '--run-dir={run_dir}', '--kind=' + kind]))
    recipe['stages'] = stages
    if archive:
        archive = Path(archive)
        recipe['inputs'] = [artifact(archive, 'base/tokenizer')]
        changed = spec.get('selected_source')
        for source in SOURCES:
            name = source + '_complete' if source == changed else source
            recipe['inputs'].append(artifact(archive, 'base/data/sft/' + name))
        for source in ['fineweb', 'finemath', 'codeparrot']:
            recipe['inputs'].append(artifact(archive, 'base/data/' + source))
        for name in ['sft_allocation.json']:
            recipe['inputs'].append(artifact(archive, 'metrics/' + name, 'audit/' + name))
        if kind != 'scale90':
            from_archive = archive.parent / parent
            index = read(ROOT / 'experiments/records' / parent / 'artifacts.json')
            for filename in ['model_005176.pt', 'meta_005176.json', 'optim_005176_rank0.pt']:
                relative = f'base/base_checkpoints/{parent}/{filename}'
                item = artifact(from_archive, relative)
                if digest(from_archive / relative) != index[relative]['sha256']:
                    raise ValueError('Parent artifact differs from sealed producer: ' + relative)
                recipe['inputs'].append(item)
    return recipe


def pin_recipe(archive, kind, output, prep_id=PREP):
    archive = Path(archive)
    verify(archive)
    run = read(archive / 'run.json')
    if run['id'] != prep_id or run['status'] != 'executed' or run['recipe'] != load_recipe(ROOT / 'configs/experiments/20261202-vagrawal-sftquality-02-prep.json'):
        raise ValueError('Require successful exact preparation')
    for name, sha in read(archive / 'source_hashes.json').items():
        if name.endswith('.py') or name == 'uv.lock' or name.startswith('data/val/'):
            if digest(ROOT / name) != sha:
                raise ValueError('Executable/suite drift since preparation: ' + name)
    recipe = build_recipe(kind, read(archive / 'metrics/sft_allocation.json'), archive)
    write(output, recipe)
    load_recipe(output)


def admission(run_dir, kind):
    run = Path(run_dir)
    base = run / 'base'
    proof = read(base / 'audit/sft_allocation.json')
    recipe = read(run / 'recipe.json')
    expected = build_recipe(kind, proof)
    if recipe['stages'] != expected['stages']:
        raise ValueError('Expanded design differs from predeclared controlled commands')
    if tree_hash(base / 'tokenizer') != TOK_HASH or proof['tokenizer_sha256'] != TOK_HASH:
        raise ValueError('Tokenizer mismatch')
    design = read(SPEC)['designs'][kind]
    for source in SOURCES:
        name = source + '_complete' if source == design.get('selected_source') else source
        if read(base / 'data/sft' / name / 'manifest.json')['fingerprint'] != proof['profiles'][name]['fingerprint']:
            raise ValueError('SFT admission fingerprint mismatch: ' + name)
    for source in ['fineweb', 'finemath', 'codeparrot']:
        if read(base / 'data' / source / 'manifest.json') != read(ROOT / 'experiments/records' / PARENT / 'base/data' / source / 'manifest.json'):
            raise ValueError('Parent data identity differs: ' + source)
    write(run / 'metrics/input_admission.json', dict(kind=kind, status='passed',
            sft_steps=design['sft_steps'], source_packing=proof['designs'][kind]['packing']))


def audit(run_dir, kind):
    from nanochat.compute import ledger_from_meta
    run = Path(run_dir)
    design = read(SPEC)['designs'][kind]
    n = design['sft_steps']
    parent = run.name if kind == 'scale90' else CODE_PARENT if kind == 'codeparent' else PARENT
    pstep = design.get('pretrain_steps', 5176)
    prior = read(run / 'base/base_checkpoints' / parent / f'meta_{pstep:06d}.json')
    meta_path = run / 'base/chatsft_checkpoints' / run.name / f'meta_{n:06d}.json'
    meta = read(meta_path)
    before, after = ledger_from_meta(prior), ledger_from_meta(meta)
    expected = (pstep + n) * STEP_FLOPS
    if before['train_flops'] != pstep * STEP_FLOPS or not math.isclose(after['train_flops'], expected, rel_tol=1e-12):
        raise ValueError('Cumulative compute mismatch')
    if after['stages'][:-1] != before['stages'] or after['stages'][-1]['parent'] != f'base:{parent}:{pstep}':
        raise ValueError('Incorrect parent lineage')
    if meta['step'] != n or meta['batch_size'] != 512 or meta['max_seq_len'] != 1024 or meta['device_batch_size'] != 32:
        raise ValueError('Actual horizon/batch/context differs')
    expected_geometry = dict(sequence_len=1024, vocab_size=32768, n_layer=12, n_head=6, n_kv_head=6, n_embd=768, window_pattern='L')
    if meta['model_config'] != expected_geometry or prior['model_config'] != expected_geometry:
        raise ValueError('Architecture drift')
    proof = read(run / 'base/audit/sft_allocation.json')['designs'][kind]
    if meta['user_config']['mixture'] != proof['mixture'] or meta['user_config']['load_optimizer'] != 1:
        raise ValueError('Mixture/optimizer loading differs')
    fingerprints = {s: read(run / 'base/data/sft' / s / 'manifest.json')['fingerprint'] for s in proof['desired_shares']}
    if after['stages'][-1]['data']['sft'] != fingerprints:
        raise ValueError('SFT ledger fingerprints differ')
    log = (run / 'logs/sft.log').read_text()
    for required in ['Distributed world size: 1', 'COMPUTE_DTYPE: torch.bfloat16', 'using PyTorch SDPA fallback', 'Loaded optimizer state from pretrained checkpoint']:
        if required not in log:
            raise ValueError('Unverified runtime setting: ' + required)
    losses = re.findall(r'step (\d+) .*?\| loss: ([^ ]+)', log)
    if [int(s) for s, _ in losses] != list(range(1, n + 1)) or any(not math.isfinite(float(v)) for _, v in losses):
        raise ValueError('Missing updates or nonfinite losses')
    result = read(run / 'metrics/final.json')
    counts = {k: v['n'] for k, v in result['summary']['subsets'].items()}
    if sorted(counts.values()) != [91, 147, 200, 200] or not math.isclose(result['budget']['total_flops'], expected, rel_tol=1e-12):
        raise ValueError('Incomplete official evaluation or budget mismatch')
    if kind == 'scale90':
        capacity_proof = read(run / 'metrics/pretrain_capacity.json')
        for name, target in capacity_proof['target_positions'].items():
            if capacity_proof['proofs'][name]['verified_positions'] < target + 524288:
                raise ValueError('Capacity proof missing headroom')
        from scripts.check_source_allocation import audit_checkpoint
        audit_checkpoint(prior, dict(fineweb=4, finemath=2, codeparrot=1), pstep, 512, 1024)
        epochs = {s: v['epoch'] for s, v in prior['dataloader_state_dict']['sources'].items()}
        if epochs['fineweb'] != 1 or epochs['finemath'] != 1 or epochs['codeparrot'] > 2:
            raise ValueError('Unexpected pretraining source repetition')
    write(run / 'metrics/final_protocol_audit.json', dict(kind=kind, selected_step=n,
            selected_model_sha256=digest(meta_path.with_name(f'model_{n:06d}.pt')),
            cumulative_flops=expected, subset_counts=counts,
            status='mechanical checks passed; independent scientific review pending'))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    for name in ['profile', 'capacity']:
        q = sub.add_parser(name); q.add_argument('--output', required=True)
    q = sub.add_parser('recipe'); q.add_argument('--archive', required=True); q.add_argument('--kind', required=True); q.add_argument('--output', required=True); q.add_argument('--prep-id', default=PREP)
    for name in ['admission', 'audit']:
        q = sub.add_parser(name); q.add_argument('--run-dir', required=True); q.add_argument('--kind', required=True)
    a = p.parse_args()
    if a.command == 'profile': profile(a.output)
    elif a.command == 'capacity': capacity(a.output)
    elif a.command == 'recipe': pin_recipe(a.archive, a.kind, a.output, a.prep_id)
    elif a.command == 'admission': admission(a.run_dir, a.kind)
    else: audit(a.run_dir, a.kind)


if __name__ == '__main__':
    main()
