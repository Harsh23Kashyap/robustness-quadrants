"""Replay sealed inputs in a fresh directory without overwriting the first study."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    original=(ROOT/'results/study.json').read_bytes()
    expected=json.loads(original)
    freeze=json.loads((ROOT/'results/freeze.json').read_text())
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    log=ROOT/'analysis'/('reproduction-'+stamp+'.log')
    with tempfile.TemporaryDirectory(prefix='robustness-replay-') as temporary:
        work=Path(temporary)
        for row in freeze['files']:
            source=ROOT/row['path'];target=work/row['path']
            assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256']
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target)
        (work/'results').mkdir();(work/'analysis').mkdir()
        shutil.copyfile(ROOT/'results/freeze.json',work/'results/freeze.json')
        (work/'sources').symlink_to((ROOT/'sources').resolve(),target_is_directory=True)
        environment=dict(os.environ);environment['PYTORCH_MPS_FAST_MATH']='0'
        with log.open('x') as output:
            subprocess.run([sys.executable,str(work/'scripts/run.py')],cwd=work,env=environment,stdout=output,stderr=subprocess.STDOUT,check=True)
            subprocess.run([sys.executable,str(work/'scripts/validate.py')],cwd=work,env=environment,stdout=output,stderr=subprocess.STDOUT,check=True)
        fresh=json.loads((work/'results/study.json').read_text())
        assert fresh['records']==expected['records'],'Fresh head records differ'
        for key in ['test_ids','test_y','test_g','val_ids','val_y','val_g','train_group_counts']:
            assert fresh[key]==expected[key],key
        check=json.loads((work/'results/validation.json').read_text())
        assert check['status']=='passed'
        assert (ROOT/'results/study.json').read_bytes()==original,'Original study changed'
        report={'recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'status':'passed','scientific_input_commit':freeze['input_commit'],
                'original_study_sha256':hashlib.sha256(original).hexdigest(),
                'fresh_study_sha256':hashlib.sha256((work/'results/study.json').read_bytes()).hexdigest(),
                'all_five_head_records_exactly_equal':True,'original_outputs_preserved':True,
                'independent_validation':'passed','replay_elapsed_seconds':fresh['seconds'],
                'scope':'Fresh actual-image extraction and all five head fits; shared read-only acquired source/assets, new output directory. Container timestamps/runtime fields are not compared as scientific outcomes.'}
    target=ROOT/'analysis'/('reproduction-'+stamp+'.json')
    with target.open('x')as stream:json.dump(report,stream,indent=2);stream.write('\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
