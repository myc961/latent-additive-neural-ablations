"""Independently verify each local prediction vector against its frozen checksum and all five scores."""
from pathlib import Path
from aggregate import MEASURES,load,export
from collections import defaultdict
import argparse,hashlib,json
import numpy as np

def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()

def scores(a,x):
    x=x[None,:]
    def measure(a,x):
        af=a-a.mean(axis=1,keepdims=True)
        xf=x-x.mean(axis=1,keepdims=True)
        corr=(af/np.linalg.norm(af,axis=1,keepdims=True))@(xf/np.linalg.norm(xf)).T
        r2=1.-np.linalg.norm(a-x,axis=1)**2/np.linalg.norm(xf)**2
        return corr.ravel(),r2
    order=np.lexsort((np.arange(x.size),np.abs(x[0])))[-20:]
    return np.column_stack((*measure(a,x),*measure(a[:,order],x[:,order]),np.mean(np.abs(a-x),axis=1)))

def verify_folder(result,mode,folds):
    folder=result/mode
    receipt=json.loads((folder/'scored.json').read_text(encoding='utf-8-sig'))
    cases=defaultdict(list)
    for r in load(folder/'cases.csv.gz'):cases[r['unit']].append(r)
    assert cases.keys()==folds.keys()
    out=[]
    for u,items in sorted(cases.items()):
        source='vectors/'+u+'.npz';path=folder/source
        checksum=hashlib.sha256(path.read_bytes()).hexdigest()
        assert checksum==receipt['files'][source]
        with np.load(path,allow_pickle=False)as doc:
            keys=doc['key'].tolist();pred=doc['p'];y=doc['y'];genes=doc['genes']
        assert pred.shape==(len(keys),2000) and y.shape==genes.shape==(2000,)
        assert len(keys)==len(set(keys)) and np.isfinite(pred).all() and np.isfinite(y).all()
        assert len(set(genes))==2000 and digest(genes)==folds[u]['genes'] and digest(y)==folds[u]['truth']
        assert all(digest(vec)==k for vec,k in zip(pred,keys))
        refs={x:i for i,x in enumerate(keys)}
        assert {r['prediction'] for r in items}==set(keys)
        assert {r['truth'] for r in items}=={digest(y)}
        actual=scores(pred,y)[[refs[r['prediction']]for r in items]]
        reported=np.asarray([[float(r[k])for k in MEASURES]for r in items])
        diff=np.abs(actual-reported)
        assert np.allclose(actual,reported,rtol=0,atol=1.e-10),(u,np.max(diff))
        out.append(dict(scope=mode,unit=u,ledger_rows=len(items),unique_vectors=len(keys),genes=2000,
                        truth=digest(y),vector_file=checksum,**{k+'_max_abs_error':d for k,d in zip(MEASURES,np.max(diff,axis=0))}))
    return out
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--results',type=Path,required=True)
    ap.add_argument('--folds',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--modes',nargs='+',choices=['main','head','back','first','retained','confirm','thinfirst','thinpath'],default=['main','head','back','first','retained'])
    a=ap.parse_args()
    folds={row['unit']:row for row in load(a.folds)}
    assert len(folds)==12
    checks=[]
    for mode in a.modes:
        rows=verify_folder(a.results,mode,folds)
        print(mode,sum(x['ledger_rows']for x in rows),sum(x['unique_vectors']for x in rows),
               max(x[k+'_max_abs_error'] for k in MEASURES for x in rows))
        checks.extend(rows)
    export(a.out,checks)
if __name__=='__main__':main()
