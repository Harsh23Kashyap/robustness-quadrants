"""Keep frozen study checks separate from reviewed presentation-source changes."""
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def digest(data):return hashlib.sha256(data).hexdigest()
def numbers(data):
 text=re.sub(rb'https?://[^\s)]+',b'',data)
 text=re.sub(rb'\bzero\b',b'0',text,flags=re.I)
 return re.findall(rb'\d+(?:\.\d+)?',text)
def main():
 record=json.loads((ROOT/'presentation/source-copy-edits.json').read_text());baseline=record['baseline']
 present=subprocess.run(['git','cat-file','-e',baseline+'^{commit}'],cwd=ROOT,capture_output=True)
 if present.returncode:subprocess.run(['git','fetch','--depth=1','origin',baseline],cwd=ROOT,check=True)
 changed=set(git('diff','--name-only',baseline,'HEAD').decode().splitlines())
 allowed=set(record['files'])|{'presentation/copy_edit.py','presentation/check_copy_inputs.py','presentation/source-copy-edits.json',record['workflow']}
 assert changed<=allowed, 'Unreviewed changes: '+repr(changed-allowed)
 for name,checks in record['files'].items():
  assert name.endswith(('.md','.html')),name
  before=git('show',baseline+':'+name);after=(ROOT/name).read_bytes()
  assert digest(before)==checks['before'] and digest(after)==checks['after'],name
  assert numbers(before)==numbers(after),name
 # These are documentation and page-copy edits. Leave the reviewed wording in place;
 # the scientific validators read the sealed inputs and retained results separately.
 print(json.dumps({'baseline':baseline,'reviewed_copy_sources':len(record['files']),'other_original_files_changed':0,'scientific_inputs_restored':False}))
if __name__=='__main__':main()
