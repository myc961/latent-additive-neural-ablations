"""Read-only audit. Recompute aggregate tables, matched deltas, selection and representative vectors."""
from pathlib import Path
from aggregate import load,PRIMARY,PREVIOUS,LABELS,MEASURES,summarize
from first_summary import calculate
from retained_summary import summarise
from clock_summary import compare_steps
from trend import validate
import sys,os,hashlib,csv,gzip,math,re,io,json,argparse
import numpy as np
if not __debug__:raise RuntimeError('Run without -O')
HERE=Path(__file__).resolve().parents[1]
DATA=HERE/'data'
ROOT=HERE.parent
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def h(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def compare(folder,name,rows):
    seq=load(folder/name)
    assert len(seq)==len(rows),(folder,name,len(seq),len(rows))
    for i,(old,new) in enumerate(zip(seq,rows)):
        assert set(old)==set(new),(name,i,set(old)^set(new))
        for k,x in new.items():
            if x is None:x=''
            if old[k]==str(x):continue
            try:ok=math.isclose(float(x),float(old[k]),rel_tol=1.e-11,abs_tol=1.e-12)
            except (TypeError,ValueError):ok=False
            assert ok,(folder.name,name,i,k,x,old[k])
def archive():
    total=0
    for line in (ROOT/'SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        hash0,name=line.split('  ',1)
        f=ROOT/name
        assert f.resolve().is_relative_to(ROOT.resolve()) and sha(f)==hash0,name
        total+=1
    return total
def inputs(data):
    names=load(ROOT/'data/ranking.csv')
    assert [r['code']for r in names[:20]]==list(PREVIOUS)
    assert {r['code']for r in names if r['scope']=='local-label' and r['code']!='Base'}==set(LABELS)
    folds=load(data/'folds.csv')
    assert len(folds)==12 and len({v['unit']for v in folds})==12
    assert all(v['dataset']=='GSE90063' and v['budget']=='zero' and int(v['gene_count'])==2000
        and int(v['target_train'])==int(v['target_val'])==int(v['train_val_test_overlap'])==0
        and sum(int(x)for x in v['test_batch_n'].split(','))==int(v['target_test']) for v in folds)
    assert all(sum(v['panel']==x for v in folds)==3 for x in ('1','2','3','4'))
    nw=load(data/'network.csv')
    assert len(nw)==240
    assert all(float(x['disabled_error'])==float(x['initial_error'])==0 and int(x['original_parameters'])==627984 and
            all(float(x[k])>0 for k in ('projection_gradient','decoder','gene_encoder','pert_encoder'))for x in nw)
    assert all(int(x['added_parameters'])==(2592 if x['branch']=='PathGate' else 1024) for x in nw)
    logs=load(data/'legacy_loss.csv')
    assert len(logs)==1296 and max(abs(float(v['original'])-float(v['reconstructed'])) for v in logs)<1.e-12
    devices=load(data/'device-audit.csv')
    assert len(devices)==216 and all(x['exact']=='True' and not float(x['train_gap']) and not float(x['val_gap']) for x in devices)
    portable=load(data/'portable.csv')
    assert len(portable)==315 and all(x['exact']=='True' and not float(x['batchwise_replay_error'])for x in portable)
    contexts=load(data/'portable-branches.csv')
    assert len(contexts)==1080 and all(x['expected']==x['hash'] for x in contexts)
    starts=load(data/'subsets.csv')
    assert all(int(x['distinct'])==(int(x['slots'])+3)//4 and float(x['effective'])<=int(x['distinct'])+1.e-9 for x in starts)
    return {f['unit']:f for f in folds}
def check_clocks(d,cc):
    ix={(r['phase'],r['name'],r['unit'],r['seed'],r['view']):r for r in cc}
    a=load(d/'aligned.csv.gz')
    for row in a:
        keys=row['unit'],row['seed'],'active'
        old=ix[(row['reference_phase'],row['reference'])+keys]
        new=ix[(row['phase'],row['name'])+keys]
        assert old['truth']==new['truth'] and old['selected']==row['same_step'] and new['selected']==row['new_step']
        assert row['trace']==new['trace']
        for k in MEASURES:
            assert abs(float(row['old_'+k])-float(old[k]))<1.e-10 and abs(float(row['selected_'+k])-float(new[k]))<1.e-10
        if row['same_step']==row['new_step']:assert row['active_sha']==new['prediction']
    v,z=compare_steps(a)
    compare(d,'clock.csv',v);compare(d,'step_cases.csv.gz',z)
    return len(a)
def metrics(p,y):
    def stat(x,y):
        r=np.corrcoef(x,y)[0,1]
        return float(r),float(1.-np.sum((x-y)**2)/(np.var(y)*len(y)))
    top=np.argsort(np.abs(y),kind='stable')[-20:]
    return dict(zip(MEASURES,(*stat(p,y),*stat(p[top],y[top]),float(np.mean(np.abs(p-y))))))
def check_examples(d,cc,folds):
    u='zero__panel1__GSE90063_Stat3'
    wanted={42,1905}if d.name=='main'else {42,314}
    files={p.stem for p in (HERE/'plots'/d.name).glob('*.png')}
    assert len(files)==(41 if d.name=='main'else 21)
    chosen=[x for x in cc if x['unit']==u and int(x['seed'])in wanted and x['phase']+'-'+x['name']in files and x['view']=='active']
    assert len(chosen)==2*len(files)
    with np.load(d/'example.npz',allow_pickle=False)as f:
        y=f['y'];p=dict(zip(f['key'],f['p']));assert y.shape==(2000,)
        assert h(y)==folds[u]['truth'] and h(f['genes'])==folds[u]['genes']
        assert set(p)=={r['prediction']for r in chosen}
        for r in chosen:
            v=p[r['prediction']]
            assert h(v)==r['prediction'] and v.shape==y.shape
            for k,x in metrics(v,y).items():assert abs(x-float(r[k]))<1e-10,(k,r)
    return len(chosen)
def verify(mode,folds):
    d=DATA/mode;cc=load(d/'cases.csv.gz')
    meta=read(d/'scored.json')
    for name,checksum in meta.get('files',{}).items():
        if not name.startswith('vectors/'):assert sha(d/name)==checksum,name
    ids=set()
    for r in cc:
        assert r['truth']==folds[r['unit']]['truth']
        assert len(r['prediction'])==64 and all(math.isfinite(float(r[k]))for k in MEASURES)
        assert -1<=float(r['ate_pearson'])<=1 and -1<=float(r['top20_pearson'])<=1
        assert float(r['ate_r2'])<=1 and float(r['top20_r2'])<=1 and float(r['mae'])>=0
        key=tuple(r[a]for a in ('mode','unit','seed','draw','phase','name','view'))
        assert key not in ids;ids.add(key)
    if mode=='first':
        for n,a in zip(('summary.csv','paired.csv','blocks.csv'),calculate(cc)):compare(d,n,a)
        base={(r['unit'],r['seed']):r['prediction']for r in load(DATA/'main/cases.csv.gz')
              if r['name']=='Base' and r['phase']=='history'}
        for r in cc:
            if r['name']=='Base':assert r['prediction']==base[r['unit'],r['seed']]
    elif mode=='retained':
        for n,a in zip(('summary.csv','paired.csv.gz','blocks.csv.gz'),summarise(cc)):compare(d,n,a)
        assert len(load(DATA/'retained-plan.csv'))==1584
    else:
        for sub in ([False,True] if mode=='main'else [False]):
            folder=DATA/'main3'if sub else d
            for name,arr in summarize(cc,mode,sub).items():
                compare(folder,name+('.csv' if name in ('summary','paired')else '.csv.gz'),arr)
        if mode=='main':print('Paired step comparisons',check_clocks(d,cc))
    if mode in ('main','first'):print('Gene profiles checked',mode,check_examples(d,cc,folds))
    if mode!='retained':
        audit=read(DATA/'audit'/('replay-'+mode+'.json'))
        assert float(audit['active_max'])==float(audit['off_max'])==0
    trends,counts=validate(d,mode,cc)
    print(mode,'metric records',len(cc),'curves',counts['traces'],'logged steps',counts['records'])
    return trends
def chain():
    """Validate the public part of each seal, without claiming to have raw private checkpoints."""
    verified=0
    local_only={'src/contexts.py','src/frozen.py','src/preflight.py','src/train.py','src/first.py','src/fixed_step.py','src/reduced.py','src/retain.py'}
    skipped=set()
    expected={'':2484,'first-':639,'fixed-':354,'reduced-':2742,'retained-':1584}
    for pref,count in expected.items():
        plan=DATA/'plans'/(pref+'lock.json')
        seal=DATA/'audit'/(pref+'frozen.json')
        info=read(plan);stamp=read(seal)
        assert stamp['lock']==sha(plan) and stamp['n']==count
        raw=DATA/'audit'/(pref+'fits.csv.gz')
        assert hashlib.sha256(gzip.decompress(raw.read_bytes())).hexdigest()==stamp['index']
        assert len(load(raw))==count
        for rel,digest in info['files' if pref else 'inputs'].items():
            if rel in local_only:
                skipped.add(rel);continue
            base,name=rel.split('/',1)
            assert '/' not in name and name not in ('.','..')
            if base=='checks':
                path=DATA/name if name.endswith('.csv') else DATA/'audit'/name
            elif base=='src':path=HERE/'code'/name
            elif base=='design':
                path=ROOT/'data'/name if name in ('ranking.csv','triplets.csv') else DATA/'plans'/name
            else:raise ValueError(rel)
            assert sha(path)==digest,(rel,path)
            verified+=1
    assert skipped==local_only,skipped^local_only
    assert read(DATA/'audit/first-runner.json')['lock']==sha(DATA/'plans/first-lock.json')
    for mode,token in [('main',''),('first','first-'),('head','reduced-'),('back','reduced-'),('retained','retained-')]:
        digest=sha(DATA/'audit'/(token+'frozen.json'))
        assert read(DATA/mode/'scored.json')['freeze']==digest
        if mode=='retained':continue
        receipt=read(DATA/'audit'/('replay-'+mode+'.json'))
        outputs=DATA/'audit'/('replay-'+mode+'.csv.gz')
        assert receipt['freeze']==digest and receipt['independent_code']==sha(HERE/'code/manual.py')
        assert hashlib.sha256(gzip.decompress(outputs.read_bytes())).hexdigest()==receipt['file']
        rec=load(outputs);assert len(rec)==receipt['n_checkpoints']
        assert all(float(r['active_error'])==float(r['disabled_error'])==0. for r in rec)
    return verified

def check_additional_tables():
    from panel_checks import coverage,panel_effects
    counts=coverage(DATA)
    compare(DATA,'cells.csv',counts)
    group,detail=panel_effects(DATA,counts,['main','main3','head','back','first','retained'])
    compare(DATA,'panels.csv',group)
    compare(DATA,'panel_scores.csv',detail)
    rows=load(DATA/'vector-audit.csv')
    assert len(rows)==60 and len({(x['scope'],x['unit'])for x in rows})==60
    for mode in ('main','head','back','first','retained'):
        cc=load(DATA/mode/'cases.csv.gz');receipts=read(DATA/mode/'scored.json')['files']
        a=[r for r in rows if r['scope']==mode]; assert len(a)==12
        for r in a:
            u=r['unit'];x=[c for c in cc if c['unit']==u]
            assert int(r['ledger_rows'])==len(x) and int(r['unique_vectors'])==len(set(c['prediction'] for c in x))
            assert all(c['truth']==r['truth']for c in x)
            assert receipts['vectors/'+u+'.npz']==r['vector_file']
            assert all(0<=float(r[k+'_max_abs_error'])<1e-10 for k in MEASURES)
    return sum(int(r['ledger_rows']) for r in rows)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--modes',nargs='+',default=['main','first','head','back','retained'],
                    choices=['main','first','head','back','retained'])
    ap.add_argument('--tables-only',action='store_true',help='Skip whole-repository byte checks.')
    a=ap.parse_args()
    if not a.tables_only:print('Files checked',archive())
    folds=inputs(DATA)
    trends=[]
    for m in a.modes:trends.extend(verify(m,folds))
    if a.modes==['main','first','head','back','retained']:
        compare(DATA,'trend.csv',trends)
        print('Published plan inputs matched',chain())
        print('Local vector audit rows in the ledger',check_additional_tables())
        if (DATA/'audit/follow-up.json').is_file():
            from verify_follow import check
            check(folds)
    print('OK. This verifies released records and example vectors. It does not re-train.')
if __name__=='__main__':main()
