"""Recompute the public summaries and example scores. Uses only files in this project.
Python >=3.10, NumPy >=1.24. The full archive is optional. No network access.
"""
from pathlib import Path
from collections import defaultdict,Counter
from statistics import fmean,stdev
import argparse,hashlib,json,csv,gzip,lzma,math,sys,io,zipfile
import numpy as np
if not __debug__:raise SystemExit("Verification requires assertions. Run without -O.")
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'data'
MET=('ate_pearson','ate_r2','top20_pearson','top20_r2','mae')
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):h.update(block)
    return h.hexdigest()
def items(key):
    source=D/key
    with (gzip.open if source.suffix=='.gz' else open)(source,'rt',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def metric(y,p):
    assert y.shape==p.shape==(2000,) and np.isfinite(y).all() and np.isfinite(p).all()
    j=np.argsort(np.abs(y),kind='stable')[-20:]
    def pair(g,h):
        r=np.corrcoef(g,h)[0,1]
        r2=1-np.square(g-h).sum()/np.square(g-g.mean()).sum()
        return float(r),float(r2)
    return (*pair(y,p),*pair(y[j],p[j]),float(np.abs(y-p).mean()))
def kfold(r):
    return tuple(r[t]for t in ('scope','model','unit','seed','draw'))
def ref(r):
    return (r['reference_scope'],r['reference'],*kfold(r)[2:])
def ksum(r):
    return tuple(r[t]for t in ('scope','dataset','budget','model'))
def compare(calc,value,field,tol=1e-10):
    error=abs(float(calc)-float(value))
    assert error<=tol,(field,calc,value,error)
    return error
def blocks(a,which):
    keys=sorted({r[which] for r in a})
    return {key:fmean(float(r['delta'])for r in a if r[which]==key)for key in keys}
def paired(rows):
    store={kfold(r):r for r in rows}
    totals=defaultdict(list)
    assert len(store)==len(rows)
    for q in rows:
        b=store[ref(q)]
        assert q['yhash']==b['yhash'] and q['dataset']==b['dataset'] and q['budget']==b['budget']
        assert all(q[t]==b[t]for t in ('target','panel','seed','unit','draw'))
        compare(float(q['ate_pearson'])-float(b['ate_pearson']),q['delta'],kfold(q))
        totals[ksum(q)].append(q)
    for s in items('summary.csv'):
        key=ksum(s);a=totals.pop(key)
        assert len(a)==int(s['n_rows'])
        b=[store[ref(r)]for r in a]
        assert len({r['draw'] for r in a})==int(s['n_draw'])
        assert all(len(v)==1 for v in [{r[t] for r in a} for t in ('reference','reference_scope')])
        compare(fmean(float(v['ate_pearson']) for v in b),s['ref_pearson'],key)
        for m in MET:
            av=fmean(float(r[m])for r in a)
            compare(av,s[m],(key,m))
            compare(av-fmean(float(v[m])for v in b),s['delta' if m=='ate_pearson'else 'delta_'+m],(key,m))
        for t,c in [('seed','seed'),('unit','dir'),('target','target')]:
            v=blocks(a,t)
            assert len(v)==int(s['n_'+c]) and int(s['wins_'+c])==sum(x>0 for x in v.values()),(key,c)
            if t=='seed':
                compare(stdev(v.values()),s['delta_sd_seeds'],key)
            if t=='unit':
                assert len(v)==(18 if key[0]=='x-extra'else 12)
                assert len(set(Counter(r[t]for r in a).values()))==1
                compare(fmean(v.values()),s['delta'],key)
                for name,agg in [('best',max),('worst',min)]:
                    compare(agg(v.values()),s[name+'_delta'],key)
                    compare(v[s[name+'_dir']],s[name+'_delta'],key)
    assert not totals
    audit=list(items('audit.csv'))
    assert sum(int(t['included'])for t in audit)==len(rows)
    assert all(int(t['scored'])-int(t['overlap'])==int(t['included']) for t in audit)
    print(f"Paired records {len(rows):,}. Summaries {sum(1 for _ in items('summary.csv')):,}.")
def contrasts(rows,kind='ablation'):
    """Recompute all paired branch comparisons from individual evaluations, including controls."""
    folder=D/kind
    if not (folder/"paired.csv").is_file():
        return
    groups={"g9zero":"x-main","g9alllow":"x-quarter","g9cap":"x-cap"}
    if kind=='features':del groups["g9cap"]
    n=0
    registry=set()
    for g,scope in groups.items():
        curr=[r for r in rows if r["scope"]==scope and r["dataset"]=="GSE90063" and r["budget"]=="zero"]
        stats={}
        inputs=defaultdict(dict)
        for r in curr:
            idx=tuple(r[k] for k in ("unit","target","panel","seed","draw"))
            assert idx not in inputs[r["model"]]
            inputs[r["model"]][idx]=r
        ref=inputs["All"]
        assert len(ref)==36
        for v in items(kind+"/summary.csv"):
            if v["group"]!=g:continue
            k=v["model"]
            assert set(inputs[k])==set(ref)
            for j in ref:
                assert inputs[k][j]["yhash"]==ref[j]["yhash"]
            m={field:fmean(float(r[field]) for r in inputs[k].values()) for field in MET}
            for field in MET:
                compare(m[field],v[field],(g,k,field))
            assert k not in stats
            stats[k]=m
        assert len(stats)==(12 if kind=='ablation' else 6)
        perm=["VecPerm1","VecPerm2","VecPerm3"]
        for p in items(kind+"/paired.csv"):
            if p["group"]!=g:continue
            k=p["model"]
            ctl=p["reference"]
            base=perm if ctl=="PermMean" else [ctl]
            assert (g,k,ctl) not in registry
            registry.add((g,k,ctl))
            for field in MET:
                delta={idx:float(inputs[k][idx][field])-fmean(float(inputs[b][idx][field]) for b in base) for idx in ref}
                compare(fmean(delta.values()),p[field],(g,k,ctl,field))
                if field!="ate_pearson":continue
                assert sum(t>0 for t in delta.values())==int(p["fit_wins"])
                for col,sub in enumerate(["direction","target","panel","seed"]):
                    vals=defaultdict(list)
                    for idx,x in delta.items():
                        vals[idx[col]].append(x)
                    v={s:fmean(x) for s,x in vals.items()}
                    assert len(v)==[12,6,4,3][col]
                    assert sum(t>0 for t in v.values())==int(p[sub+"_wins"])
                    if sub=="seed":
                        for seed,diff in v.items():compare(diff,p["seed"+seed],(g,k,ctl,seed))
                        compare(stdev(v.values()),p["sd_seed"],(g,k,ctl,"sd"))
                    elif sub=="target":
                        compare(fmean(v.values()),p["equal_six"],(g,k,ctl,"six"))
                        compare(fmean(t for j,t in delta.items() if j[1]!="Spi1"),p["exclude_Spi1"],(g,k,ctl,"Spi1"))
                    elif sub=="direction":
                        compare(min(v.values()),p["weakest_direction_value"],(g,k,ctl,"min"))
                        compare(max(v.values()),p["strongest_direction_value"],(g,k,ctl,"max"))
                n+=1
    assert n==len(registry)==(45 if kind=='ablation' else 18)
    print(f"Checked {n} {kind} comparisons, including equal-target and leave-Spi1-out diagnostics.")

def histories(rows):
    wanted=defaultdict(set)
    for r in rows:
        wanted[r['trace']].add((int(r['selected']),int(r['last'])))
    group=defaultdict(dict)
    for r in items('trace-index.csv.gz'):
        group[r['file']][r['trace']]=r
    n=len(wanted);total=0
    for file,table in sorted(group.items()):
        with lzma.open(D/file,'rt',encoding='utf-8')as f:a=json.load(f)
        assert set(a)==set(table)
        for token,t in a.items():
            buf=json.dumps(t,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
            assert hashlib.sha256(buf).hexdigest()[:20]==token
            pos=t['best']-t['first']
            assert len(t['train'])==len(t['val']) and 0<=pos<len(t['val'])
            assert not t['objective']or len(t['objective'])==len(t['val'])
            assert all(z is None or math.isfinite(z) for a0 in [t['train'],t['val'],t['objective']] for z in a0)
            assert t['val'][pos] is not None
            last=t['first']+len(t['train'])-1
            assert wanted.pop(token)=={(t['best'],last)}
            assert (t['first'],t['best'],last)==tuple(int(table[token][k])for k in ('first','best','last'))
            total+=len(t['train'])
    assert not wanted
    print(f"Distinct trace payloads {n:,}. Logged step pairs {total:,}.")
def vectorchecks(rows,folder=None):
    manifest={d['unit']:d for d in items('effect-index.csv')}
    refs=defaultdict(lambda:defaultdict(list))
    for r in rows:refs[r['unit']][r['phash']].append(r)
    assert set(manifest)==set(refs)
    count=scored=0;maxerr=0
    full=folder is not None
    if full:
        folder=Path(folder)
        assert folder.is_dir()
        archives={}
        for f in folder.glob('*.zip'):
            with zipfile.ZipFile(f)as z:
                for name in z.namelist():
                    if name.endswith('.npz'):archives[Path(name).stem]=(f,name)
    for u,fact in manifest.items():
        assert sum(map(len,refs[u].values()))==int(fact['n_runs'])
        assert len(refs[u])==int(fact['n_vectors'])
        if not full and int(fact['example_vectors'])==0:continue
        if full and u in archives:
            f,name=archives[u]
            with zipfile.ZipFile(f) as z:raw=z.read(name)
        else:
            f=(folder if full else D/'examples')/(u+'.npz')
            raw=f.read_bytes()
        if full:assert hashlib.sha256(raw).hexdigest()==fact['sha256'],u
        with np.load(io.BytesIO(raw),allow_pickle=False)as a:
            y=a['y'];keys=a['key'].tolist();matrix=a['p']
            assert len(set(a['genes'].tolist()))==2000
            assert len(keys)==len(matrix)==len(set(keys))==int(fact['n_vectors'if full else 'example_vectors'])
            hy=hashlib.sha256(y.tobytes()).hexdigest()
            for k,p in zip(keys,matrix):
                assert hashlib.sha256(p.tobytes()).hexdigest()==k
                w=metric(y,p);count+=1
                assert k in refs[u]
                for r in refs[u][k]:
                    assert r['yhash']==hy
                    for name,x in zip(MET,w):maxerr=max(maxerr,compare(x,r[name],(kfold(r),name),1e-8))
                    scored+=1
    if full:assert scored==len(rows)
    print(f"Checked {count:,} distinct vectors covering {scored:,} rows. Maximum absolute metric difference {maxerr:.3g}.")
def integrity():
    f=ROOT/'SHA256SUMS'
    if f.is_file():
        n=0
        for line in f.read_text(encoding='utf-8').splitlines():
            k,s=line.split('  ',1)
            assert (ROOT/s).resolve().is_relative_to(ROOT)
            assert digest(ROOT/s)==k,s
            n+=1
        print(f"Files matched {n:,}.")
    for x in items('triplets.csv'):
        assert int(x['train_val_test_overlap'])==0 and int(x['gene_count'])==2000
        if x['budget']=='zero':assert int(x['target_train'])==int(x['target_val'])==0
    for x in items('expanded.csv'):
        assert int(x['target_train'])==int(x['target_val'])==int(x['overlap'])==0
    if (D/'sensitivity.csv').is_file():
        a=list(items('sensitivity.csv'));assert len(a)==108
        assert all(int(x['n_hidden_train'])==int(x['n_hidden_val'])==0 for x in a)
def direct_checks(rows):
    """Verify all specific comparator counts, distinct from wins over the common backbone."""
    if not (D/'matched-controls.csv').is_file():return
    groups=defaultdict(dict)
    for r in rows:
        if r['dataset']!='GSE90063' or r['budget']!='zero':continue
        k=tuple(r[i] for i in ['unit','seed','draw'])
        groups[r['scope'],r['model']][k]=r
    verified=set()
    for row in items('matched-controls.csv'):
        sc,code,ctrl=(row[k] for k in ['scope','model','reference'])
        assert (sc,code,ctrl) not in verified
        left=groups[sc,code]
        right=[groups[sc,t]for t in (('VecPerm1','VecPerm2','VecPerm3')if ctrl=='VecMean'else (ctrl,))]
        assert all(set(a)==set(left) for a in right) and len(left)==int(row['n'])
        dif={}
        for i,v in left.items():
            assert all(v['yhash']==g[i]['yhash'] for g in right)
            dif[i]=float(v['ate_pearson'])-fmean(float(g[i]['ate_pearson']) for g in right)
        compare(fmean(dif.values()),row['delta'],(sc,code,ctrl))
        compare(fmean(float(r['ate_pearson']) for r in left.values()),row['mean'],(sc,code,'mean'))
        compare(float(row['mean'])-float(row['delta']),row['ref'],(sc,code,'control'))
        for j,f in [(0,'wins_dir'),(1,'wins_seed')]:
            means=defaultdict(list)
            for i,d in dif.items():means[i[j]].append(d)
            scores={a:fmean(b)for a,b in means.items()}
            assert int(row[f])==sum(v>0 for v in scores.values())
            if j:
                for a,b in scores.items():compare(b,row['delta_'+a],(sc,code,a))
        verified.add((sc,code,ctrl))
    print(f"Verified {len(verified)} matched comparator records.")
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--effects',help='directory of optional effect archives or unpacked NPZ files')
    parser.add_argument('--step',choices=('all','inputs','scores','curves','effects'),default='all')
    args=parser.parse_args()
    if args.step in ('all','inputs'):integrity()
    if args.step=='inputs':return
    rows=list(items('runs.csv.gz'))
    if args.step in ('all','scores'):
        paired(rows)
        contrasts(rows)
        contrasts(rows,'features')
        direct_checks(rows)
    if args.step in ('all','curves'):histories(rows)
    if args.step in ('all','effects'):vectorchecks(rows,args.effects)
if __name__=='__main__':main()
