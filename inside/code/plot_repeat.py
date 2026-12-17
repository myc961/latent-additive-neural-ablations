"""Plot real paired checks. Use the first preassigned seed and draw, independent of score."""
import argparse,sys,math,hashlib,gzip,csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from plot_examples import metric,render,find_file,UNIT,load,MET
from follow_summary import design,NEW,BLOCKS
def groups(section):
    if section=='confirm':return [('main',NEW[0],0)]
    return [('head',42,1103),('back',42,1103)]
def subset(section,rows):
    return [v for v in rows if v['unit']==UNIT and v['view']=='active'
         and (v['mode'],int(v['seed']),int(v['draw']))in groups(section)]
def plot(src,folder,section):
    d=src/section
    choices=subset(section,load(d/'cases.csv.gz'))
    assert len({v['trace']for v in choices})>=2
    traces={v['trace']:[]for v in choices}
    with gzip.open(d/'traces.csv.gz','rt',encoding='utf-8-sig',newline='')as f:
        for h in csv.DictReader(f):
            if h['trace'] in traces:
                traces[h['trace']].append([float(h[k])for k in ('step','train','objective','val')])
    with np.load(find_file(d),allow_pickle=False) as f:
        y=f['y'];pred=dict(zip(f['key'],f['p']))
        assert y.shape==(2000,)
    peak=max(np.max(np.abs(y)),max(np.max(np.abs(pred[v['prediction']]))for v in choices))
    lim=math.ceil(peak*1.04*4)/4
    n=0
    for side,seed,draw in groups(section):
        tag='Added seeds   ·   seed '+str(seed) if side=='main'else 'Reduced '+('A'if side=='head'else'B')+'   ·   seed 42   ·   draw 1103'
        sel={v['name']:v for v in choices if v['mode']==side}
        assert set(sel)==set(design(section))|{'Base'}
        sub=folder/section/side;sub.mkdir(exist_ok=True,parents=True)
        for name in design(section):
            if name=='Base':continue
            pair=[]
            for k in ('Base',name):
                r=sel[k];p=pred[r['prediction']]
                assert hashlib.sha256(y.tobytes()).hexdigest()==r['truth']
                assert hashlib.sha256(p.tobytes()).hexdigest()==r['prediction']
                values=metric(y,p)
                assert all(abs(x-float(r[key]))<1.e-10 for x,key in zip(values,MET))
                mat=np.asarray(traces[r['trace']])
                assert np.array_equal(mat[:,0],np.arange(1,int(r['last'])+1))
                assert int(mat[np.argmin(mat[:,3]),0])==int(r['selected'])
                pair.append((r,p,mat,values))
            render(y,'joint',name,pair,sub,'first',lim,comparison=tag)
            n+=1
    print('Paired plots',section,n,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--sections',choices=BLOCKS,nargs='+',default=BLOCKS)
    args=ap.parse_args()
    for section in args.sections:plot(args.input,args.out,section)
