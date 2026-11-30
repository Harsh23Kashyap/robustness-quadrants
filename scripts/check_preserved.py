"""Check preserved scientific identities without claiming a new image-model run."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
freeze=json.loads((ROOT/'results/freeze.json').read_text())
for row in freeze['files']:
    assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256'],row['path']
started=json.loads((ROOT/'results/started.json').read_text())
assert freeze['sealed_at']<started['started']
proof=json.loads((ROOT/'results/validation.json').read_text())
assert proof['status']=='passed'and proof['records']==5
assert hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest()==proof['study_sha256']
assert not (ROOT/'results/failure.json').exists()
print('All17sealed inputs and first-study/validation identities preserved; this is not fresh MPS inference')
