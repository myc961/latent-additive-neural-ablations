"""Metrics visible during training. A lower loss or an early stop alone is not proof of convergence."""
from collections import defaultdict
from aggregate import load,export
from pathlib import Path
import csv,gzip,math,argparse,statistics as st
def validate(root,mode,cases):
    # Validate every recorded step, including step 0 and trajectory aliases.
    groups=defaultdict(list);curves={};end={}
    first=int(mode in ('first','confirm','thinfirst','thinpath'))
    for c in cases:
        if 'trace' not in c or len(c['trace'])!=24:continue
        if c['view']!=('selected'if mode=='retained'else 'active'):continue
        cap=int(c.get('last')or c['cap'])
        groups[(c['trace'],cap)].append(c)
        end[c['trace']]=max(end.get(c['trace'],0),cap)
    assert groups
    summary=defaultdict(list);rows=0;seen=set()
    def process(tag,logs):
        if tag is None:return
        assert tag not in seen and tag in end and logs[-1][0]==end[tag],(tag,logs[-1][0],end.get(tag))
        seen.add(tag)
        for cap in budgets[tag]:
            chunk=logs[:cap+1-first]
            assert len(chunk)==cap+1-first
            best=min(chunk,key=lambda r:r[2])
            for c in groups[tag,cap]:
                i=int(c['selected'])
                assert best[0]==i and math.isclose(best[2],float(c['validation']),abs_tol=1e-9), (tag,i,best,c['validation'])
                assert math.isfinite(float(c['ate_pearson']))
                if first:
                    assert (cap>=5 and (cap==2500 or cap-i==50)),(tag,cap,i)
                summary[c['mode'],c['phase'],c['name']].append(
                    (i,cap,chunk[0][1],chunk[-1][1],chunk[0][2],best[2],chunk[-1][2],
                     chunk[0][3],chunk[-1][3],chunk[i-first][1]))
    budgets=defaultdict(set)
    for tag,cap in groups:budgets[tag].add(cap)
    current=None;logs=[]
    with gzip.open(root/'traces.csv.gz','rt',encoding='utf-8-sig',newline='')as f:
        for a in csv.DictReader(f):
            tag=a['trace']
            if tag!=current:
                process(current,logs);current=tag;logs=[]
            i=int(a['step'])
            assert i==first+len(logs),(mode,tag,i)
            tr,val,obj=map(float,(a['train'],a['val'],a['objective']))
            assert all(math.isfinite(k) and k>=0 for k in (tr,val,obj))
            if a.get('penalty'):
                pen=float(a['penalty'])
                assert pen>=0 and abs(obj-tr-pen)<1e-6
            if a.get('grad_norm'):
                grad=float(a['grad_norm']);assert grad>=0 and math.isfinite(grad)
            logs.append((i,tr,val,obj));rows+=1
    process(current,logs)
    assert set(end)==seen
    summaries=[]
    for (mode0,phase,name),data in sorted(summary.items()):
        sel,length,tr0,tr1,va0,vab,va1,ob0,ob1,trs=zip(*data)
        summaries.append(dict(mode=mode0,phase=phase,name=name,n=len(sel),median_selected=st.median(sel),
                 min_selected=min(sel),max_selected=max(sel),selected_initial=sel.count(first),
                 selected_end=sum(i==k for i,k in zip(sel,length)),median_last=st.median(length),
                 at_limit=length.count(2500)if first else '',early_stopped=len(sel)-length.count(2500)if first else '',
                 train_decreased=sum(y<x for x,y in zip(tr0,tr1)),objective_decreased=sum(y<x for x,y in zip(ob0,ob1)),
                 val_better_than_start=sum(y<x for x,y in zip(va0,vab)),val_after_min_higher=sum(y>x for x,y in zip(vab,va1)),
                 median_train_start=st.median(tr0),median_train_selected=st.median(trs),median_train_end=st.median(tr1),
                 median_val_start=st.median(va0),median_val_selected=st.median(vab),median_val_end=st.median(va1)))
    return summaries,dict(traces=len(seen),records=rows)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--modes',nargs='+',default=['main','first','head','back','retained'])
    args=ap.parse_args();summaries=[]
    for mode in args.modes:
        directory=args.input/mode
        summary,n=validate(directory,mode,load(directory/'cases.csv.gz'));summaries+=summary
        print(mode,n,'verified')
    export(args.out,summaries)
