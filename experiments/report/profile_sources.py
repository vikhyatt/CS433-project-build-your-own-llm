"""Profile source snapshots without committing any source conversations."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import statistics

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('snapshot',type=Path,help='snapshot root containing base/data/sft')
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
report={}
for name in ['gsm8k_full','gsm8k_short','mbpp_full']:
    path=args.snapshot/'base/data/sft'/name/'train.jsonl'
    rows=[json.loads(line) for line in path.open()]
    lengths=[];counts=Counter()
    for row in rows:
        content=row['messages'][-1]['content']
        parts=content if isinstance(content,list) else [{'type':'text','text':content}]
        lengths.append(sum(len(part['text']) for part in parts))
        counts[sum(part.get('type')=='python' for part in parts)]+=1
    report[name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rows':len(rows),
                  'calculator_calls':dict(sorted(counts.items())), 'assistant_character_lengths':lengths,
                  'median_assistant_characters':statistics.median(lengths)}
args.output.write_text(json.dumps(report,indent=2)+'\n')
