"""Frozen December 7 study: capacity gates, exact recipes and runtime checks.

Only wrappers and data selection change; native training and evaluation stay fixed.
"""
import argparse
import copy
import json
import math
from pathlib import Path

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify
from scripts.sft_followup_study import (ARCHIVES, CONTROL, PARENT, STEP_FLOPS,
    assert_native_sources, checked_json, validate_transfer_proof)
from scripts.sft_coverage_study import LIMITS, MIXTURE, indexed_input, check as check_sft
from scripts.sft_scale_study import TOK_HASH, audit_packing
from scripts.sft_selection_study import read, write

SPEC = ROOT/'configs/studies/20261207-reasoning-contract-mixtures-v1.json'


def spec():
    return read(SPEC)


def fresh_smoke():
    s = spec(); archive = ARCHIVES/s['smoke_id']; verify(archive)
    run = checked_json(archive, 'run.json')
    if run['status'] != 'executed' or run['recipe'] != load_recipe(ROOT/s['smoke_recipe']):
        raise ValueError('Fresh full smoke missing or different')
    receipt = read(ARCHIVES.parent/'archive_receipts'/(s['smoke_id']+'.json'))
    if receipt['artifact_index_sha256'] != digest(archive/'artifacts.json') or not receipt['full_rsync_checksum_verified']:
        raise ValueError('Smoke archive not verified')
    for name, sha in read(archive/'source_hashes.json').items():
        if name.endswith('.py') or name == 'uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name) != sha:
                raise ValueError('Executable changed after smoke: '+name)
    assert_native_sources()


def identities(base):
    if tree_hash(base/'tokenizer') != TOK_HASH:
        raise ValueError('Tokenizer changed')
    ref = ROOT/'experiments/records'/PARENT/'base/data'
    for source in ('fineweb', 'finemath', 'codeparrot'):
        if read(base/'data'/source/'manifest.json') != read(ref/source/'manifest.json'):
            raise ValueError('Original uncapped pretraining source differs: '+source)


def packing(output):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    base = Path(get_base_dir()); fresh_smoke()
    original = read(base/'audit/coverage_allocation.json')
    report = dict(mixture=MIXTURE, presentation_limits=LIMITS,
        packing=audit_packing(MIXTURE, get_tokenizer(), horizons=(768,),
            source_shares=original['full_pool_nominal_shares'], coverage_limits=LIMITS),
        full_pool_nominal_shares=original['full_pool_nominal_shares'], tokenizer_sha256=TOK_HASH,
        training_source_sha256=digest(ROOT/'scripts/chat_sft.py'),
        observer_source_sha256=digest(ROOT/'scripts/sft_scale_study.py'))
    validate_transfer_proof(report, original, read(base/'audit/catalog_capacity.json')['sources'])
    write(output, report)


