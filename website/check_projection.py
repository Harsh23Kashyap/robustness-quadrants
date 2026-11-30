"""Check every browser row and displayed aggregate against the retained study."""
import hashlib
import json
from pathlib import Path
import math

ROOT=Path(__file__).resolve().parents[1]


def measure(pred,y,g,counts):
    acc=[sum(p==truth for p,truth,group in zip(pred,y,g)if group==k)/g.count(k)for k in range(4)]
    total=sum(counts)
    return {'group_accuracy':acc,'worst':min(acc),'adjusted':sum(a*n/total for a,n in zip(acc,counts)),
            'uniform':sum(p==truth for p,truth in zip(pred,y))/len(y)}


def same(left,right):
    for key in left:
        if isinstance(left[key],list):assert all(math.isclose(a,b,abs_tol=1e-12,rel_tol=0)for a,b in zip(left[key],right[key]))
        else:assert math.isclose(left[key],right[key],abs_tol=1e-12,rel_tol=0)


def main():
    raw=(ROOT/'results/study.json').read_bytes();study=json.loads(raw)
    proof=json.loads((ROOT/'results/validation.json').read_text())
    web=json.loads((ROOT/'website/dist/data.json').read_text())
    assert web['study_sha256']==proof['study_sha256']==hashlib.sha256(raw).hexdigest()
    assert proof['status']=='passed'and web['schema']=='robustness-quadrants-web-v1'
    assert web['target_met']==proof['engineering_target_met']
    for key in ['test_ids','test_y','test_g','train_group_counts']:
        assert web[key]==study[key],key
    assert len(web['test_ids'])==5794 and len(set(web['test_ids']))==5794
    assert web['test_group_counts']==[2255,2255,642,642]
    assert len(web['records'])==5
    for original,row in zip(study['records'],web['records']):
        assert row['seed']==original['seed']
        assert row['validation_floor']==original['validation_floor'] and row['native_c']==original['native']['c']
        for name,method in row['methods'].items():
            source=original['methods'][name]
            for key in ['metrics','mixtures','predictions']:assert method[key]==source[key],(name,key)
            assert method['selected']==source.get('selected')
            assert len(method['predictions'])==5794 and set(method['predictions'])<={0,1}
            checked=measure(method['predictions'],web['test_y'],web['test_g'],web['train_group_counts'])
            same(checked,method['metrics'])
            total=sum(web['train_group_counts']);prior=[sum(web['train_group_counts'][:2])/total,sum(web['train_group_counts'][2:])/total]
            for scenario in method['mixtures']:
                r=scenario['correlation'];expected=sum(prior[g//2]*(r if g//2==g%2 else 1-r)*checked['group_accuracy'][g]for g in range(4))
                assert math.isclose(expected,scenario['accuracy'],abs_tol=1e-12,rel_tol=0)
        for key in ['control_candidates','adaptive_candidates']:
            assert len(row['candidates'][key])==35
            for source,candidate in zip(original[key],row['candidates'][key]):
                assert candidate=={k:source[k]for k in ['id','metrics','order','c']+(['power']if key=='control_candidates'else['steps','mass'])}
    assert web['means']==proof['means']
    for name,metrics in web['means'].items():
        actual={key:sum(row['methods'][name]['metrics'][key]for row in web['records'])/5 for key in ['worst','adjusted','uniform']}
        same(actual,metrics)
    assert web['input_commit']==json.loads((ROOT/'results/freeze.json').read_text())['input_commit']
    print('All 5 repeats, 5794 paired rows, 350 candidates, displayed metrics and scenario points match retained results')


if __name__=='__main__':main()
