"""Read training-fold strengths and feature hashes. No fitting. No held-out responses.
Run with --fold path/to/prepared-fold --unit zero__panel1__GSE90063_Stat3 for one fold.
"""
from pathlib import Path
import argparse,hashlib,json
from statistics import fmean,stdev
from collections import defaultdict
import numpy as np
from aggregate import load,MEASURES,export
from features import BLOCK
from prepare_fold import Fold
CHECK=('Flat','Decile','Permute','Null0','Always')
def check_inputs(folder,u,mode,draw):
    fold=Fold(folder,u,mode,draw)
    ctx=fold.contexts;hid=int(fold.z['hid'])
    target=str(fold.z['target']);rank=np.argsort(fold.z['mu_train'][:,0].mean(0),kind='stable')
    levels=fold.stats['levels'];flat,ordered,mixed=(levels[BLOCK.index(k)]for k in CHECK[:3])
    assert not np.any(fold.z['code_train']==hid)
    assert np.all(flat==flat[0])and abs(flat[0]-ordered.mean())<1.e-12
    assert np.array_equal(np.sort(ordered),np.sort(mixed))
    assert np.ptp(ordered[rank].reshape(10,-1),axis=1).max()==0
    assert all(abs(ctx[n].own-flat[0])<1e-12 for n in CHECK[:3])
    assert not ctx['Null0'].features.any() and ctx['Null0'].own==ctx['Always'].own==1.
    assert all(ctx[n].partner==0 for n in CHECK)
    assert all(np.all((t>=0)&(t<=1))for t in (flat,mixed,ordered))
    pos={1:0,2:1,4:2}[hid]
    evidence=fold.stats['H']
    for k,scale in [('Decile',ordered),('Flat',flat),('Permute',mixed),('Always',1.)]:
        truth=(evidence*scale).astype('f')
        assert np.all(ctx[k].features[:,pos,0,:]==truth[None,:])
    z=dict(unit=u,panel=int(u.split('__')[1][5:]),target=target,mode=mode,draw=draw,flat=float(flat[0]),
           decile_min=float(ordered.min()),decile_max=float(ordered.max()),decile_sd=float(ordered.std()),
           moved_genes=int((mixed!=ordered).sum()),null_own=ctx['Null0'].own,always_own=ctx['Always'].own)
    z.update({f'group{j+1:02}':float(y)for j,y in enumerate(ordered[rank].reshape(10,-1)[:,0])})
    z.update({n+'_context':ctx[n].key()for n in CHECK})
    return z
def check_inputs_all(parent,out):
    rows=[]
    for folder in sorted(parent.glob('zero__panel*__GSE90063_*')):
        if not folder.is_dir():continue
        for mode,d in [('main',0),('head',1103),('head',1217),('back',1103),('back',1217)]:
            rows.append(check_inputs(folder,folder.name,mode,d))
    assert len(rows)==60
    export(out,rows)
    return rows
def validate_inputs(raw):
    ix={}
    for row in raw:
        s=row['mode'];d=int(row['draw'])
        assert (s=='main'and d==0)or (s in ('head','back')and d in (1103,1217))
        k=(s,d,row['unit']);assert k not in ix;ix[k]=row
        v=[float(row[f'group{j+1:02}'])for j in range(10)]
        assert min(v)==float(row['decile_min'])and max(v)==float(row['decile_max'])
        assert abs(fmean(v)-float(row['flat']))<1e-12
        assert abs(float(np.std(v))-float(row['decile_sd']))<1e-12
        assert int(row['moved_genes'])in range(2001) and float(row['always_own'])==float(row['null_own'])==1
        assert 0<=min(v)<=max(v)<=1
    assert len(ix)==60 and len({u for s,d,u in ix})==12
    return ix
def verified_scales(data):
    ix=validate_inputs(load(data/'strengths.csv'))
    checks={(r['mode'],int(r['draw']),r['unit'],r['name']):r for r in load(data/'portable-branches.csv')}
    for k,z in ix.items():
        for n in CHECK:
            r=checks[k+(n,)]
            assert z[n+'_context']==r['hash']==r['expected']
    return ix
