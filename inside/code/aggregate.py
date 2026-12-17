"""Paired descriptive statistics. No scoring-based selection, no independence assumption."""
import argparse, sys, statistics as st, csv, gzip, io, hashlib, json
from collections import defaultdict, Counter
from pathlib import Path
from math import isfinite

PRIMARY=('PathGate80','PathGate400','ByBatch','Precision','Individual','NullFlip','Null0','Always','NullFix',
         'Support','Flat','Permute','LeaveOne','Decile','Random','Half','NullPath','Flip','Tie','Swap')
PREVIOUS=('G80-NoTeacher','G400-NoTeacher')+PRIMARY[2:]
LABELS=('Depth','Guide','DepthShuffle','GuideShuffle')
MEASURES=('ate_pearson','ate_r2','top20_pearson','top20_r2','mae')
SEEDS=(1905,1906,1907,42,314,2718)
SHORT=(42,314,2718)

def load(path):
    path=Path(path)
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def export(dst,arr):
    arr=list(arr);assert len(arr)>0
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(arr[0]),lineterminator='\n')
    w.writeheader();w.writerows(arr)
    blob=f.getvalue().encode('utf-8-sig')
    if str(dst).endswith('.gz'):blob=gzip.compress(blob,compresslevel=6,mtime=0)
    Path(dst).parent.mkdir(parents=True,exist_ok=True)
    Path(dst).write_bytes(blob)
def block_mean(keys,x):
    a=defaultdict(list)
    for k,v in zip(keys,x):a[k].append(v)
    assert all(len(r) for r in a.values())
    return {k:st.fmean(v) for k,v in sorted(a.items())}
def unit_average(keys,x):
    return st.fmean(block_mean([k[0] for k in keys],x).values())
def wins(xs):
    return dict(up=sum(q>0 for q in xs),flat=sum(q==0 for q in xs),down=sum(q<0 for q in xs))
