"""Read only paired validation-step diagnostics. All averages keep every seed and target."""
from aggregate import *
from math import fsum
def compare_steps(rr):
    by=defaultdict(list)
    for r in rr:by[r['phase'],r['name']].append(r)
    assert set(by)=={('primary',k) for k in PRIMARY} | {('legacy',k) for k in PRIMARY[2:]}
    out=[];examples=[]
    for (phase,name),a in sorted(by.items()):
        assert len(a)==len(set((r['unit'],r['seed']) for r in a))==72
        assert all(v==6 for v in Counter(r['unit'] for r in a).values())
        assert all(v==12 for v in Counter(r['seed'] for r in a).values())
        n_changed=sum(int(r['same_step'])!=int(r['new_step']) for r in a)
        for metric in MEASURES:
            diffs=[]
            for x in a:
                old,full,fixed,disabled=[float(x[p+'_'+metric]) for p in ('old','selected','active','disabled')]
                gap=full-old
                pieces=[gap,fixed-old,full-fixed,fixed-disabled,disabled-old]
                assert abs(gap-pieces[1]-pieces[2])<1.e-12
                if x['same_step']==x['new_step']:assert abs(full-fixed)<1.e-12
                diffs.append(pieces)
                if metric=='ate_pearson':
                    examples.append(dict(phase=phase,name=name,unit=x['unit'],seed=x['seed'],old_step=x['same_step'],
                                         new_step=x['new_step'],old=old,at_ref=fixed,at_new=full,matched=pieces[1],
                                         step_shift=pieces[2],total=gap))
            total,common,clock,direct,adapt=map(st.fmean,zip(*diffs))
            ss=block_mean([r['seed'] for r in a],[v[1] for v in diffs])
            ds=block_mean([r['unit'] for r in a],[v[1] for v in diffs])
            deltas=[v[0] for v in diffs]
            loo=[(fsum(deltas)-v)/(len(a)-1) for v in deltas]
            out.append(dict(phase=phase,name=name,metric=metric,pairs=len(a),changed=n_changed,measured_delta=total,
                        matched_step_delta=common,checkpoint_shift=clock,enabled_minus_disabled_at_ref=direct,
                        disabled_minus_old_at_ref=adapt,matched_step_seed_sd=st.stdev(ss.values()),
                        matched_step_seed_up=sum(v>0 for v in ss.values()),matched_step_dir_up=sum(v>0 for v in ds.values()),
                        drop_one_min=min(loo),drop_one_max=max(loo),median_delta=st.median(deltas)))
    return out,sorted(examples,key=lambda r:-abs(r['step_shift']))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    opt=parser.parse_args()
    data,examples=compare_steps(load(opt.input/'aligned.csv.gz'))
    export(opt.output/'clock.csv',data)
    export(opt.output/'step_cases.csv.gz',examples)
    for phase in ('primary','legacy'):
        primary=[r for r in data if r['phase']==phase and r['metric']=='ate_pearson']
        print(phase,len(primary),'up at matched step',sum(r['matched_step_delta']>0 for r in primary),
              'pairs with shifted selection',sum(r['changed'] for r in primary))
if __name__=='__main__':main()
