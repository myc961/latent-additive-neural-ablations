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
    assert all(r['scope'].startswith(('local-', 'sub-')) for r in rows)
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
                assert len(v)==12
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
def ranking():
    scores={(r["scope"],r["model"]):r for r in items("summary.csv")
            if r["dataset"]=="GSE90063" and r["budget"]=="zero"
            and r["scope"] in ("local-main","local-label")}
    ranked=list(items("ranking.csv"))
    names=[(r["scope"],r["code"])for r in ranked]
    assert len(set(names))==len(names)==97
    assert set(names)<=scores.keys()
    labels={r["method"]:r["change_location"] for r in items("locations.csv")}
    assert len(labels)==123 and all(labels.values())
    locations={r["method"]:r for r in items("locations.csv")}
    modules={name:r["backbone_module"] for name,r in locations.items()}
    assert {name for name,label in modules.items() if label.startswith("是·")} == {
        "label-Depth","label-Guide","label-DepthShuffle","label-GuideShuffle"}
    assert {name for name,label in modules.items() if label=="原版"} == {"label-Base","t-Base"}
    for name,r in locations.items():
        assert r["module_reason"] and r["prediction_path"] and r["backbone_module"]
        page=(ROOT/r["method_file"]).read_text(encoding="utf-8-sig")
        assert "**"+r["backbone_module"]+"**" in page and r["module_reason"] in page, name
    last=math.inf
    for pos,q in enumerate(ranked,1):
        assert int(q["position"])==pos
        assert q["change_location"]==labels[q["original_file"]]
        for field in ("backbone_module","prediction_path"):
            assert q[field]==locations[q["original_file"]][field]
        assert (ROOT/"methods"/(q["original_file"]+".md")).is_file()
        row=scores[q["scope"],q["code"]]
        assert q["seeds"]==row["n_seed"]
        assert q["directions"]==row["wins_dir"]+"/"+row["n_dir"],q["code"]
        now=float(row["ate_pearson"])
        assert now<=last
        last=now
        for name,key in [("ate_pearson","ate_pearson"),("reference","ref_pearson"),("change","delta")]:
            compare(q[name],row[key],(q["code"],name),5.01e-7)
    print(f"Ranking and reference pairs verified for {len(ranked)} rows.")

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
        if full:
            assert len(raw)==int(fact['archive_bytes'])
            assert hashlib.sha256(raw).hexdigest()==fact['archive_sha256'],u
        with np.load(io.BytesIO(raw),allow_pickle=False)as a:
            y=a['y'];keys=a['key'].tolist();matrix=a['p']
            assert len(set(a['genes'].tolist()))==2000
            assert len(keys)==len(matrix)==len(set(keys))
            if full:
                # Versioned archives also include other studies. Only score the current manifest.
                assert set(refs[u]) <= set(keys)
            else:
                assert len(keys)==int(fact['example_vectors'])
            hy=hashlib.sha256(y.tobytes()).hexdigest()
            for k,p in zip(keys,matrix):
                assert hashlib.sha256(p.tobytes()).hexdigest()==k
                if full and k not in refs[u]:continue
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
    assert {x['unit'] for x in items('triplets.csv')}=={x['unit'] for x in items('effect-index.csv')}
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
        right=[groups[sc,ctrl]]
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
        ranking()
        direct_checks(rows)
    if args.step in ('all','curves'):histories(rows)
    if args.step in ('all','effects'):vectorchecks(rows,args.effects)
if __name__=='__main__':main()
