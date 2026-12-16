"""Download the submitted archive anonymously and verify SHA256 before publishing it."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from urllib.request import urlopen

from scripts.verify_submission import CARD, digest


def download(destination, package=None, opener=urlopen):
    package = package or json.loads(CARD.read_text())['package']
    destination = Path(destination)
    if destination.exists():
        if destination.stat().st_size == package['bytes'] and digest(destination) == package['sha256']:
            return destination
        raise FileExistsError('Existing destination has a different checksum; choose a new path')
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + '.part')
    created = False
    try:
        with temporary.open('xb') as output:
            created = True
            checksum, total = hashlib.sha256(), 0
            with opener(package['download_url'], timeout=60) as response:
                for block in iter(lambda: response.read(8 * 1024 * 1024), b''):
                    total += len(block)
                    if total > package['bytes']:
                        raise ValueError('Download exceeds the expected archive size')
                    checksum.update(block)
                    output.write(block)
            output.flush()
            os.fsync(output.fileno())
        if total != package['bytes'] or checksum.hexdigest() != package['sha256']:
            raise ValueError('Download checksum/size mismatch; archive was not accepted')
        # Refuse to overwrite an existing file even if another process created it.
        os.link(temporary, destination)
        return destination
    finally:
        if created:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, default=Path('submission-v1.tar'))
    args = parser.parse_args()
    print(f'Verified archive: {download(args.destination)}')


if __name__ == '__main__':
    main()
