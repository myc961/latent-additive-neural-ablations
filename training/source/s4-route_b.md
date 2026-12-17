# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `route_b.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `formation`

第 4 至 61 行。

```python
def formation(z,tr,flat=False):
 c,b,X=z['c'],z['b'],z['x']
 deg=z['dose'].sum(1).astype(int)[c]
 mask=np.flatnonzero(deg>1)
 G=X.shape[1]
 # Each actual training position maps to its original cell, even when used more than once.
 groups=defaultdict(list)
 for i in mask:groups[(int(deg[i]),int(b[i]),int(c[i]))].append(i)
 recipes=[];new=X.copy()
 for d in [2,3]:
  Q=H=RSS=0.;df=f=0
  across={}
  for j in range(len(z['batch'])):
   ls=[]
   for a,h,l in sorted(q for q in groups if q[:2]==(d,j)):
    pos=np.asarray(groups[a,h,l]);ident,idx,rep=np.unique(tr[pos],return_index=True,return_counts=True)
    assert np.all(c[pos]==l) and np.all(b[pos]==j)
    raw=X[pos[idx]].astype('d')
    n=len(idx);m=raw.mean(0)
    mw=X[pos].mean(0,dtype='d')
    assert np.allclose(mw,np.average(raw,axis=0,weights=rep),rtol=0,atol=1.e-12)
    RSS+=np.square(raw-m).sum()/G;df+=n-1
    ls.append((pos,l,n,len(pos)**2/(rep@rep),m,mw))
   if not ls:continue
   across[j]=ls;n=np.array([q[2] for q in ls],float)
   means=np.stack([q[4] for q in ls])
   pop=np.average(means,axis=0,weights=n)
   Q+=float(n@np.square(means-pop).mean(1))
   H+=n.sum()-(n@n)/n.sum();f+=len(n)-1
  sig=RSS/df if df else 0.
  tau=max(0.,(Q-sig*f)/H) if H>0 else 0.
  for j,ls in across.items():
   n=np.array([q[3] for q in ls]);size=np.array([len(q[0]) for q in ls]);means=np.stack([q[5] for q in ls])
   names=[z['names'][q[1]] for q in ls];a=np.zeros(len(ls))
   prior=means.copy()
   if len(ls)>1 and sig>0 and H>0:
    V=sig/n;precision=1/(tau+V);other=precision.sum()-precision
    assert np.all(other>0)
    prior=(precision@means-precision[:,None]*means)/other[:,None]
    a=V/(V+tau+1/other)
    # Direct exclusion check on the smallest and largest groups.
    for h in {n.argmin(),n.argmax()}:
     rem=np.arange(len(n))!=h
     assert np.allclose(prior[h],np.average(means[rem],0,weights=precision[rem]),atol=1.e-9)
   assert np.all((a>=0)&(a<=1))
   av=float(np.average(a,weights=size))
   for h,(pos,l,cnt,eff,_,m) in enumerate(ls):
    weight=av if flat else a[h]
    delta=(prior[h]-m)*weight
    new[pos]=X[pos]+delta
    aim=weight*prior[h]+(1-weight)*m
    dev=np.max(abs(new[pos].mean(0,dtype='d')-aim))
    assert dev<2.e-6
    recipes.append(dict(batch=str(z['batch'][j]),order=d,condition=names[h],condition_id=l,slots=len(pos),distinct=cnt,effective=float(eff),within=sig,between=tau,within_df=df,prior_groups=len(ls)-1,alpha=float(weight),alpha_individual=float(a[h]),alpha_fixed=av,shift_rms=float(np.sqrt(np.mean(delta**2))),max_mean_error=float(dev)))
 assert np.array_equal(X[deg<2],new[deg<2]) and np.isfinite(new).all()
 assert sum(x['slots'] for x in recipes)==len(mask)
 stats=dict(mode='flat' if flat else 'individual',affected_slots=len(mask),affected_unique=len(np.unique(tr[mask])),groups=len(recipes),weighted_a=float(np.average([v['alpha'] for v in recipes],weights=[v['slots'] for v in recipes])),target_sha=nphash(new),min_target=float(new.min()),negative_training_entries=int((new<0).sum()),no_variant_singles=True)
 return new,recipes,stats
```