def capacity(output):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    from nanochat.dataloader import _source_batches
    from scripts.pretrain_data_study import rows_from_lengths
    base = Path(get_base_dir()); fresh_smoke(); identities(base)
    tok = get_tokenizer(); designs = spec()['mixtures']; total = 5176*512*1024
    parent = read(ROOT/'experiments/records'/PARENT/'base/base_checkpoints'/PARENT/'meta_005176.json')
    proofs = {}
    for source in ('fineweb', 'finemath', 'codeparrot'):
        target = math.ceil(max(total*d[source]/70 for d in designs.values()))
        manifest = read(base/'data'/source/'manifest.json')
        if source == 'fineweb':
            if parent['dataloader_state_dict']['sources'][source]['epoch'] != 1 or parent['source_tokens_consumed'][source] < target+524288:
                raise ValueError('Missing demonstrated unique FineWeb capacity')
            proofs[source] = dict(method='Recorded original first-pass consumed positions',
                verified_positions=parent['source_tokens_consumed'][source], required_positions=target,
                max_epochs=1, fingerprint=manifest['fingerprint'])
            continue
        counts = {}; rows = 0; first_repeat = None
        maximum = 3 if source == 'codeparrot' else 1
        def lengths():
            nonlocal first_repeat
            for texts, state in _source_batches(source, 'train', None, 128):
                epoch = state['epoch']
                if epoch > maximum:
                    raise ValueError(source+' insufficient declared catalog capacity; no policy updates allowed')
                if epoch == 2 and first_repeat is None:
                    first_repeat = rows
                ids = tok.encode(texts, prepend=tok.get_bos_token_id(), num_threads=4)
                c = counts.setdefault(str(epoch), dict(documents=0, encoded_tokens=0))
                c['documents'] += len(ids); c['encoded_tokens'] += sum(map(len, ids))
                yield [len(x) for x in ids]
        stream = rows_from_lengths(lengths())
        while rows*1024 < target+524288:
            next(stream); rows += 1
            if rows % 100000 == 0:
                print(source, rows, counts, flush=True)
        if first_repeat is not None and counts['1']['documents'] != manifest['counts']['train']:
            raise ValueError('Repeat before full eligible catalog traversal')
        proofs[source] = dict(method='Native best-fit/crop length replay', verified_positions=rows*1024,
            required_positions=target, source_epochs_read=counts, max_epochs=maximum,
            first_repeat_reader_output_row=first_repeat, unique_catalog_rows=manifest['counts']['train'],
            fingerprint=manifest['fingerprint'])
    write(output, dict(sources=proofs, tokenizer_sha256=TOK_HASH,
        source_sha256=digest(Path(__file__)), loader_sha256=digest(ROOT/'nanochat/dataloader.py'),
        limits='Length-only admission, not quality. Reader epochs include buffered tail/prefetch. Code repeats only after full ten-file traversal, at most three passes; web/math first pass. Consumed source allocation is audited separately.'))


def prepared():
    archive = ARCHIVES/spec()['pt_prep_id']; verify(archive)
    run = checked_json(archive, 'run.json')
    if run['status'] != 'executed' or run['recipe'] != load_recipe(ROOT/spec()['pt_prep_recipe']):
        raise ValueError('Preparation failed/different')
    for name, sha in read(archive/'source_hashes.json').items():
        if name.endswith('.py') or name == 'uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name) != sha:
                raise ValueError('Preparation executable drift: '+name)
    return archive


def build_recipe(kind):
    s = spec(); archive = prepared(); control = load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
    rec = copy.deepcopy(control)
    rec.update(control=CONTROL, track='data', hypothesis=s['hypotheses'][kind],
        changes=s['pt_changes'], selection_rule=s['selection_rule'])
    rec['inputs'] = [i for i in rec['inputs'] if not i['destination'].startswith('base_checkpoints/')]
    for source in ('fineweb', 'finemath', 'codeparrot'):
        rec['inputs'].append(indexed_input(archive, 'base/data/'+source))
    for name in ('capacity.json', 'control_packing.json'):
        rec['inputs'].append(indexed_input(archive, 'metrics/'+name, 'audit/'+name))
    pt = copy.deepcopy(next(st for st in load_recipe(ROOT/'experiments/records'/PARENT/'recipe.json')['stages'] if st['name']=='pretrain'))
    pt['args'] = ['--mixture=configs/mixtures/20261207-'+kind+'.json' if a.startswith('--mixture=') else a for a in pt['args']]
    stages = [dict(name='input-admission', module='scripts.mixture_sweep', distributed=False,
        args=['admit', '--kind='+kind, '--run-dir={run_dir}'])]
    for st in rec['stages']:
        if st['name']=='execution-audit':
            continue
        if st['name']=='sft':
            stages.extend([pt, dict(name='source-allocation', module='scripts.mixture_sweep', distributed=False,
                args=['source-check', '--kind='+kind, '--run-dir={run_dir}'])])
            st['args'] = ['--model-tag={run_id}' if a.startswith('--model-tag=') else a for a in st['args']]
        if st['name'] in ('budget', 'budget-detail'):
            st['args'] = ['--plan='+s['plan']]
        stages.append(st)
    stages.append(dict(name='execution-audit', module='scripts.mixture_sweep', distributed=False,
        args=['check', '--kind='+kind, '--run-dir={run_dir}']))
    rec['stages'] = stages
    return rec


