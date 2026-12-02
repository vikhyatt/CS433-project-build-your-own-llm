"""Reproduce physical/supervised source allocation and iso-compute design numbers."""
import argparse
import json
from pathlib import Path
from scripts.experiments import ROOT


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--new-allocation',required=True)
    p.add_argument('--old-report',default=str(ROOT/'experiments/analysis/20261202-sft-scaling/comparison_audit.json'))
    p.add_argument('--out',required=True);a=p.parse_args()
    old=json.loads(Path(a.old_report).read_text())['allocation'];new=json.loads(Path(a.new_allocation).read_text());result={}
    for label,allocation in [('original_six',old),('python_focused',new)]:
        horizons={}
        for step,r in allocation['packing'].items():
            c=r['totals'];total=c['supervised_positions']
            horizons[step]=dict(compute_positions=c['compute_positions'],supervised_positions=total,supervised_fraction=total/c['compute_positions'],padding_fraction=c['padding_positions']/c['compute_positions'],sources={s:dict(occupied_share=r['occupied_position_shares'][s],supervised_share=v['supervised_positions']/total,document_exposures=v['conversations'],unique_documents=allocation['source_profiles'][s]['unique_documents'],mean_source_passes=v['conversations']/allocation['source_profiles'][s]['unique_documents']) for s,v in r['per_source'].items()})
        result[label]=dict(desired_occupied_shares=allocation['desired_occupied_position_shares'],horizons=horizons)
    rid='20261202-vagrawal-codefocus-01-data-a01';m=json.loads((ROOT/'experiments/records'/rid/'base/base_checkpoints'/rid/'meta_005176.json').read_text())
    result['codefocus_packing']=dict(consumed_source_positions=m['source_tokens_consumed'],reader_encoded_tokens=m['dataloader_state_dict']['encoded_tokens'],last_reader_epochs={k:v['epoch'] for k,v in m['dataloader_state_dict']['sources'].items()},packed_to_encoded_ratios={k:n/m['dataloader_state_dict']['encoded_tokens'][k] for k,n in m['source_tokens_consumed'].items()},limits='Encoded tokens include prefetch/buffers; ratio is approximate loader utilization, not unique-content fraction or model FLOP accounting. Code readers cycle only after complete catalog traversal.')
    f=405721225101312
    result['iso_total_allocation_proposals']=[dict(pretraining_steps=pt,sft_steps=s,pretraining_percent=pt*f/3e16,sft_percent=s*f/3e16,total_percent=(pt+s)*f/3e16,needs_new_common_long_sft_pool=s>768) for pt,s in [(5176,384),(4792,768),(4408,1152),(5176,768),(4792,1152),(4408,1536)]]
    with Path(a.out).open('x') as f:json.dump(result,f,indent=2);f.write('\n')


if __name__=='__main__':main()
