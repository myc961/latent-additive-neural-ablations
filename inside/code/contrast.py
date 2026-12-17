"""Matched descriptive diagnostics. No new fitting and no use of test outcomes to select checkpoints."""
from collections import defaultdict
from aggregate import MEASURES,load,export,SHORT
from follow_summary import NEW,design,groups
from pathlib import Path
from statistics import fmean
import argparse, math
def bykey(ledger):
    index={}
    for r in ledger:
        if r['view']!='active':continue
        k=(r['mode'],r['unit'],int(r['seed']),int(r['draw']),r['name'])
        assert k not in index
        index[k]=r
    return index
def both(rows1,rows2):
    return [dict(r,mode='main')for r in rows1]+list(rows2)
def slice_deltas(ledger,token='pooled'):
    """Equal-weight change over individual directions, separately for both seed sets."""
    ag=bykey(ledger)
    units=sorted({k[1]for k in ag})
    assert len(units)==12
    seeds=tuple(sorted({k[2]for k in ag}))
    trials=[('pooled',seeds),('first',tuple(SHORT)),('confirm',NEW)] if token=='pooled' else [(token,seeds)]
    tasks=[('Flat','Base'),('Flat','Null0'),('Flat','Permute'),('Flat','Decile'),('Decile','Random'),
           ('PathGate','Base'),('PathGate','EqualGate')]
    out=[]
    for phase,sel in trials:
        for arm,base in tasks:
            for u in units:
                main=[ag['main',u,s,0,arm]for s in sel]
                ref=[ag['main',u,s,0,base]for s in sel]
                assert len({r['truth']for r in main+ref})==1
                row=dict(subset=phase,arm=arm,reference=base,unit=u,panel=main[0]['panel'],target=main[0]['target'],n=len(sel))
                for m in MEASURES:
                    dv=[float(x[m])-float(y[m])for x,y in zip(main,ref)]
                    row[m+'_arm']=fmean(float(x[m])for x in main)
                    row[m+'_ref']=fmean(float(x[m])for x in ref)
                    row[m+'_delta']=fmean(dv)
                    row[m+'_wins']=sum((z<0 if m=='mae'else z>0)for z in dv)
                out.append(row)
    return out
def matched(section,ordinary,thin):
    """Within each seed & direction, subtract the two gains. Equal-weight draws before summaries."""
    orig=bykey([dict(r,mode='main')for r in ordinary])
    cur=bykey(thin)
    units=sorted({k[1]for k in orig})
    tasks=[(n,'Base') for n in design(section)]
    if section=='thinfirst':
        tasks+=[('Flat',c)for c in ('Permute','Null0','Decile')]
    else:tasks.append(('PathGate','EqualGate'))
    allrows=[];blocks=[]
    for arm,base in tasks:
        for side in ('head','back'):
            for u in units:
                for s in sorted(SHORT):
                    x=orig['main',u,s,0,arm]
                    r=orig['main',u,s,0,base]
                    ys=[cur[side,u,s,d,arm]for d in (1103,1217)]
                    rs=[cur[side,u,s,d,base]for d in (1103,1217)]
                    assert len({v['truth']for v in [x,r,*ys,*rs]})==1
                    z=dict(side=side,arm=arm,reference=base,unit=u,panel=x['panel'],target=x['target'],seed=s,n_draws=2)
                    for m in MEASURES:
                        z['initial_'+m]=float(x[m])-float(r[m])
                        z['reduced_'+m]=fmean(float(a[m])-float(b[m])for a,b in zip(ys,rs))
                        z['difference_'+m]=z['reduced_'+m]-z['initial_'+m]
                    allrows.append(z)
            a=[r for r in allrows if (r['arm'],r['reference'],r['side'])==(arm,base,side)]
            assert len(a)==36
            for dimension in ('all','seed','unit','panel','target'):
                for label in sorted({x.get(dimension,'all')for x in a}):
                    batch=[x for x in a if x.get(dimension,'all')==label]
                    rec=dict(side=side,arm=arm,reference=base,dimension=dimension,group=label,n_seeds_and_units=len(batch))
                    for m in MEASURES:
                        for t in ('initial','reduced','difference'):
                            key=t+'_'+m;rec[key]=fmean(x[key]for x in batch)
                        assert abs(rec['difference_'+m]+rec['initial_'+m]-rec['reduced_'+m])<1.e-10
                    blocks.append(rec)
    return allrows,blocks
def save(root,section):
    folder=root/section
    initial=load(root/'first/cases.csv.gz');extra=load(folder/'cases.csv.gz')
    if section=='confirm':
        export(folder/'directions.csv',slice_deltas(both(initial,extra)))
    elif section=='first':
        export(folder/'directions.csv',slice_deltas(both(initial,[]),'first'))
    else:
        for n,r in zip(('volume.csv','volume-groups.csv'),matched(section,initial,extra)):export(folder/n,r)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True)
    ap.add_argument('--section',choices=['first','confirm','thinfirst','thinpath'],required=True)
    a=ap.parse_args();save(a.input,a.section)
