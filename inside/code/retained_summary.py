"""Summarise matched reduced-sample experiments, including all controls."""
from collections import Counter,defaultdict
import argparse
from pathlib import Path
import statistics as st
from aggregate import load,export,MEASURES,block_mean
ELIGIBLE=('ByBatch','Precision','Always','Support','Half','Decile','Flat','Permute','Random','Individual','LeaveOne')
VIEWS=('selected','same_step','disabled','same_disabled','old')
def summarise(rr):
    buckets=defaultdict(dict); long=[]; summary=[];blocks=[]
    assert len(rr)==1584*len(VIEWS)
    for r in rr:
        k=(r['mode'],r['name'],r['seed'],r['draw'],r['unit'])
        assert r['view'] in VIEWS and r['view'] not in buckets[k]
        buckets[k][r['view']]=r
    grouped=defaultdict(list)
    for (mode,name,seed,draw,u),x in sorted(buckets.items()):
        assert set(x)==set(VIEWS)
        sel,same,off,sameoff,old=[x[q]for q in VIEWS]
        assert same['selected']==sameoff['selected']==old['selected'] and sel['selected']==off['selected']
        assert len({v['truth'] for v in x.values()})==1
        assert len({v['trace'] for v in (sel,same,off,sameoff)})==1
        if sel['selected']==same['selected']:
            assert sel['prediction']==same['prediction'] and off['prediction']==sameoff['prediction']
        for m in MEASURES:
            a,b,c,d,e=[float(x[q][m])for q in VIEWS]
            row=dict(mode=mode,name=name,seed=seed,draw=draw,unit=u,metric=m,prior_step=old['selected'],new_step=sel['selected'],
                     old=e,selected=a,at_old_step=b,delta=a-e,aligned_delta=b-e,selection_shift=a-b,
                     pathway_delta=a-c,aligned_pathway_delta=b-d)
            long.append(row);grouped[mode,name,m].append(row)
    assert set(grouped)=={(m,a,b)for m in ('head','back')for a in ELIGIBLE for b in MEASURES}
    for (mode,name,m),pairs in sorted(grouped.items()):
        assert len(pairs)==72 and sorted(Counter(v['unit']for v in pairs).values())==[6]*12
        assert Counter(v['seed'] for v in pairs)=={k:24 for k in ('42','314','2718')}
        assert Counter(v['draw'] for v in pairs)=={'1103':36,'1217':36}
        ag=dict(mode=mode,name=name,metric=m,n=len(pairs),step_changed=sum(r['prior_step']!=r['new_step'] for r in pairs))
        for k in ('old','selected','at_old_step','delta','aligned_delta','selection_shift','pathway_delta','aligned_pathway_delta'):
            ag[k]=st.fmean(v[k] for v in pairs)
        for group in ('unit','seed','draw'):
            for k in ('delta','aligned_delta'):
                by=block_mean([v[group] for v in pairs],[v[k] for v in pairs])
                ag[group+'_'+k+'_positive']=sum(v>0 for v in by.values())
                ag[group+'_'+k+'_sd']=st.stdev(by.values())
                for item,val in sorted(by.items()):
                    blocks.append(dict(mode=mode,name=name,metric=m,estimand=k,group=group,item=item,value=val))
        assert abs(ag['aligned_delta']+ag['selection_shift']-ag['delta'])<1.e-12
        summary.append(ag)
    return summary,long,blocks
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();result=summarise(load(a.input/'cases.csv.gz'))
    for n,values in zip(('summary.csv','paired.csv.gz','blocks.csv.gz'),result):export(a.output/n,values)
    print('Retained summary',list(map(len,result)))
