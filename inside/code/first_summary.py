"""Aggregate matched cell-level runs, reusing the same 36 archived Base runs."""
from aggregate import *
def calculate(cases):
    groups=defaultdict(dict)
    for r in cases:
        k=r['unit'],int(r['seed'])
        assert k not in groups[r['name'],r['view']]
        groups[r['name'],r['view']][k]=r
    keys=sorted(groups['Base','active'])
    assert len(keys)==36 and set(k[1]for k in keys)==set(SHORT)
    names=['Base','EqualGate','PathGate']+list(PRIMARY[2:])
    summary=[];details=[];pairs=[]
    for name in names:
        g=groups[name,'active'];assert sorted(g)==keys
        a=[g[k] for k in keys]
        vals={m:st.fmean(float(r[m]) for r in a)for m in MEASURES}
        state=dict(name=name,n=len(a),added=int(a[0]['parameters_added']),
                     min_best=min(int(r['selected']) for r in a),max_best=max(int(r['selected']) for r in a),
                     median_best=st.median(int(r['selected']) for r in a),median_last=st.median(int(r['last'])for r in a),
                     enabled_count=sum(int(float(r['max_diff_disabled'])>0) for r in a),**vals)
        ref=[('base',('Base','active'))]
        if name!='Base':ref.append(('disabled',(name,'disabled')))
        if name=='PathGate':ref.append(('equal',('EqualGate','active')))
        for comparison,key in ref:
            b=groups[key];assert sorted(b)==keys
            assert all(b[k]['truth']==g[k]['truth'] for k in keys)
            gap={m:[float(r[m])-float(b[k][m]) for r,k in zip(a,keys)] for m in MEASURES}
            diff=gap['ate_pearson'];seed=block_mean([k[1] for k in keys],diff)
            dirs=block_mean([k[0] for k in keys],diff)
            target=block_mean([r['target']for r in a],diff)
            shifts={m:st.fmean(v)for m,v in gap.items()}
            pairs.append(dict(name=name,comparison=comparison,**shifts))
            for split,blocks in [('seed',seed),('direction',dirs),('target',target)]:
                for group,value in blocks.items():details.append(dict(name=name,comparison=comparison,block=split,group=group,delta=value))
            if comparison=='base':
                state.update(delta_base=st.fmean(diff),seed_sd=st.stdev(seed.values()),seed_up=wins(seed.values())['up'],
                          seed_flat=wins(seed.values())['flat'],direction_up=wins(dirs.values())['up'],direction_flat=wins(dirs.values())['flat'],
                          target_macro_delta=st.fmean(target.values()),delta_disabled='',delta_equal='')
            else:state['delta_'+comparison]=st.fmean(diff)
        summary.append(state)
    return sorted(summary,key=lambda r:-r['ate_pearson']),pairs,details
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    opt=ap.parse_args()
    summary,pairs,details=calculate(load(opt.input/'cases.csv.gz'))
    for k,a in [('summary',summary),('paired',pairs),('blocks',details)]:export(opt.output/(k+'.csv'),a)
    print('first epoch',len(summary),'positive modules',sum(r['delta_base']>0 for r in summary if r['name'] not in ['Base','EqualGate']))
if __name__=='__main__':main()
