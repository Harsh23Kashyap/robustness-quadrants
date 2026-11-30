"""Verify the selected DFR bodies against their exact licensed release."""
import ast
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
origin=json.loads((ROOT/'vendor/dfr/ORIGIN.json').read_text())
path=ROOT/origin['source_path']
if not path.exists():
    url='https://raw.githubusercontent.com/izmailovpavel/spurious_feature_learning/'+origin['commit']+'/dfr_evaluate_spurious.py'
    response=urllib.request.urlopen(url,timeout=40)
    raw=response.read();assert hashlib.sha256(raw).hexdigest()==origin['source_sha256']
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:stream.write(raw)
assert hashlib.sha256(path.read_bytes()).hexdigest()==origin['source_sha256']
selected=ast.parse((ROOT/'vendor/dfr/native.py').read_text())
original=ast.parse(path.read_text())
for name in origin['functions']:
    a=next(n for n in original.body if isinstance(n,ast.FunctionDef)and n.name==name)
    b=next(n for n in selected.body if isinstance(n,ast.FunctionDef)and n.name==name)
    assert ast.dump(a)==ast.dump(b),name
print('Both selected native DFR function bodies match the pinned upstream source')
