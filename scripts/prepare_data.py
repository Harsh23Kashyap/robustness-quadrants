"""Prepare the public Waterbirds archive without accepting archive links or traversal."""
import csv
import datetime
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'sources/data/waterbirds_v1.0.tar.gz'
DESTINATION = ROOT / 'sources/data/waterbirds'
EXPECTED_BYTES = 489289072


def safe_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name:
        raise ValueError('Unsafe archive member')
    return path


def main():
    if ARCHIVE.stat().st_size != EXPECTED_BYTES:
        raise ValueError('Archive is incomplete')
    if DESTINATION.exists():
        raise FileExistsError('Prepared dataset already exists')
    sha = hashlib.file_digest(ARCHIVE.open('rb'), 'sha256').hexdigest()
    with tarfile.open(ARCHIVE, 'r:gz') as archive:
        members = archive.getmembers()
        names = [str(safe_name(member.name)) for member in members]
        if len(set(names)) != len(names) or len(names) > 20000:
            raise ValueError('Duplicate or excessive archive members')
        if any(not(member.isfile() or member.isdir()) for member in members):
            raise ValueError('Archive contains nonregular members')
        if sum(member.size for member in members) > 8 * 1024**3:
            raise ValueError('Archive expands beyond the preparation bound')
        with tempfile.TemporaryDirectory(dir=ARCHIVE.parent) as temporary:
            staging = Path(temporary)
            archive.extractall(staging, members=members, filter='data')
            metadata = list(staging.rglob('metadata.csv'))
            if len(metadata) != 1:
                raise ValueError('Expected one metadata file')
            base = metadata[0].parent
            with metadata[0].open(newline='') as stream:
                rows = list(csv.DictReader(stream))
            if len(rows) != 11788:
                raise ValueError('Unexpected Waterbirds row count')
            ids = [row['img_filename'] for row in rows]
            if len(set(ids)) != len(ids):
                raise ValueError('Duplicate image rows')
            counts = {}
            for row in rows:
                relative = safe_name(row['img_filename'])
                if not (base / relative).is_file():
                    raise ValueError('Image missing from archive')
                y, place, split = (int(row[key]) for key in ['y', 'place', 'split'])
                if y not in [0, 1] or place not in [0, 1] or split not in [0, 1, 2]:
                    raise ValueError('Invalid metadata label')
                key = f'{split}/{2*y+place}'
                counts[key] = counts.get(key, 0) + 1
            shutil.copytree(base, DESTINATION)
    report = {'recorded_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'archive_sha256': sha, 'archive_bytes': EXPECTED_BYTES,
              'metadata_sha256': hashlib.sha256((DESTINATION/'metadata.csv').read_bytes()).hexdigest(),
              'rows': len(rows), 'split_group_counts': counts,
              'source': 'https://huggingface.co/datasets/pangwei/wilds-waterbirds/resolve/9df26fc8b17c3e54650b0ee634ab2d7804c638f1/waterbirds_v1.0.tar.gz',
              'inference_run': False}
    (ROOT/'analysis/data-preparation.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