def summarize(cases,mode,subset=False):
    groups=defaultdict(dict)
    for r in cases:
        assert r['mode']==mode
        if subset and int(r['seed']) not in SHORT:continue
        key=(r['unit'],int(r['seed']),int(r['draw']))
        gr=r['phase'],r['name'],r['view']
        assert key not in groups[gr]
        groups[gr][key]=r
    seeds=SHORT if mode!='main' or subset else SEEDS
    baseline=groups['history','Base','active']
    assert len(baseline)==12*len(seeds)*(1 if mode=='main' else 2)
    assert len(set(k[0] for k in baseline))==12
    assert set(k[1] for k in baseline)==set(seeds)
    assert set(k[2] for k in baseline)==({0} if mode=='main' else {1103,1217})
    all_pairs=[];summary=[];detailed=[];metric_rows=[];assess=[]
    for (phase,name,view),g in sorted(list(groups.items())):
        keys=sorted(g)
        a=[g[k] for k in keys]
        label=phase=='label'
        expected={k for k in baseline if not label or k[1] in SHORT}
        assert set(g)==expected,(mode,phase,name,view,len(g),len(expected))
        assert all(r['truth']==baseline[k]['truth'] for k,r in zip(keys,a))
        if view!='active':continue
        cap=int(a[0]['cap']) if phase in ('primary','control','legacy') else ''
        if cap:assert {int(r['cap']) for r in a}=={cap}
        primary=phase=='primary' and name in PRIMARY
        new=phase in ('primary','control','legacy')
        pre=(PREVIOUS[PRIMARY.index(name)] if name in PRIMARY else name)
        rank=PRIMARY.index(name)+1 if name in PRIMARY else ''
        idd=dict(mode='main3' if subset else mode,phase=phase,name=name,prior_rank=rank,
                 n=len(a),seeds=len(set(k[1] for k in keys)),draws=len(set(k[2] for k in keys)),
                 cap=cap,added=int(a[0]['parameters_added']) if new else '')
        refs={'base':('label' if label else 'history','Base','active')}
        if new:
            refs.update(off=('control','Off'+str(cap),'active'),disabled=(phase,name,'disabled'))
            if name.startswith('PathGate'):refs.update(equal=('control','EqualGate'+str(cap),'active'))
            if mode=='main' and (primary or phase=='legacy'):
                refs['former']=('history',pre,'active')
                if phase=='legacy':
                    refs['structure']=('primary',name,'active')
                if name.startswith('PathGate'):refs['inference_equal']=(phase,name,'equal_at_query')
                refs['misaligned']=(phase,name,'displaced')
        def mean(x):return unit_average(keys,x)
        raw={met:mean([float(r[met]) for r in a]) for met in MEASURES}
        for kk in ['panel','target']:
            by=block_mean([r[kk] for r in a],[float(r['ate_pearson']) for r in a])
            raw[kk+'_macro_r']=st.fmean(by.values())
        score0=dict(**idd,**raw)
        master={'primary':'off','legacy':'former'}.get(phase,'base')
        for field in ['base','off','disabled','former','equal','inference_equal','misaligned','structure']:
            score0['delta_'+field]=''
        for field in ['mean_step','selected0','selected_cap','active_changed','median_step','count_step_vs_off',
                      'median_val_delta_off','seed_up','seed_flat','seed_down','direction_up','direction_flat','direction_down',
                      'seed_sd','seed_min','seed_max','target_macro_delta','omit_panel_min','omit_panel_max','direction_median']:
            score0[field]=''
        if new:
            steps=[int(r['selected']) for r in a]
            changed=[float(r['max_diff_disabled'])>0 for r in a]
            assert all(0<=v<=cap for v in steps)
            off=groups[refs['off']]
            score0.update(mean_step=st.fmean(steps),selected0=steps.count(0),selected_cap=steps.count(cap),
                          active_changed=sum(changed),median_step=st.median(steps),
                          count_step_vs_off=sum(v!=int(off[k]['selected']) for v,k in zip(steps,keys)),
                          median_val_delta_off=st.median(float(a0['validation'])-float(off[k]['validation']) for a0,k in zip(a,keys)))
        for comparator,gr in refs.items():
            b=groups[gr];assert set(b)==set(g)
            assert all(r['truth']==b[k]['truth'] for r,k in zip(a,keys))
            delta={q:[float(r[q])-float(b[k][q]) for r,k in zip(a,keys)] for q in MEASURES}
            change={q:mean(x) for q,x in delta.items()}
            assert all(isfinite(v) for v in change.values())
            x=delta[MEASURES[0]]
            seed_mean=block_mean([k[1] for k in keys],x)
            direction=block_mean([k[0] for k in keys],x)
            by_target=block_mean([r['target'] for r in a],x)
            loo={p:st.fmean(xx for xx,r in zip(x,a) if int(r['panel'])!=p) for p in range(1,5)}
            info=dict(seed_sd=st.stdev(seed_mean.values()),seed_min=min(seed_mean.values()),seed_max=max(seed_mean.values()),
                      direction_median=st.median(direction.values()),target_macro_delta=st.fmean(by_target.values()),
                      omit_panel_min=min(loo.values()),omit_panel_max=max(loo.values()))
            for split,items in [('seed',seed_mean),('direction',direction)]:
                info.update({split+'_'+k:v for k,v in wins(items.values()).items()})
            score0['delta_'+comparator]=change['ate_pearson']
            if comparator==master:score0.update(info)
            pair=dict(**idd,comparison=comparator,reference_phase=gr[0],reference_name=gr[1],reference_view=gr[2])
            all_pairs.append(dict(**pair,**change,**info))
            if comparator in ('base',master,'former','disabled','equal','off'):
                for split,items in [('seed',seed_mean),('direction',direction),('target',by_target),
                                    ('exclude_panel',loo),('panel',block_mean([r['panel'] for r in a],x)),
                                    ('draw',block_mean([k[2] for k in keys],x))]:
                    for ident,val in items.items():
                        detailed.append(dict(**pair,block=split,group=ident,delta=val))
                for k0 in ['seed','unit']:
                    sel=[str(q[1]) for q in keys] if k0=='seed' else [q[0] for q in keys]
                    store={q:block_mean(sel,[float(r[q]) for r in a]) for q in MEASURES}
                    gap={q:block_mean(sel,delta[q]) for q in MEASURES}
                    for identity in sorted(set(sel)):
                        metric_rows.append(dict(**pair,block=k0,key=identity,**{q:store[q][identity] for q in MEASURES},
                                    **{'delta_'+q:gap[q][identity] for q in MEASURES}))
        if primary:assess.append(score0)
        summary.append(score0)
    assert len(assess)==20
    return dict(summary=sorted(summary,key=lambda x:-x['ate_pearson']),paired=all_pairs,blocks=detailed,strata=metric_rows)
def compute(src,dst,mode,subset=False):
    if subset:assert mode=='main'
    rr=summarize(load(src/'cases.csv.gz'),mode,subset)
    for name,vals in rr.items():export(dst/(name+('.csv' if name in ['summary','paired'] else '.csv.gz')),vals)
    primary=[r for r in rr['summary'] if r['phase']=='primary' and r['name'] in PRIMARY]
    print(('main3' if subset else mode),'primary',len(primary),'vs Off up',sum(r['delta_off']>0 for r in primary),
          'vs Base up',sum(r['delta_base']>0 for r in primary),'first',primary[0]['name'],round(primary[0]['ate_pearson'],7))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',type=Path,default=Path(__file__).resolve().parents[1]/'results')
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--modes',nargs='+',default=['main','head','back'],choices=('main','head','back'))
    args=ap.parse_args()
    for mode in args.modes:
        compute(args.input/mode,args.output/mode,mode)
        if mode=='main':compute(args.input/mode,args.output/'main3',mode,True)
if __name__=='__main__':main()
