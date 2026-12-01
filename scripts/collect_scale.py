"""Export and audit a completed scale attempt, without claiming scientific sign-off."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from scripts.experiments import ROOT, export


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',required=True);args=p.parse_args()
    archive=Path(args.archive).resolve()
    record=json.loads((archive/'run.json').read_text());run_id=record['id']
    export(argparse.Namespace(run_dir=str(archive),uri=archive.as_uri()))
    review=ROOT/'experiments/records'/run_id
    subprocess.run([sys.executable,'-m','scripts.analyze_experiment',str(archive),'--output',str(review/'analysis.md')],check=True)
    result=json.loads((archive/'metrics/final.json').read_text())
    control=ROOT/'experiments/records'/record['recipe']['control']
    prior=json.loads((control/'metrics/final.json').read_text())
    allocation=archive/'metrics/source_allocation.json'
    if allocation.exists():
        (review/'source_allocation.json').write_text(allocation.read_text())
    delta=100*(result['summary']['final_score']-prior['summary']['final_score'])
    (review/'comparison.json').write_text(json.dumps(dict(control=control.name,final_change_percentage_points=delta,subset_change_percentage_points={k:100*(v['accuracy']-prior['summary']['subsets'][k]['accuracy']) for k,v in result['summary']['subsets'].items()},status='awaiting independent review; inspect paired saved answers before interpretation'),indent=2)+'\n')
    index=ROOT/'experiments/index.md';s=index.read_text();i=s.index('\n\nAppend one linked row')
    row=f"\n| [{run_id}](records/{run_id}/analysis.md) | vagrawal | data study | {control.name} | executed / awaiting review | {100*result['summary']['final_score']:.3f} | {result['budget']['total_flops']/3e18:.4f} | Data variant; final change {delta:+.3f} pp, scientific interpretation pending. |"
    index.write_text(s[:i]+row+s[i:])
    owner=ROOT/'experiments/people/data.md'
    with owner.open('a') as f:f.write(f'\n## Completed scale attempt: {run_id}\n\n[Analysis](../records/{run_id}/analysis.md); [comparison](../records/{run_id}/comparison.json). Final {100*result["summary"]["final_score"]:.3f}%, change {delta:+.3f} pp. Independent review and paired-output analysis pending. No further run is auto-authorized.\n')


if __name__=='__main__':main()