def admission(kind, run_dir):
    run = Path(run_dir); base = run/'base'; fresh_smoke(); identities(base)
    if read(run/'recipe.json') != build_recipe(kind):
        raise ValueError('Undeclared recipe difference')
    proof = read(base/'audit/control_packing.json')
    validate_transfer_proof(proof, read(base/'audit/coverage_allocation.json'), read(base/'audit/catalog_capacity.json')['sources'])
    archive = prepared()
    if proof != checked_json(archive, 'metrics/control_packing.json') or read(base/'audit/capacity.json') != checked_json(archive, 'metrics/capacity.json'):
        raise ValueError('Unsealed capacity/packing proof')
    weights = spec()['mixtures'][kind]
    if read(ROOT/('configs/mixtures/20261207-'+kind+'.json'))['sources'] != weights:
        raise ValueError('Mixture differs from design')
    for name, c in read(base/'audit/capacity.json')['sources'].items():
        if c['verified_positions'] < math.ceil(5176*512*1024*weights[name]/70)+524288:
            raise ValueError('Insufficient capacity')
    write(run/'metrics/input_admission.json', dict(status='passed', kind=kind,
        expected_total_flops=5944*STEP_FLOPS, fresh_smoke=spec()['smoke_id'], weights=weights))


def source_check(kind, run_dir):
    from scripts.check_source_allocation import audit_checkpoint
    run = Path(run_dir); meta = read(run/'base/base_checkpoints'/run.name/'meta_005176.json')
    result = audit_checkpoint(meta, spec()['mixtures'][kind], 5176, 512, 1024)
    epochs = {k:v['epoch'] for k,v in meta['dataloader_state_dict']['sources'].items()}
    if epochs['fineweb'] != 1 or epochs['finemath'] != 1 or epochs['codeparrot'] > 3:
        raise ValueError('Repetition policy violated')
    write(run/'metrics/source_allocation.json', dict(**result, reader_epochs=epochs))


def runtime_check(kind, run_dir):
    import torch
    run = Path(run_dir)
    meta = read(run/'base/chatsft_checkpoints'/run.name/'meta_000768.json')
    control = read(ROOT/'experiments/records'/CONTROL/'base/chatsft_checkpoints'/CONTROL/'meta_000768.json')
    actual = dict(meta['user_config']); expected = dict(control['user_config'])
    for key in ('model_tag', 'output_tag', 'run'):
        actual.pop(key, None); expected.pop(key, None)
    if actual != expected:
        raise ValueError('Resolved SFT settings differ beyond parent/output identity')
    groups = torch.load(run/'base/chatsft_checkpoints'/run.name/'optim_000768_rank0.pt',
        map_location='cpu', weights_only=False)['param_groups']
    reference = read(ROOT/'experiments/records/20261205-vagrawal-half-lr-01-sft-a01/metrics/effective_lr_audit.json')['groups']
    if len(groups) != len(reference) or any(not math.isclose(g['initial_lr'], r['control_initial_lr'], rel_tol=1e-12) for g,r in zip(groups,reference)):
        raise ValueError('Effective optimizer initial LRs differ from control')
    check_sft(kind, run, design=(768,run.name,5176,CONTROL), proof=read(run/'base/audit/control_packing.json'))


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('command', choices=['smoke','packing','capacity','recipe','admit','source-check','check'])
    p.add_argument('--kind', choices=['more_code','more_math','both']); p.add_argument('--output'); p.add_argument('--run-dir'); a=p.parse_args()
    if a.command=='smoke': fresh_smoke()
    elif a.command=='capacity': capacity(a.output)
    elif a.command=='packing': packing(a.output)
    elif a.command=='recipe': write(a.output, build_recipe(a.kind))
    elif a.command=='admit': admission(a.kind,a.run_dir)
    elif a.command=='source-check': source_check(a.kind,a.run_dir)
    else:
        run=Path(a.run_dir)
        runtime_check(a.kind,run)

if __name__=='__main__': main()
