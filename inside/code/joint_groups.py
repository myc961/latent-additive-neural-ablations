"""Aggregate paired joint-training results without using predictions from any fine-tuning run."""
import argparse
from pathlib import Path
from collections import defaultdict
from statistics import fmean
from aggregate import load,export,MEASURES
from follow_summary import NEW
from aggregate import SHORT
if not __debug__:raise RuntimeError('Keep assertions enabled.')
def summarize(data):
    byname=defaultdict(dict)
    folds={q['unit']:q for q in load(data/'folds.csv')}
    seeds=tuple(SHORT)+tuple(NEW)
    assert len(set(seeds))==6 and len(folds)==12
    for section,group in [('first',SHORT),('confirm',NEW)]:
        for r in load(data/section/'cases.csv.gz'):
            if r['view']!='active':continue
            u,s=r['unit'],int(r['seed'])
            assert s in group and int(r['draw'])==0
            assert r['truth']==folds[u]['truth']
            assert (r['target'],r['panel'])==(folds[u]['target'],folds[u]['panel'])
            table=byname[r['name']]
            assert (u,s)not in table
            table[u,s]=r
    reference=byname.pop('Base')
    assert len(byname)==20 and set(reference)=={(unit,seed)for unit in folds for seed in seeds}
    groups=[('all','all',sorted(reference))]
    for i in range(1,5):
        units=[k for k in sorted(folds)if int(folds[k]['panel'])==i]
        assert len(units)==3 and len({folds[u]['atoms']for u in units})==1
        groups.append(('panel',str(i),[(u,s)for u in units for s in seeds]))
        for u in units:groups.append(('direction',u,[(u,s)for s in seeds]))
    summary=[]
    for n,arm in sorted(byname.items()):
        assert set(arm)==set(reference)
        for scope,key,items in groups:
            sample=folds[items[0][0]]
            row=dict(arm=n,scope=scope,key=key,n=len(items),panel=sample['panel'] if scope!='all'else '',
                     triplet=sample['atoms'] if scope!='all'else '',target=sample['target'] if scope=='direction'else '')
            for field in MEASURES:
                x=[float(arm[k][field])for k in items]
                y=[float(reference[k][field])for k in items]
                delta=[a-b for a,b in zip(x,y)]
                row[field+'_base']=fmean(y)
                row[field]=fmean(x)
                row[field+'_delta']=fmean(delta)
                row[field+'_wins']=sum((d<0 if field=='mae'else d>0)for d in delta)
            summary.append(row)
    assert len(summary)==340
    return summary
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    rows=summarize(args.input);export(args.out,rows)
    print('Combined mean, four triplets and twelve directions for each branch and equal-weight control:',len(rows))