def from_cases(data,sections):
    initial=load(data/'first/cases.csv.gz')
    parts={'initial':initial}
    if 'confirm'in sections:
        parts['extra']=load(data/'confirm/cases.csv.gz')
        parts['six']=initial+parts['extra']
    if 'thinfirst'in sections:
        reduced=load(data/'thinfirst/cases.csv.gz')
        for side in ('head','back'):parts[side]=[z for z in reduced if z['mode']==side]
    table=[]
    for phase,rr in parts.items():
        ix=defaultdict(dict)
        for r in rr:
            if r['view']!='active' or r['name']not in CHECK:continue
            k=r['unit'],r['seed'],r['draw'];n=r['name']
            assert k not in ix[n];ix[n][k]=r
        comparisons=[('Decile','Permute'),('Flat','Decile'),('Flat','Permute'),('Flat','Null0')]
        if phase not in ('head','back'):comparisons.append(('Flat','Always'))
        for a,b in comparisons:
            assert set(ix[a])==set(ix[b])and len(ix[a])==(36 if phase in ('initial','extra')else 72)
            z=dict(phase=phase,arm=a,reference=b,count=len(ix[a]))
            for field in MEASURES:
                group=defaultdict(list)
                for k,x in ix[a].items():
                    y=ix[b][k];assert x['truth']==y['truth']
                    group[k[0]].append(float(x[field])-float(y[field]))
                assert len(group)==12
                values=[fmean(g)for g in group.values()]
                z[field]=fmean(values)
                if field=='ate_pearson':
                    z['directions_higher']=sum(v>0 for v in values)
                    z['directions_tied']=sum(v==0 for v in values)
            table.append(z)
    return table
def per_seed(data):
    ix={}
    for tag,part in (('初始','first'),('追加','confirm')):
        source=load(data/part/'cases.csv.gz')
        for row in source:
            if row['view']=='active':
                vals=ix.setdefault((tag,int(row['seed']),row['name']),{})
                assert row['unit']not in vals
                vals[row['unit']]=row
    summary=[]
    for tag,seeds in [('初始',(42,314,2718)),('追加',(51735,44345,37769))]:
        for seed in seeds:
            base=ix[tag,seed,'Base']
            for n in sorted(k[2]for k in ix if k[:2]==(tag,seed)and k[2]!='Base'):
                keep=ix[tag,seed,n]
                assert set(keep)==set(base)and len(keep)==12
                assert all(keep[u]['truth']==b['truth']for u,b in base.items())
                y=dict(stage=tag,seed=seed,arm=n)
                for m in MEASURES:
                    a=[float(keep[u][m])for u in base];b=[float(z[m])for z in base.values()]
                    y[m+'_base']=fmean(b);y[m]=fmean(a)
                    y[m+'_delta']=fmean(d-c for c,d in zip(b,a))
                    y[m+'_wins']=sum((d<c if m=='mae'else d>c)for c,d in zip(b,a))
                summary.append(y)
    assert len(summary)==120
    return summary

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--fold',type=Path);g.add_argument('--all-folds',type=Path);g.add_argument('--results',type=Path)
    ap.add_argument('--out',type=Path);ap.add_argument('--unit')
    ap.add_argument('--mode',choices=('main','head','back'),default='main');ap.add_argument('--draw',type=int,default=0)
    a=ap.parse_args()
    if a.fold:
        assert a.unit and ((a.mode=='main'and a.draw==0)or(a.mode!='main'and a.draw in (1103,1217)))
        print(json.dumps(check_inputs(a.fold,a.unit,a.mode,a.draw),indent=2))
    elif a.all_folds:
        assert a.out
        raw=check_inputs_all(a.all_folds,a.out);validate_inputs(raw)
        print('Checked fold strengths on',len(raw),'training inputs.')
    else:
        assert a.out
        sections=json.loads((a.results/'audit/follow-up.json').read_text(encoding='utf-8'))['sections']
        export(a.out,from_cases(a.results,sections))
if __name__=='__main__':main()
