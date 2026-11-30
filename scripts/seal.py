"""Seal the committed scientific inputs before feature extraction or scoring."""
import datetime,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'results/started.json').exists():raise RuntimeError('Study already started')
paths=['PROTOCOL.md','requirements-lock.txt','data/input-identity.json','data/image-manifest.json']
paths += [str(p.relative_to(ROOT))for folder in ['src','scripts','tests','vendor']for p in (ROOT/folder).rglob('*')if p.is_file()and '__pycache__'not in p.parts]
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
files=[]
for name in sorted(paths):
 data=(ROOT/name).read_bytes();committed=subprocess.check_output(['git','show',head+':'+name],cwd=ROOT);assert data==committed,name
 files.append({'path':name,'sha256':hashlib.sha256(data).hexdigest()})
record={'sealed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'input_commit':head,'files':files,'scored_run_before_seal':False}
with (ROOT/'results/freeze.json').open('x')as stream:json.dump(record,stream,indent=2);stream.write('\n')
print('Sealed',len(files),'files at',head)
