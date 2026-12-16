"""Isolated smoke wrappers around the unchanged submission runner and evaluator."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

from scripts.experiments import ROOT, digest, git, write_json
from scripts.verify_submission import CARD, check_archive


def evaluate_hosted(base, output):
    archive = base / 'submission-v1.tar'
    check_archive(archive, json.loads(CARD.read_text()))
    # check_archive rejects links, traversal and extra members before extraction.
    with tarfile.open(archive) as stream:
        stream.extractall(base / 'hosted')
    package = base / 'hosted/submission-v1'
    subprocess.run([sys.executable, '-m', 'scripts.evaluate', f'--submission={package}',
                    f'--output={output}', f'--save-outputs={output.with_name("final_outputs.jsonl")}'],
                   cwd=ROOT, check=True)
    result = json.loads(output.read_text())
    expected = json.loads(CARD.read_text())['selected']
    if result['summary']['num_problems'] != 638:
        raise ValueError('Incomplete hosted-package evaluation')
    if abs(100*result['summary']['final_score']-expected['score_percent']) > 1e-8:
        raise ValueError('Hosted-package score does not reproduce the saved result')
    if result['budget']['total_flops'] != expected['train_flops']:
        raise ValueError('Hosted-package compute does not reproduce the saved ledger')


def tiny_runner(base, output):
    attempt = base.parent.name
    checkout = Path(os.environ['KUMA_HOME_ROOT']) / 'checkouts' / (attempt+'-runner')
    environment = Path(os.environ['KUMA_RUN_ROOT']) / 'environments' / attempt
    if checkout.exists() or environment.exists():
        raise FileExistsError('Standalone smoke checkout/environment must be fresh')
    environment.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['git', 'clone', '--no-hardlinks', str(ROOT), str(checkout)], check=True)
    commit = git('rev-parse', 'HEAD')
    actual = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=checkout, text=True).strip()
    if actual != commit:
        raise ValueError('Standalone runner source differs from recorded source')
    # Its own frozen environment: no uv sync or writes to the recorder/shared env.
    subprocess.run(['uv', 'venv', '--python', sys.executable, str(environment)], check=True)
    (checkout / '.venv').symlink_to(environment, target_is_directory=True)
    env = dict(os.environ, UV_PROJECT_ENVIRONMENT='.venv', UV_PYTHON=sys.executable,
               REPRO_SCALE='tiny', NPROC='1', NANOCHAT_BASE_DIR=str(base),
               OUT=str(base / 'runner-package'), WANDB_RUN=attempt+'-runner')
    env.pop('DRY_RUN', None)
    subprocess.run(['bash', 'runs/experiment.sh'], cwd=checkout, env=env, check=True)
    tracked = git('ls-files', '-z').split('\0')
    for relative in filter(None, tracked):
        if digest(ROOT / relative) != digest(checkout / relative):
            raise ValueError('Standalone source drift: '+relative)
    metrics = list((checkout / 'results').glob('*.json'))
    if len(metrics) != 1:
        raise ValueError('Expected one saved tiny-runner evaluation')
    result = json.loads(metrics[0].read_text())
    if result['summary']['num_problems'] != 638:
        raise ValueError('Tiny runner did not complete full evaluation')
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(metrics[0], output.with_name('tiny_evaluation.json'))
    write_json(output, {'status': 'executed', 'diagnostic_only': True,
                       'source_commit': commit, 'checkout': str(checkout),
                       'isolated_environment': str(environment), 'REPRO_SCALE': 'tiny',
                       'package': str(base / 'runner-package'),
                       'limits': 'Fresh small-scale runner test, not a full-size training replicate or candidate.'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('hosted-eval', 'tiny-runner'))
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    base = Path(os.environ['NANOCHAT_BASE_DIR'])
    (evaluate_hosted if args.action == 'hosted-eval' else tiny_runner)(base, args.output)


if __name__ == '__main__':
    main()
