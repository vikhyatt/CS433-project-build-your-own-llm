"""Optional, recorded conversation ordering around the unchanged native SFT trainer.

Only the training TaskMixture.order permutation changes. Catalog text, validation,
tokenization, masks, best-fit packing, optimizer and schedule are untouched.
"""
import argparse
import bisect
from collections import Counter
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import runpy
import sys


def occurrence_order(order, identity):
    """Stable first occurrences, then second occurrences, etc.; no row is removed."""
    counts = Counter()
    layers = []
    for position in order:
        key = identity(int(position))
        layer = counts[key]
        counts[key] += 1
        while len(layers) <= layer:
            layers.append([])
        layers[layer].append(int(position))
    return [p for layer in layers for p in layer], dict(counts)


def reorder(train):
    import numpy as np
    from scripts.sft_scale_study import pipeline_row_identity

    def identity(position):
        j = bisect.bisect_right(train.starts, position) - 1
        return pipeline_row_identity(train.tasks[j], position - int(train.starts[j]))

    before = hashlib.sha256(train.order.astype('<i8').tobytes()).hexdigest()
    ordered, counts = occurrence_order(train.order, identity)
    train.order = np.asarray(ordered, dtype=np.int64)
    return dict(policy='global_unique_occurrence_layers', rows=len(ordered),
                distinct_physical_rows=len(counts), maximum_copies=max(counts.values()),
                original_order_sha256=before,
                order_sha256=hashlib.sha256(train.order.astype('<i8').tobytes()).hexdigest(),
                limits='Unique-first fetching; up to the native 100-conversation packing buffer can defer consumption across an occurrence boundary. No text changes; validation order unchanged.')


@contextmanager
def ordering(policy, receipt=None):
    from tasks import registry
    original = registry.build_sft_mixture

    def build(spec):
        train, val, description = original(spec)
        report = reorder(train) if policy == 'unique-first' else dict(policy='native')
        if receipt is not None:
            receipt(report)
        return train, val, description

    if policy not in ('native', 'unique-first'):
        raise ValueError('Unknown ordering policy')
    registry.build_sft_mixture = build
    try:
        yield
    finally:
        registry.build_sft_mixture = original


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--data-order', choices=('native', 'unique-first'), required=True)
    args, native = parser.parse_known_args()
    from nanochat.common import get_base_dir
    from scripts.experiments import write_json

    def receipt(report):
        path = Path(get_base_dir())/'audit/sft_order_runtime.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        write_json(path, report)
        print('Recorded SFT data order:', json.dumps(report), flush=True)

    sys.argv = ['scripts.chat_sft'] + native
    with ordering(args.data_order, receipt):
        runpy.run_module('scripts.chat_sft', run_name='__main__')


if __name__ == '__main__':
    main()
