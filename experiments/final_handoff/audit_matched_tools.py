"""Count native calculator calls in the immutable matched-study output archives."""
import argparse
import hashlib
import json
from pathlib import Path

# The fixed 32768-token course tokenizer assigns python_start ID 32764.
PYTHON_START = 32764


def indexed_rows(directory, name):
    path = directory / 'metrics' / name
    index = json.loads((directory / 'artifacts.json').read_text())
    data = path.read_bytes()
    actual = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    if index[str(path.relative_to(directory))] != actual:
        raise ValueError(f'Original output changed: {path}')
    with path.open() as stream:
        rows = [json.loads(line) for line in stream]
    if len(rows) != 638 or len({row['id'] for row in rows}) != 638:
        raise ValueError(f'Incomplete official evaluation: {path}')
    return {row['id']: row for row in rows}


def summarize(root):
    result = {}
    for arm in ('short', 'general'):
        directory = root / f'20261214-vagrawal-gsm-{arm}-a02'
        result[arm] = {}
        for stage in ('short_fin', 'short_rl'):
            outputs = indexed_rows(directory, f'{stage}_outputs.jsonl')
            traces = indexed_rows(directory, f'{stage}_raw.jsonl')
            if outputs.keys() != traces.keys():
                raise ValueError('Raw and scored problem IDs differ')
            counts = {}
            for subset in ('arithmetic', 'gsm8k_easy'):
                rows = [row for row in outputs.values() if row['subset'] == subset]
                calls = {row['id'] for row in rows
                         if PYTHON_START in traces[row['id']]['completion_token_ids']}
                counts[subset] = {
                    'n': len(rows), 'answers_with_calculator': len(calls),
                    'correct_with_calculator': sum(row['correct'] for row in rows if row['id'] in calls),
                    'correct_without_calculator': sum(row['correct'] for row in rows if row['id'] not in calls),
                }
            result[arm][stage] = counts
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    print(json.dumps(summarize(parser.parse_args().root), indent=2))
