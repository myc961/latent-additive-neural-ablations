"""Check follow-up records without model fitting. Data validation requires NumPy only."""
from collections import defaultdict
import gzip,hashlib,math
from follow_summary import NEW,BLOCKS,design,groups,summarise_start
from contrast import both,slice_deltas,matched
from verify import DATA,HERE,sha,h,compare,read,metrics,load,validate,MEASURES,inputs
import numpy as np
if not __debug__:raise RuntimeError("Please run without -O")
UNIT='zero__panel1__GSE90063_Stat3'
def lookup(row):
    return row.get('mode','main'),row['unit'],row['seed'],row.get('draw','0')
def exact(weights,section):
    replay=load(DATA/(section+'-portable.csv.gz'))
    assert len(weights)==len(replay)==len(set(v['receipt']for v in replay))
    expected={lookup(r)+(r['name'],):r['receipt']for r in weights}
    assert len(expected)==len(weights)
    for r in replay:
        assert r['section']==section
        assert expected[lookup(r)+(r['arm'],)]==r['receipt']
        assert float(r['active_error'])==0 and float(r['disabled_error'])==0
def check_sample(section,cases,folds):
    d=DATA/section
    seeds,draws=((NEW[0],0) if section=='confirm' else (42,1103))
    sel=[r for r in cases if r['view']=='active' and r['unit']==UNIT and int(r['seed'])==seeds and int(r['draw'])==draws]
    locs={'main'} if section=='confirm' else {'head','back'}
    required=set(design(section))|{'Base'}
    assert len(sel)==len(locs)*len(required) and {r['mode']for r in sel}==locs
    for mode in locs:
        assert {f.stem for f in (HERE/'plots'/section/mode).glob('*.png')}==required-{'Base'}
    with np.load(d/'example.npz',allow_pickle=False)as f:
        y=f['y'];v=dict(zip(f['key'],f['p']))
        assert h(f['genes'])==folds[UNIT]['genes'] and h(y)==folds[UNIT]['truth'] and y.shape==(2000,)
        assert set(v)=={r['prediction']for r in sel}
        for r in sel:
            x=v[r['prediction']]
            assert h(x)==r['prediction'] and x.shape==y.shape
            assert all(abs(z-float(r[k]))<1.e-10 for k,z in metrics(x,y).items())
    return len(sel)
