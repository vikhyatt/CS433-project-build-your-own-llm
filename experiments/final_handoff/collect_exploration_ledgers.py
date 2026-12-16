import json
from pathlib import Path

entries = {}
for account in ('vagrawal', 'amoussi', 'achkrou'):
    root = Path('/scratch')/account/'cs433-llm'
    for bucket in ['archives', 'attempts']:
        for run in (root/bucket).glob('2026*'):
            if run.name in entries or 'smoke' in run.name or 'diagnostic' in run.name:
                continue
            stages = []
            try:
                for file in sorted(run.glob('base/*checkpoints/*/meta_*.json')):
                    try:
                        ledger = json.loads(file.read_text()).get('compute_ledger', {})
                        stages.extend(ledger.get('stages', []))
                    except (OSError, ValueError):
                        continue
            except OSError:
                continue
            if stages:
                maximum = {}
                for stage in stages:
                    key = (stage['stage'], str(stage.get('model_tag')), str(stage.get('run')))
                    if key not in maximum or stage['flops'] > maximum[key]['flops']:
                        maximum[key] = stage
                entries[run.name] = [dict(stage=s['stage'], uid=s['uid'], run=s.get('run'), model_tag=s.get('model_tag'), step=s.get('step'), flops=s['flops']) for s in maximum.values()]
print(json.dumps(entries))
