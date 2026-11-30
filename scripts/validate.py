"""Reconstruct saved logits, selections and group measures without producer imports."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CS=[1.,.7,.3,.1,.07,.03,.01]


def infer(head, x):
    coef=np.asarray(head['coef'],dtype=float)
    assert coef.shape==(2048,) and np.isfinite(coef).all()
    assert np.isfinite(head['intercept'])
    return (np.einsum('ij,j->i',x.astype(float),coef)+head['intercept']>0).astype(int)


def measure(pred, y, g, weights):
    acc=np.array([np.count_nonzero((pred==y)&(g==k))/np.count_nonzero(g==k)for k in range(4)])
    return {'group_accuracy':acc.tolist(),'worst':float(acc.min()),
            'adjusted':float(sum(a*w for a,w in zip(acc,weights))),
            'uniform':float(np.count_nonzero(pred==y)/len(y))}


def same_metrics(left,right):
    for key in ['worst','adjusted','uniform','group_accuracy']:
        assert np.allclose(left[key],right[key],atol=1e-12,rtol=0),key


def winner(rows,floor):
    allowed=[r for r in rows if r['metrics']['adjusted']>=floor-.02]
    if not allowed:return None
    return sorted(allowed,key=lambda r:(-r['metrics']['worst'],-r['metrics']['adjusted'],r['order']))[0]['id']


def main():
    started=json.loads((ROOT/'results/started.json').read_text())
    freeze=json.loads((ROOT/'results/freeze.json').read_text())
    assert freeze['sealed_at']<=started['started']
    for row in freeze['files']:
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
    origin=json.loads((ROOT/'vendor/dfr/ORIGIN.json').read_text())
    source=ROOT/origin['source_path']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==origin['source_sha256']
    for name in origin['functions']:
        original=next(n for n in ast.parse(source.read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name)
        selected=next(n for n in ast.parse((ROOT/'vendor/dfr/native.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name)
        assert ast.dump(original)==ast.dump(selected)
    for image in json.loads((ROOT/'data/image-manifest.json').read_text()):
        path=ROOT/'sources/data/waterbirds'/image['path']
        with path.open('rb')as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==image['sha256']
        assert path.stat().st_size==image['bytes']
    payload=(ROOT/'results/study.json').read_bytes();study=json.loads(payload)
    f=ROOT/'analysis/features.npz'
    with f.open('rb')as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==study['features_sha256']
    arrays=np.load(f,allow_pickle=False)
    with (ROOT/'sources/data/waterbirds/metadata.csv').open(newline='')as stream:
        metadata=list(csv.DictReader(stream))
    for split,code in [('val',1),('test',2)]:
        ids=[i for i,r in enumerate(metadata)if int(r['split'])==code]
        assert arrays[split+'_ids'].tolist()==study[split+'_ids']==ids
        for key,label in [('y',lambda r:int(r['y'])),('g',lambda r:2*int(r['y'])+int(r['place']))]:
            expected=[label(metadata[i])for i in ids]
            assert arrays[split+'_'+key].tolist()==study[split+'_'+key]==expected
        assert arrays[split+'_x'].shape==(len(ids),2048)
        assert np.isfinite(arrays[split+'_x']).all()
    counts=np.bincount([2*int(r['y'])+int(r['place'])for r in metadata if r['split']=='0'],minlength=4)
    assert counts.tolist()==study['train_group_counts']==arrays['train_group_counts'].tolist()
    weights=counts/counts.sum()
    assert [r['seed']for r in study['records']]==list(range(20261130,20261135))
    vx,vy,vg=(arrays['val_'+key]for key in ['x','y','g'])
    tx,ty,tg=(arrays['test_'+key]for key in ['x','y','g'])
    summaries={m:[]for m in ['erm','dfr','weighted','adaptive']}
    for record in study['records']:
        order=np.arange(len(vx));np.random.RandomState(record['seed']).shuffle(order)
        tune,fit=order[:len(order)//2],order[len(order)//2:]
        assert record['fit_ids']==arrays['val_ids'][fit].tolist()
        assert record['tune_ids']==arrays['val_ids'][tune].tolist()
        assert not set(record['fit_ids'])&set(record['tune_ids'])
        native=record['native'];assert native['fit']==fit.tolist()and native['tune']==tune.tolist()
        assert [r['c']for r in native['tuning']]==CS
        worst=[]
        for row in native['tuning']:
            pred=infer(row['head'],vx[tune]);assert pred.tolist()==row['prediction']
            worst.append(measure(pred,vy[tune],vg[tune],weights)['worst'])
        assert native['c']==CS[int(np.argmax(worst))]
        assert len(native['bagged_heads'])==20
        assert np.allclose(np.mean([h['coef']for h in native['bagged_heads']],axis=0),native['head']['coef'],atol=1e-12,rtol=0)
        assert abs(np.mean([h['intercept']for h in native['bagged_heads']])-native['head']['intercept'])<1e-10
        floor=measure(np.array(next(r for r in native['tuning']if r['c']==native['c'])['prediction']),vy[tune],vg[tune],weights)['adjusted']
        assert abs(record['validation_floor']-floor)<1e-12
        for kind,key in [('weighted','control_candidates'),('adaptive','adaptive_candidates')]:
            candidates=record[key];assert len(candidates)==35
            assert [r['order']for r in candidates]==list(range(35))
            expected_ids=([f'power-{p}/c-{c}'for p in range(5)for c in range(7)]if kind=='weighted'else[f'c-{c}/step-{s}'for c in range(7)for s in range(1,6)])
            assert [r['id']for r in candidates]==expected_ids
            for candidate in candidates:
                same_metrics(measure(infer(candidate['head'],vx[tune]),vy[tune],vg[tune],weights),candidate['metrics'])
            selected=winner(candidates,floor)
            assert record['methods'][kind]['selected']==selected
            if selected is None:assert record['methods'][kind]['head']==native['head']
        for ci in range(7):
            assert record['control_candidates'][14+ci]['head']==record['adaptive_candidates'][5*ci]['head']
        for name,row in record['methods'].items():
            pred=infer(row['head'],tx);assert pred.tolist()==row['predictions']
            checked=measure(pred,ty,tg,weights);same_metrics(checked,row['metrics'])
            if name=='dfr':assert pred.tolist()==native['test_prediction']
            assert [m['correlation']for m in row['mixtures']]==[.05,.25,.5,.75,.95]
            prior=weights.reshape(2,2).sum(axis=1)
            for m in row['mixtures']:
                r=m['correlation'];expected=sum(prior[y]*(r if p==y else 1-r)*checked['group_accuracy'][2*y+p]for y in range(2)for p in range(2))
                assert abs(expected-m['accuracy'])<1e-12
            summaries[name].append(checked)
    mean={name:{k:float(np.mean([r[k]for r in rows]))for k in ['worst','adjusted','uniform']}for name,rows in summaries.items()}
    target=(mean['adaptive']['worst']-mean['dfr']['worst']>=.02 and mean['adaptive']['adjusted']>=mean['dfr']['adjusted']-.02 and mean['adaptive']['worst']>=mean['weighted']['worst'])
    report={'status':'passed','producer_imports':False,'records':5,'test_rows':len(tx),'val_rows':len(vx),'study_sha256':hashlib.sha256(payload).hexdigest(),'means':mean,'engineering_target_met':target,'scope':'Independent coefficient/logit/selection/metric/mixture reconstruction; exact source-body and sealed-file checks. Does not independently retrain the backbone or prove optimizer convergence.'}
    with (ROOT/'results/validation.json').open('x')as stream:json.dump(report,stream,indent=2);stream.write('\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
