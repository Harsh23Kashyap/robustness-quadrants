"""Project the independently checked study into the browser's measured views."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'website/dist'


def project():
    raw=(ROOT/'results/study.json').read_bytes()
    study=json.loads(raw);validation=json.loads((ROOT/'results/validation.json').read_text())
    assert validation['status']=='passed'
    assert validation['study_sha256']==hashlib.sha256(raw).hexdigest()
    freeze=json.loads((ROOT/'results/freeze.json').read_text())
    for row in freeze['files']:
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
    records=[]
    for row in study['records']:
        methods={name:{'metrics':method['metrics'],'mixtures':method['mixtures'],
                       'selected':method.get('selected'),'predictions':method['predictions']}
                 for name,method in row['methods'].items()}
        candidates={key:[{k:r[k]for k in ['id','metrics','order','c']+(['power']if key=='control_candidates'else['steps','mass'])}for r in row[key]]
                    for key in ['control_candidates','adaptive_candidates']}
        records.append({'seed':row['seed'],'methods':methods,'candidates':candidates,'validation_floor':row['validation_floor'],'native_c':row['native']['c']})
    return {'schema':'robustness-quadrants-web-v1','study_sha256':validation['study_sha256'],
            'input_commit':freeze['input_commit'],'means':validation['means'],
            'target_met':validation['engineering_target_met'],'records':records,
            'test_ids':study['test_ids'],'test_y':study['test_y'],'test_g':study['test_g'],
            'train_group_counts':study['train_group_counts'],
            'test_group_counts':[study['test_g'].count(g)for g in range(4)]}


def main():
    OUT.mkdir(exist_ok=True)
    (OUT/'data.json').write_text(json.dumps(project(),separators=(',',':'))+'\n')
    web=ROOT/'website'
    page=(web/'template.html').read_text().replace('@@CSS@@',(web/'style.css').read_text()).replace('@@EDITOR@@',(web/'editor.html').read_text())
    assert '@@'not in page
    (OUT/'index.html').write_text(page)
    for name in ['app.js','icon.svg']:shutil.copyfile(web/name,OUT/name)
    for name in ['FINDINGS.md','PROTOCOL.md','QUALITY.md','THIRD_PARTY_NOTICES.md']:
        if (ROOT/name).exists():shutil.copyfile(ROOT/name,OUT/name)
    missing='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Robustness Quadrants — page not found</title><style id="ui-page-styles">'+(web/'style.css').read_text()+'</style></head><body><main id="ui-content" class="wrap section"><p>Robustness Quadrants</p><h1>This page is outside the study.</h1><p>The measured results are in the four-group explorer.</p><a class="primary" href="/robustness-quadrants/">Open the explorer</a></main>'+(web/'editor.html').read_text()+'</body></html>'
    (OUT/'404.html').write_text(missing)
    print('Built five retained repeats and',len(project()['test_ids']),'paired test rows')


if __name__=='__main__':main()
