"""Report existing exact-dedup evidence without rescanning corpora or changing data."""
import argparse
import json
from pathlib import Path
from scripts.experiments import ROOT,digest

RUNS=(('20261130-vagrawal-baseline-04-baseline-a01','fineweb'),('20261201-vagrawal-fineweb8-01-data-a01','fineweb_expanded'))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True);args=p.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=False);rows=[]
    for rid,source in RUNS:
        record=ROOT/'experiments/records'/rid;relative=f'base/data/{source}/manifest.json';file=record/relative
        manifest=json.loads(file.read_text());index=json.loads((record/'artifacts.json').read_text())
        assert digest(file)==index[relative]['sha256']
        result=json.loads((record/'metrics/final.json').read_text());counts=manifest['counts']
        assert counts['raw']==sum(counts[k] for k in ('empty','filtered','duplicates','contaminated','train','val'))
        meta_files=sorted((record/'base/base_checkpoints'/rid).glob('meta_*.json'))
        meta=json.loads(meta_files[-1].read_text());stage=meta['compute_ledger']['stages'][0]
        assert stage['mixture']=={source:1.0} and stage['data']['pretrain'][source]==manifest['fingerprint']
        rows.append(dict(run_id=rid,active_pretraining_source=source,source_spec=manifest['spec'],counts=counts,
            exact_removed_document_percent=100*counts['duplicates']/counts['raw'],train_characters=manifest['train_chars'],
            manifest_sha256=digest(file),source_fingerprint=manifest['fingerprint'],
            trained_positions=stage['tokens'],trained_flops=stage['flops'],last_source_epoch=meta['dataloader_state_dict']['sources'][source]['epoch'],
            remaining_near_duplicate_document_percent=None,remaining_redundant_consumed_token_percent=None,
            status='Existing exact-dedup manifest evidence; no new full-corpus near-duplicate measurement or training comparison.'))
    report=dict(runs=rows,exact_method='SHA1 of whitespace-collapsed complete document; a single seen set across all input shards of each source build.',
        scope='Per built source, not globally across source aliases or separate runs. Only active pretraining mixtures count toward model exposure.',
        measured_removed_token_fraction=None,
        opportunity_scenarios=[dict(assumed_zero_value_redundant_token_percent=100*r,idealized_novelty_increase_percent=100*(1/(1-r)-1)) for r in (.01,.05,.10,.20)],
        scenario_limit='Illustrative only: assumes removed tokens have zero marginal value and equally good, nonredundant replacements. Not measured rates, accuracy predictions or a local scaling law.',
        scientific_review='awaiting independent review')
    (out/'existing_evidence.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
