"""Read-only log snapshots and matched-step plots. Never load or train models."""
import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import re

RUNS={'cap70':'20261208-vagrawal-codecap70-01-data-a01',
      'cap75':'20261208-vagrawal-codecap75-01-data-a01',
      'control':'20261201-vagrawal-webmathcode-01-data-a02',
      'more_code':'20261207-vagrawal-more_code-01-data-a01',
      'more_math':'20261207-vagrawal-more_math-01-data-a01',
      'both':'20261207-vagrawal-both-01-data-a01',
      'codeheavy_old':'20261202-vagrawal-codefocus-01-data-a01'}
NAMES={'cap70':'Current code-cap70','cap75':'Current code-cap75','control':'Original PT control',
       'more_code':'Earlier more code','more_math':'Earlier more math','both':'Earlier combined','codeheavy_old':'Older30/20/20 parent'}


def parse(text):
    # Ignore a possible incomplete trailing write in a live log prefix.
    text=text[:text.rfind('\n')+1]
    loss=[dict(step=int(s),value=float(v)) for s,v in re.findall(r'^step (\d+)(?:/\d+)? .*?\| loss: ([0-9.eE+-]+)',text,re.M)]
    val=[dict(step=int(s),value=float(v)) for s,v in re.findall(r'^Step (\d+) \| Validation bpb: ([0-9.eE+-]+)',text,re.M)]
    if not loss or not val:raise ValueError('Missing training/validation curve')
    logged_training=len(re.findall(r'^step \d+(?:/\d+)? .*?\| loss:',text,re.M))
    logged_validation=len(re.findall(r'^Step \d+ \| Validation bpb:',text,re.M))
    if len(loss)!=logged_training or len(val)!=logged_validation or any(not math.isfinite(p['value']) for p in loss+val):
        raise ValueError('Nonfinite/unparseable loss; do not silently hide failed updates')
    if [p['step'] for p in loss]!=list(range(loss[-1]['step']+1)):
        raise ValueError('Missing/duplicate pretraining updates in this from-random cohort')
    return dict(training=loss,validation=val)


def capture(root):
    root=Path(root);models={}
    for label,rid in RUNS.items():
        folder=root/'archives'/rid;live=False
        if not (folder/'logs/pretrain.log').exists():folder=root/'attempts'/rid;live=True
        raw=(folder/'logs/pretrain.log').read_bytes();sha=hashlib.sha256(raw).hexdigest()
        if not live:
            index=json.loads((folder/'artifacts.json').read_text())['logs/pretrain.log']
            if len(raw)!=index['bytes'] or sha!=index['sha256']:raise ValueError('Completed log differs from sealed index: '+rid)
        models[label]=dict(run_id=rid,is_live_prefix=live,source_path=str(folder/'logs/pretrain.log'),
            captured_log_sha256=sha,captured_log_bytes=len(raw),**parse(raw.decode(errors='replace')))
    common=set.intersection(*(set(p['step'] for p in m['validation']) for m in models.values()))
    step=max(common);points={}
    for label,m in models.items():
        train={r['step']:r['value'] for r in m['training']};val={r['step']:r['value'] for r in m['validation']}
        if step not in train:raise ValueError('Matched training update absent')
        points[label]=dict(training_native_ema=train[step],validation_bpb=val[step])
    return dict(captured_at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),models=models,
        matched_step=step,matched_points=points,
        metric_definitions=dict(training='Native beta0.9 EMA of last gradient-accumulation microbatch CE, nats/token; not the global-batch average.',validation='Native aggregate bits per byte, special tokens excluded; same source identities but each run evaluates its OWN encoded-token mixture.'),
        limits='Read-only live-prefix snapshot. Training and validation use different units. Mixed losses are not common-distribution model rankings. Source-separated/fixed-cohort validation is not logged. Different horizons alter normalized LR progress. No policy updates, diagnostic model forwards or official score changes.')


def plot(snapshot,output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    end=snapshot['matched_step'];fig,axes=plt.subplots(1,2,figsize=(12.5,5.5))
    colors={'control':'#777777','codeheavy_old':'#ad916d','more_code':'#c14a4a','more_math':'#377eb8','both':'#884da7','cap70':'#14865c','cap75':'#e28b16'}
    order=['control','codeheavy_old','more_code','more_math','both','cap70','cap75']
    for label in order:
        m=snapshot['models'][label]
        for ax,key in zip(axes,['training','validation']):
            points=[p for p in m[key] if 250<=p['step']<=end]
            ax.plot([p['step'] for p in points],[p['value'] for p in points],label=NAMES[label],
                color=colors[label],lw=2 if label.startswith('cap') else 1.2,
                alpha=.9 if key=='validation' else .65,linestyle='-' if label.startswith('cap') else '--')
    for ax in axes:ax.set_xlabel('Pretraining update (same architecture/batch)');ax.grid(alpha=.2);ax.set_xlim(250,end)
    axes[0].set_ylabel('Training CE, nats/token (native EMA)');axes[0].set_title('Own training mixture; logged microbatch EMA')
    axes[1].set_ylabel('Validation bits per byte');axes[1].set_title('Own validation mixture; not a fixed benchmark')
    fig.suptitle('Current code-cap runs track the earlier combined recipe\nDifferent data mixtures prevent a direct quality ranking',fontsize=12)
    handles,labels=axes[1].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=3,frameon=False,fontsize=9)
    fig.subplots_adjust(top=.8,bottom=.25,wspace=.24)
    fig.savefig(output,dpi=160,bbox_inches='tight');plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('capture');a.add_argument('--root',default='/scratch/vagrawal/cs433-llm');a.add_argument('--output',required=True)
    a=sub.add_parser('plot');a.add_argument('--snapshot',required=True);a.add_argument('--output',required=True)
    a=p.parse_args()
    if a.command=='capture':
        result=capture(a.root)
        if a.output=='-':print(json.dumps(result))
        else:
            with Path(a.output).open('x') as f:json.dump(result,f,separators=(',',':'));f.write('\n')
    else:plot(json.loads(Path(a.snapshot).read_text()),a.output)

if __name__=='__main__':main()
