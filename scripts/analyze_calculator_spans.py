"""Plot matched native calculator-span diagnostics; no model inference or training."""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path


def analyze(path):
    data=json.loads(Path(path).read_text());models=data['models'];identities={};counts={}
    for name,model in models.items():
        for cohort,group in model['groups'].items():
            if cohort in identities and group['batch_sha256']!=identities[cohort]:raise ValueError('Matched batch drift')
            identities[cohort]=group['batch_sha256']
            n={k:v['tokens'] for k,v in group['spans'].items()}
            if cohort in counts and n!=counts[cohort]:raise ValueError('Matched span counts differ')
            counts[cohort]=n
        if model['policy_updates']!=0 or not model['weights_finite']:raise ValueError('Invalid read-only audit')
    return data


def prefix_redundancy(folder):
    """Conservative copy opportunity in original source text, never rewrites targets."""
    report={}
    for split in ['train','val']:
        path=Path(folder)/(split+'.jsonl');counts=Counter()
        # JSON strings may contain Unicode line separators; only LF delimits JSONL.
        for line in path.read_text().split('\n'):
            if not line:continue
            doc=json.loads(line);parts=doc['messages'][1]['content'];previous=''
            if isinstance(parts,str):continue
            for i,part in enumerate(parts):
                if part['type']=='text':previous+=part['text'];continue
                if part['type']!='python':continue
                expr=''.join(part['text'].split());counts['calls']+=1
                immediate=parts[i-1]['text'] if i and parts[i-1]['type']=='text' else ''
                near=bool(expr) and expr in ''.join(immediate.split());anywhere=bool(expr) and expr in ''.join(previous.split())
                counts['expression_in_immediately_preceding_text']+=near;counts['expression_in_previous_assistant_text']+=anywhere
                try:binary=any(isinstance(n,ast.BinOp) for n in ast.walk(ast.parse(part['text'].replace(',',''),mode='eval')))
                except (SyntaxError,ValueError,RecursionError):binary=False
                counts['binary_expression_calls']+=binary;counts['binary_expression_in_immediately_preceding_text']+=binary and near
        report[split]=dict(counts=dict(counts),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return dict(splits=report,limits='Exact substring after whitespace removal only; conservative lexical copy opportunity, not semantic equivalence or autonomous competence. Reference assistant text only, no question or calculator-output text. Whole source conversations remain unchanged.')


def plot(data,output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained');models=data['models'];names=list(models)
    x=[0 if k=='base' else models[k]['step'] for k in names]
    for span in ['call_open','call_close','expression_operator','expression_other','reasoning_text','final_answer']:
        axes[0,0].plot(x,[models[k]['groups']['internal_heldout']['spans'][span]['nll_nats_per_token'] for k in names],marker='.',label=span.replace('_',' '))
    for metric,label in [('top1_accuracy','Top1 at genuine call openings'),('mean_gold_probability','Mean probability of call-open token')]:
        axes[0,1].plot(x,[models[k]['groups']['internal_heldout']['spans']['call_open'][metric] for k in names],marker='.',label=label)
    for cohort in ['train_seen_by200','internal_heldout']:
        values=[]
        for k in names:
            spans=models[k]['groups'][cohort]['spans'];parts=[spans[s] for s in ['expression_operator','expression_other']]
            values.append(sum(p['nll_sum'] for p in parts)/sum(p['tokens'] for p in parts))
        axes[1,0].plot(x,values,marker='.',label=cohort.replace('_',' '))
        axes[1,1].plot(x,[models[k]['groups'][cohort]['calls']['teacher_forced_all_tokens_top1']/models[k]['groups'][cohort]['calls']['complete_calls'] for k in names],marker='.',label=cohort.replace('_',' '))
    axes[0,0].set(title='Native span NLL on all 373 internal-heldout rows',ylabel='Nats per supervised token (log scale)',yscale='log')
    axes[0,1].set(title='Call initiation under reference prefixes',ylabel='Fraction / probability',ylim=(0,1))
    axes[1,0].set(title='Expression NLL on identical examples',ylabel='Nats per expression token')
    axes[1,1].set(title='All call tokens top1 under reference prefixes',ylabel='Fraction of complete calls',ylim=(0,1))
    for ax in axes.flat:ax.set_xlabel('SFT step (0 = pretrained parent)');ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Read-only calculator-span audit: teacher-forced skill is not autonomous tool use',fontsize=13)
    fig.savefig(output,dpi=170);plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True);p.add_argument('--out',required=True);p.add_argument('--data-dir');a=p.parse_args()
    data=analyze(a.input);out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    summary=dict(models=data['models'],inventory=data['inventory'],input_sha256=hashlib.sha256(Path(a.input).read_bytes()).hexdigest(),input_hashes=data['input_hashes'],limits=data['limits'])
    if a.data_dir:
        summary['reference_prefix_redundancy']=prefix_redundancy(a.data_dir)
        for split,row in summary['reference_prefix_redundancy']['splits'].items():
            if row['source_sha256']!=data['input_hashes'][split]:raise ValueError('Prefix source differs from GPU audit input')
    summary['analysis_source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');plot(data,out/'calculator-spans.png')
    print(json.dumps({k:v['groups']['internal_heldout'] for k,v in data['models'].items()},indent=2))

if __name__=='__main__':main()
