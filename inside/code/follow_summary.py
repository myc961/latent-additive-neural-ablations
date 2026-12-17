"""Reproduce from-scratch paired comparisons on historical draws and preselected extra seeds."""
from aggregate import *
NEW=(51735,44345,37769)
BLOCKS=('confirm','thinfirst','thinpath')
ARMS=('Base','PathGate','EqualGate',*PRIMARY[2:])
def design(section):
    return {'confirm':ARMS,'thinfirst':('Flat','Permute','Decile','Null0'),'thinpath':('PathGate','EqualGate')}[section]
def groups(section):
    if section=='confirm':return [('main',0,s)for s in NEW]
    return [(p,d,s)for p in ('head','back')for d in (1103,1217)for s in SHORT]
def summarise_start(section,ledger):
    out=[];pairs=[];blocks=[]
    byarms=defaultdict(dict)
    for x in ledger:
        k=x['unit'],int(x['seed']),int(x['draw'])
        names=x['mode'],x['name'],x['view']
        assert k not in byarms[names]
        byarms[names][k]=x
    plan={'confirm':('main',),'thinfirst':('head','back'),'thinpath':('head','back'),'pooled':('main',)}[section]
    appropriate=ARMS if section in ('confirm','pooled') else ('Base',*design(section))
    for side in plan:
        baseline=byarms[side,'Base','active']
        ks=sorted(baseline)
        expected={'pooled':72,'confirm':36,'thinfirst':72,'thinpath':72}[section]
        seeds=tuple(sorted(set(k[1]for k in ks)))
        draws=tuple(sorted(set(k[2]for k in ks)))
        assert len(ks)==expected and len(set(k[0] for k in ks))==12
        assert set(seeds)==set((*SHORT,*NEW) if section=='pooled'else NEW if section=='confirm' else SHORT)
        assert set(draws)==({0} if side=='main'else {1103,1217})
        for n in appropriate:
            cluster=byarms[side,n,'active'];assert sorted(cluster)==ks
            group=[cluster[k] for k in ks]
            row=dict(side=side,name=n,n=len(ks),n_seeds=len(seeds),n_draws=len(draws),**{m:st.fmean(float(x[m]) for x in group)for m in MEASURES})
            row.update(median_selected=st.median(int(x['selected'])for x in group),
                   median_last=st.median(int(x['last'])for x in group),changed=sum(float(x['max_diff_disabled'])>0 for x in group),
                   delta_disabled='',delta_equal='',delta_null0='',delta_permute='',delta_decile='')
            refs=[('base','Base','active')]
            if n!='Base':refs.append(('disabled',n,'disabled'))
            if n=='PathGate':refs.append(('equal','EqualGate','active'))
            if n=='Flat':refs.extend([(ref.lower(),ref,'active')for ref in ('Null0','Permute','Decile')])
            for comparison,other,view in refs:
                reference=byarms[side,other,view]
                assert sorted(reference)==ks and all(reference[k]['truth']==cluster[k]['truth']for k in ks)
                diffs={m:[float(cluster[k][m])-float(reference[k][m])for k in ks]for m in MEASURES}
                averages={m:st.fmean(v)for m,v in diffs.items()}
                pieces={'seed':[k[1]for k in ks],'direction':[k[0]for k in ks],'panel':[r['panel']for r in group],
                        'target':[r['target']for r in group],'draw':[k[2]for k in ks]}
                means={lab:block_mean(ids,diffs['ate_pearson'])for lab,ids in pieces.items()}
                bits=dict(side=side,name=n,comparison=comparison,reference=other)
                for label,g in means.items():
                    for ix,r in sorted(g.items()):
                        blocks.append(dict(**bits,block=label,group=ix,delta=r))
                pairs.append(dict(**bits,n=len(ks),**averages))
                row['delta_'+comparison]=averages['ate_pearson']
                if comparison=='base':
                    row.update(seed_up=wins(means['seed'].values())['up'],seed_sd=st.stdev(means['seed'].values()),
                        direction_up=wins(means['direction'].values())['up'],targets_up=wins(means['target'].values())['up'],
                        target_macro=st.fmean(means['target'].values()),seed_min=min(means['seed'].values()),
                        seed_max=max(means['seed'].values()),
                        others_2_4=st.fmean(v for k,v in means['panel'].items() if str(k)!='1'))
            out.append(row)
    assert len(ledger)==len(plan)*expected*(2*len(appropriate)-1)
    return sorted(out,key=lambda r:(r['side'],-r['ate_pearson'])),pairs,blocks
def report_tables(section,path):
    ledger=load(path/'cases.csv.gz')
    results=summarise_start(section,ledger)
    for name,a in zip(('summary.csv','paired.csv','blocks.csv'),results):export(path/name,a)
    print(section,len(ledger),len(results[0]))
    if section=='confirm':
        rows0=load(path.parent/'first/cases.csv.gz')
        full=summarise_start('pooled',ledger+[dict(r,mode='main')for r in rows0])
        for name,a in zip(('combined.csv','combined-pairs.csv','combined-blocks.csv'),full):export(path/name,a)
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--section',choices=BLOCKS,required=True)
    a=ap.parse_args();report_tables(a.section,a.input/a.section)
