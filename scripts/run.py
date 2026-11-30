"""Run once from sealed inputs and retain every fixed head-selection repeat."""
import contextlib
import datetime
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from features import extract
from heads import native_baseline, metrics, predictions, weighted_candidates, choose, refit


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def verify_inputs():
    freeze=json.loads((ROOT/'results/freeze.json').read_text())
    for row in freeze['files']:
        assert digest(ROOT/row['path'])==row['sha256'],row['path']
    identity=json.loads((ROOT/'data/input-identity.json').read_text())
    for path,key in [('sources/checkpoints/waterbirds-erm-seed1.pt','checkpoint_sha256'),
                     ('sources/data/waterbirds_v1.0.tar.gz','archive_sha256'),
                     ('sources/data/waterbirds/metadata.csv','metadata_sha256')]:
        assert digest(ROOT/path)==identity[key],path
    for image in json.loads((ROOT/'data/image-manifest.json').read_text()):
        path=ROOT/'sources/data/waterbirds'/image['path']
        assert path.stat().st_size==image['bytes'] and digest(path)==image['sha256'],image['path']
    return freeze


def main():
    verify_inputs()
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with (ROOT/'results/started.json').open('x') as stream:
        json.dump({'started':started,'status':'started'},stream)
    beginning=time.perf_counter()
    try:
        arrays,erm,extraction=extract()
        with (ROOT/'analysis/features.npz').open('xb') as stream:
            np.savez(stream,**arrays)
        vx,vy,vg=(arrays['val_'+key] for key in ['x','y','g'])
        tx,ty,tg=(arrays['test_'+key] for key in ['x','y','g'])
        mixture=arrays['train_group_counts']/arrays['train_group_counts'].sum()
        records=[]
        for seed in range(20261130,20261135):
            print('head seed',seed,flush=True)
            native=native_baseline(vx,vy,vg,tx,ty,tg,seed)
            assert predictions(native['head'],tx).tolist()==native['test_prediction']
            fit,tune=np.array(native['fit']),np.array(native['tune'])
            native_tuning=next(row for row in native['tuning'] if row['c']==native['c'])
            floor=metrics(np.array(native_tuning['prediction']),vy[tune],vg[tune],mixture)['adjusted']
            controls,adaptive=weighted_candidates(vx[fit],vy[fit],vg[fit],vx[tune],vy[tune],vg[tune],mixture,seed)
            methods={'erm':{'head':erm},'dfr':{'head':native['head']}}
            for name,candidates,is_adaptive in [('weighted',controls,False),('adaptive',adaptive,True)]:
                selected=choose(candidates,floor)
                if selected is None:
                    methods[name]={'head':native['head'],'selected':None,'fallback':'native_dfr','warnings':[]}
                else:
                    head,notices=refit(selected,vx,vy,vg,mixture,seed,adaptive=is_adaptive)
                    methods[name]={'head':head,'selected':selected['id'],'warnings':notices}
            for method in methods.values():
                predicted=predictions(method['head'],tx)
                method['predictions']=predicted.tolist()
                method['metrics']=metrics(predicted,ty,tg,mixture)
                prior=mixture.reshape(2,2).sum(axis=1)
                method['mixtures']=[{'correlation':r,'accuracy':float(sum(prior[y]*(r if p==y else 1-r)*method['metrics']['group_accuracy'][2*y+p] for y in range(2)for p in range(2)))} for r in [.05,.25,.5,.75,.95]]
            records.append({'seed':seed,'fit_ids':arrays['val_ids'][fit].tolist(),'tune_ids':arrays['val_ids'][tune].tolist(),
                            'native':native,'validation_floor':floor,'control_candidates':controls,
                            'adaptive_candidates':adaptive,'methods':methods})
        output={'schema':'robustness-quadrants-v1','started':started,'feature_extraction':extraction,
                'features_sha256':digest(ROOT/'analysis/features.npz'),'train_group_counts':arrays['train_group_counts'].tolist(),
                'test_ids':arrays['test_ids'].tolist(),'test_y':ty.tolist(),'test_g':tg.tolist(),
                'val_ids':arrays['val_ids'].tolist(),'val_y':vy.tolist(),'val_g':vg.tolist(),'records':records,
                'seconds':time.perf_counter()-beginning}
        with (ROOT/'results/study.json').open('x') as stream:
            json.dump(output,stream,separators=(',',':'));stream.write('\n')
        print('Saved all five head-selection repeats',flush=True)
    except Exception:
        with (ROOT/'results/failure.json').open('x') as stream:
            json.dump({'failed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'traceback':traceback.format_exc()},stream,indent=2)
        raise


if __name__=='__main__':
    main()
