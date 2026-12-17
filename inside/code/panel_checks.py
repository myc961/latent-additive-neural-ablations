"""Post-hoc sensitivity to panel composition and distinct combination cell counts."""
from aggregate import *
from retained_summary import ELIGIBLE

def coverage(data):
    f=load(data/'folds.csv')
    groups=defaultdict(list)
    for r in load(data/'subsets.csv'):groups[r['unit'],r['mode'],int(r['draw']),int(r['code'])].append(r)
    assert len(groups)==12*2*2*4
    seen={};out=[]
    for panel in range(1,5):
        cases=[x for x in f if int(x['panel'])==panel]
        assert len(cases)==3 and len(set(x['atoms']for x in cases))==1
        atoms=cases[0]['atoms'].split('+')
        for code in (3,5,6,7):
            cond='+'.join(a for j,a in enumerate(atoms) if code&(1<<j))
            counts=set()
            for case in cases:
                for mode in ('head','back'):
                    for draw in (1103,1217):
                        seq=sorted(groups[case['unit'],mode,draw,code],key=lambda r:int(r['batch']))
                        assert [int(row['batch'])for row in seq]==list(range(7))
                        x=tuple(int(r['slots'])for r in seq);y=tuple(int(r['distinct'])for r in seq)
                        assert all((i+3)//4==k for i,k in zip(x,y))
                        counts.add((x,y))
            assert len(counts)==1
            xx,yy=counts.pop()
            if cond in seen:assert seen[cond]==(xx,yy)
            seen[cond]=xx,yy
            out.append(dict(panel=panel,atoms=cases[0]['atoms'],code=code,condition=cond,cells=sum(xx),
              distinct=sum(yy),before_min=min(xx),before_max=max(xx),after_min=min(yy),after_max=max(yy),
              small_at_start=int(sum(xx)<50)))
    return out
def panel_effects(data,counts,modes):
    nn={str(r['panel']):int(r['cells']) for r in counts if str(r['code'])=='7'}
    small={k for k,n in nn.items()if n<50};assert small=={'2','3','4'}
    summaries=[];detail=[]
    for mode in modes:
        src='main' if mode=='main3'else mode
        cases=load(data/src/'cases.csv.gz')
        g=defaultdict(dict)
        for r in cases:
            if mode=='main3'and int(r['seed'])not in SHORT:continue
            if src=='retained':
                if r['view'] not in ('selected','old','same_step'):continue
                phase=r['mode']+'_'+r['view']
            elif r['view']!='active':continue
            else:phase=r['phase']
            key=(r['panel'],r['unit'],r['seed'],r['draw'])
            group=(phase,r['name'])
            assert key not in g[group]
            g[group][key]=r
        contrasts=[]
        if src=='first':
            for k in ('PathGate',*PRIMARY[2:]):
                contrasts.append(('first','joint',k,('history','Base')))
        elif src=='retained':
            for side in ('head','back'):
                for arm in ELIGIBLE:
                    for view in ('selected','same_step'):
                        contrasts.append((side,side+'_'+view,arm,(side+'_old',arm)))
        else:
            for k in PRIMARY:
                cap=str(next(iter(g['primary',k].values()))['cap'])
                contrasts.append((mode,'primary',k,('control','Off'+cap)))
            if src=='main':
                contrasts.extend([(mode,'legacy',k,('history',k)) for k in PRIMARY[2:]])
        for title,phase,k,other in contrasts:
            pairs=g[phase,k];ref=g[other]
            assert set(pairs)==set(ref)
            pieces=defaultdict(list);topic='retained_'+phase.split('_',1)[1] if src=='retained' else phase
            for key in sorted(pairs):
                a=pairs[key];b=ref[key];p=key[0]
                assert a['truth']==b['truth']
                pieces[p].append((float(a['ate_pearson']),float(b['ate_pearson'])))
            assert set(pieces)==set(nn) and all(len(v)==(9 if mode in ('main3','first')else 18)for v in pieces.values())
            deltas={};table=dict(mode=title,phase=topic,name=k)
            for p,values in sorted(pieces.items()):
                x,y=zip(*values);ma,mb=st.fmean(x),st.fmean(y)
                deltas[p]=st.fmean([a-b for a,b in values])
                detail.append(dict(**table,panel=p,n=len(values),module=ma,control=mb,difference=deltas[p]))
            less=st.fmean(deltas[i]for i in sorted(small));large=deltas['1']
            summaries.append(dict(**table,**{'panel'+i:v for i,v in deltas.items()},
                        small=less,small_positive=sum(deltas[i]>0 for i in small),large=large,
                        difference=less-large,all_panels=st.fmean(deltas.values())))
    return summaries,detail
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--modes',nargs='+',default=['main','main3','head','back','first','retained'])
    a=ap.parse_args()
    c=coverage(a.input)
    s,d=panel_effects(a.input,c,a.modes)
    export(a.output/'cells.csv',c);export(a.output/'panels.csv',s);export(a.output/'panel_scores.csv',d)
    print('Grouped cells and panel comparisons',len(c),len(s),len(d))
