"""Compatibility entry point advertised by runs/experiment.sh; CPU dry-run only."""
import json
from scripts.verify_submission import check_runner

if __name__ == '__main__':
    print(json.dumps(check_runner(), indent=2))
