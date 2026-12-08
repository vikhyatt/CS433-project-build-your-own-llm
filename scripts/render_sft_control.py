"""Render a recorder SFT stage from the frozen control; never launch training.

Output is a stage fragment, NOT a complete recorder recipe or a native --config.
Parent model/meta/optimizer imports, data/tokenizer inputs, budget, smoke and
admission remain explicit responsibilities of the enclosing experiment recipe.
"""
import argparse
import json
from pathlib import Path
from scripts.experiments import ROOT, SLUG

TEMPLATE = ROOT/'configs/sft/control_coverage768_v1.json'


def render(parent_tag, parent_step):
    if not SLUG.fullmatch(parent_tag) or parent_step<=0:
        raise ValueError('Use a simple parent tag and positive explicit checkpoint step')
    stage=json.loads(TEMPLATE.read_text())
    stage['args']=[a.replace('{parent_tag}',parent_tag).replace('{parent_step}',str(parent_step)) for a in stage['args']]
    return stage


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--parent-tag',required=True);p.add_argument('--parent-step',type=int,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    stage=render(a.parent_tag,a.parent_step)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as f:json.dump(stage,f,indent=2);f.write('\n')

if __name__=='__main__':main()
