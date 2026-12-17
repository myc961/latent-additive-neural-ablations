"""Score only a finished run against the matching frozen public effect vector."""
import csv, json, argparse, hashlib
from pathlib import Path
import numpy as np
from prepare_fold import digest, reader

MET=('ate_pearson','ate_r2','top20_pearson','top20_r2','mae')
def scores(p,y):
    def m(a,b):
        aa,bb=a-a.mean(),b-b.mean()
        return float((aa@bb)/np.sqrt((aa@aa)*(bb@bb))),float(1.-np.square(a-b).sum()/(bb@bb))
    t=np.argsort(np.abs(y),kind='stable')[-20:]
    rr=(*m(p,y),*m(p[t],y[t]),float(np.abs(p-y).mean()))
    assert np.isfinite(rr).all()
    return dict(zip(MET,rr))

def reference_mean(anchors,w,row,seed):
    if int(seed)!=1905:return np.average(anchors,axis=0,weights=w)
    order=[int(k)for k in row['order_1905'].split(',')]
    assert sorted(order)==list(range(7)) and all(w[i]>=w[j] for i,j in zip(order,order[1:]))
    value=np.zeros(2000,dtype=np.float64)
    for k in order:value+=int(w[k])/int(w.sum())*anchors[k]
    return value
def score(run,release,table):
    r=json.loads((run/'receipt.json').read_text(encoding='utf-8-sig'))
    for k in ('best.pt','predictions.npz','trace.csv'):
        assert hashlib.sha256((run/k).read_bytes()).hexdigest()==r['files'][k]
    logs=reader(run/'trace.csv')
    chosen=logs[int(np.argmin([float(x['val'])for x in logs]))]
    assert int(chosen.get('epoch',chosen.get('step')))==r['selected'] and float(chosen['val'])==r['best']
    row,=[q for q in reader(table) if q['unit']==r['unit']]
    assert row['genes']==r['genes_sha']
    w=np.array(row['test_batch_n'].split(','),dtype='i8')
    assert w.sum()==int(row['target_test']) and np.all(w>=0)
    def mean(x):return np.average(x,axis=0,weights=w)
    with np.load(release/'results/vectors/zero.npz',allow_pickle=False)as f:
        truth=f[r['unit'].split('__',1)[1]+'__truth']
    assert digest(truth)==row['truth']
    with np.load(run/'predictions.npz',allow_pickle=False)as f:
        direct=mean(f['active'])
        if 'anchor' in f:
            pred=reference_mean(f['anchor'],w,row,r['seed'])+mean(f['active']-f['initial'])
        else:pred=reference_mean(f['active'],w,row,r['seed'])
        gap=float(abs(direct-pred).max())
        assert gap<5.e-6 and pred.shape==truth.shape==(2000,)
    return dict(unit=r['unit'],phase=r['phase'],name=r['arm'],seed=r['seed'],selected=r['selected'],
                prediction=digest(pred),truth=digest(truth),max_abs_direct=gap,**scores(pred,truth))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',type=Path,required=True);ap.add_argument('--release',type=Path,required=True)
    ap.add_argument('--table',type=Path,default=Path(__file__).resolve().parents[1]/'data/folds.csv')
    a=ap.parse_args();print(json.dumps(score(a.run,a.release,a.table),indent=2))