def extra(section,folds,initial,old):
    d=DATA/section;prefix=section+'-'
    seal=DATA/'audit'/(prefix+'frozen.json')
    score=read(d/'scored.json');job=read(seal)
    idx=DATA/'audit'/(prefix+'fits.csv.gz')
    assert score['freeze']==sha(seal) and job['index']==hashlib.sha256(gzip.decompress(idx.read_bytes())).hexdigest()
    path=DATA/'plans'/(prefix+'lock.json')
    assert sha(path)==job['lock']
    lock=read(path)
    assert lock['section']==section
    for rel,total in lock['files'].items():
        a,b=rel.split('/')
        if rel=='src/repeat.py':continue  # Machine-local scheduler. Training math is in cellwise.py.
        f={'src':HERE/'code','checks':DATA,'design':DATA/'plans'}[a]/b
        assert sha(f)==total,rel
    plan=DATA/(prefix+'plan.csv');assert sha(plan)==lock['plan']
    prespec=load(plan);runs=load(idx)
    assert len(prespec)==len(runs)==lock['n']==job['n']==score['n_trajectories']
    assert len(runs)==dict(confirm=675,thinfirst=576,thinpath=288)[section]
    assert job['steps']==score['n_steps']==sum(int(v['steps'])for v in runs)
    assert all(all(v[k]==m for k,m in req.items())for req,v in zip(prespec,runs))
    exact(runs,section)
    visited={};anchors=defaultdict(set)
    for r in runs:
        k=lookup(r)
        assert k+(r['name'],)not in visited
        visited[k+(r['name'],)]=r
        anchors[k].add(tuple(r[n]for n in ('initial','output','order','val_ctrl','start')))
        assert float(r['active_error'])==float(r['disabled_error'])==0
        assert int(r['epochs'])==2500 or int(r['epochs'])-int(r['selected'])==50
    want={(m,u,str(s),str(t))for m,t,s in groups(section)for u in folds}
    assert set(anchors)==want and all(len(v)==1 for v in anchors.values())
    for tag in ('cases.csv.gz','traces.csv.gz'):assert score['files'][tag]==sha(d/tag)
    records=load(d/'cases.csv.gz')
    assert len(records)==score['n_records']
    assert len({lookup(v)+(v['name'],v['view']) for v in records})==len(records)
    used=set();perunit=defaultdict(list)
    aliases={}
    for link in load(DATA/'assignment.csv'):
        group=link['unit'],link['source']
        assert aliases.setdefault(group,link['trained_as'])==link['trained_as']
    for r in records:
        k=lookup(r);u=r['unit'];f=folds[u];name=r['name']
        assert k in want and r['view']in ('active','disabled')
        assert r['target']==f['target'] and r['panel']==f['panel'] and r['truth']==f['truth']
        assert len(r['prediction'])==64 and all(math.isfinite(float(r[z]))for z in MEASURES)
        assert -1<=float(r['ate_pearson'])<=1 and -1<=float(r['top20_pearson'])<=1
        assert float(r['mae'])>=0 and max(float(r['ate_r2']),float(r['top20_r2']))<=1
        perunit[u].append(r)
        if name=='Base':assert r['phase']=='history' and r['view']=='active'
        elif name=='EqualGate':assert r['phase']=='control'
        else:assert r['phase']=='joint'
        if section!='confirm' and name=='Base':
            base=old[k]
            assert all(r[z]==base[z] for z in ('prediction','truth','selected'))
            assert all(abs(float(r[z])-float(base[z]))<1.e-10 for z in MEASURES)
            assert next(iter(anchors[k]))[-1].startswith(r['trace'])
            continue
        arm=aliases.get((u,name),name)if section=='confirm'else name
        assert arm==r['arm'] and name in design(section)
        fit=visited[k+(arm,)];used.add(k+(arm,))
        assert fit['receipt'][:24]==r['trace'] and fit['selected']==r['selected']and fit['epochs']==r['last']
    assert used==set(visited)
    audited=load(DATA/(prefix+'vectors.csv'))
    assert len(audited)==12 and {r['unit']for r in audited}==set(folds)
    for audit in audited:
        u=audit['unit'];subset=perunit[u]
        assert int(audit['ledger_rows'])==len(subset)
        assert int(audit['unique_vectors'])==len({a['prediction']for a in subset})
        assert audit['truth']==folds[u]['truth']and audit['scope']==section
        assert audit['vector_file']==score['files']['vectors/'+u+'.npz']
        assert max(abs(float(audit[z+'_max_abs_error']))for z in MEASURES)<1.e-10
    samples=check_sample(section,records,folds)
    trend,n=validate(d,section,records);compare(d,'trend.csv',trend)
    for name,a in zip(('summary.csv','paired.csv','blocks.csv'),summarise_start(section,records)):compare(d,name,a)
    if section=='confirm':
        union=both(initial,records)
        for name,a in zip(('combined.csv','combined-pairs.csv','combined-blocks.csv'),summarise_start('pooled',union)):compare(d,name,a)
        compare(d,'directions.csv',slice_deltas(union))
    else:
        for name,a in zip(('volume.csv','volume-groups.csv'),matched(section,initial,records)):compare(d,name,a)
    print(section,len(records),'paired metric rows,',len(runs),'weights replayed locally,',samples,'published examples,',n)
    return len(records)
def check(folds):
    exact(load(DATA/'audit/first-fits.csv.gz'),'first')
    catalog=read(DATA/'audit/follow-up.json')['sections']
    assert catalog and all(s in BLOCKS for s in catalog)
    if 'thinfirst' in catalog:
        from direction_review import build
        raw,tab=build(DATA,[k for k in catalog if k!='confirm'])
        compare(DATA,'paired-runs.csv',raw)
        compare(DATA,'paired-coverage.csv',tab)
        print('Run-level paired changes',len(raw),len(tab),'coverage rows')
    from inspect_scales import verified_scales,from_cases
    if 'confirm'in catalog:
        from joint_groups import summarize
        compare(DATA/'confirm','per-group.csv',summarize(DATA))
        from inspect_scales import per_seed
        compare(DATA/'confirm','per-seed.csv',per_seed(DATA))
    strengths=verified_scales(DATA)
    compare(DATA,'scale-contrasts.csv',from_cases(DATA,catalog))
    print('Checked training strength summaries',len(strengths),'inputs')
    from inspect_learning import update_report,micro_report
    reports=update_report(DATA,['first']+catalog)
    compare(DATA,'parameter-summary.csv',reports)
    compare(DATA,'micro-use.csv',micro_report(DATA))
    print('Compared seeded parameters and training choices',sum(x['selected']for x in reports))
    from check_paths import report
    probe=report(DATA,['first']+catalog)
    compare(DATA,'path-summary.csv',probe)
    print('Decoder and latent path records',sum(x['checkpoints']for x in probe))
    initial=load(DATA/'first/cases.csv.gz')
    compare(DATA/'first','directions.csv',slice_deltas(both(initial,[]),'first'))
    assert NEW==tuple(int(sha(DATA/'plans/lock.json')[j:j+4],16)for j in (0,4,8))
    old={lookup(r):r for mode in ('head','back')for r in load(DATA/mode/'cases.csv.gz')
        if r['name']=='Base'and r['phase']=='history'}
    assert len(old)==144
    count=sum(extra(k,folds,initial,old)for k in catalog)
    print('Follow-up metric records checked',count)
if __name__=='__main__':check(inputs(DATA))
