"""Hash-check the December7 fixed-checkpoint comparisons; no models executed."""
import argparse
from collections import Counter
import json
from pathlib import Path

from scripts.experiments import ROOT, digest
from scripts.analyze_research_evidence import paired

RUNS = {'control':'20261203-vagrawal-coverage768-01-sft-a01',
        **{k:'20261207-vagrawal-'+k+'-01-data-a01' for k in ('more_code','more_math','both')}}


def summarize(evidence):
    models={}; outputs={}; compact_files=0
    for label,rid in RUNS.items():
        record=ROOT/'experiments/records'/rid
        read=lambda rel:json.loads((record/rel).read_text())
        index=read('artifacts.json');locator=read('archive.json')
        if digest(record/'artifacts.json')!=locator['artifact_index_sha256']:
            raise ValueError('Compact index anchor differs')
        for rel,entry in index.items():
            p=record/rel
            if p.is_file():
                if p.stat().st_size!=entry['bytes'] or digest(p)!=entry['sha256']:
                    raise ValueError('Compact file differs: '+str(p))
                compact_files+=1
        path=Path(evidence)/(label+'.jsonl');expected=index['metrics/final_outputs.jsonl']
        if path.stat().st_size!=expected['bytes'] or digest(path)!=expected['sha256']:
            raise ValueError('Per-problem output differs')
        with path.open() as stream:rows=[json.loads(line) for line in stream]
        by={r['id']:r for r in rows}
        if len(rows)!=638 or len(by)!=638 or (outputs and set(by)!=set(outputs['control'])):
            raise ValueError('Incomplete or unmatched output IDs')
        totals=Counter(r['family']+'/'+r['subset'] for r in rows)
        wins=Counter(r['family']+'/'+r['subset'] for r in rows if r['correct'])
        result=read('metrics/final.json')
        for subset,item in result['summary']['subsets'].items():
            if totals[subset]!=item['n'] or abs(wins[subset]/item['n']-item['accuracy'])>1e-12:
                raise ValueError('Incorrect aggregate counts')
        if sorted(totals.values())!=[91,147,200,200] or abs(sum(wins[k]/totals[k] for k in totals)/4-result['summary']['final_score'])>1e-12:
            raise ValueError('Overall macro score differs')
        models[label]=dict(run_id=rid,score_percent=100*result['summary']['final_score'],
            subsets={k:dict(correct=wins[k],n=totals[k],accuracy=wins[k]/totals[k]) for k in totals},
            budget=result['budget'],outputs_sha256=digest(path),source_commit=read('run.json')['commit'])
        if label!='control':
            run=read('run.json')
            if run['status']!='executed' or any(s['exit_code']!=0 for s in run['stages']):
                raise ValueError('Candidate stages did not all execute')
            models[label].update(protocol_audit=read('metrics/final_protocol_audit.json'),
                                 source_allocation=read('metrics/source_allocation.json'))
        outputs[label]=by
    return dict(models=models,comparisons={k:paired(outputs['control'],v) for k,v in outputs.items() if k!='control'},
        compact_indexed_files_verified=compact_files,paired_method_source_sha256=digest(ROOT/'scripts/analyze_research_evidence.py'),
        review_status='executed; integrity/mechanical checks passed; independent scientific review pending',
        limits='Original final768 selections/full638 evaluation retained. Conditional paired stratified bootstrap for fixed checkpoints; no training replicates or adaptive/multiple-comparison correction. No new candidate promotion or source-text changes.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    result=summarize(a.evidence);path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:dict(change_pp=v['change_pp'],interval=v['paired_bootstrap95_pp']) for k,v in result['comparisons'].items()},indent=2))
