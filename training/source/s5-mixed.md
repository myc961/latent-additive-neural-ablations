# 周三 · 组合随机效应的神经网络分支

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `mixed.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `variance_start`

第 5 至 27 行。

```python
def variance_start(x,c,b,degree):
    # Same variance moment initialization for matched and shuffled fits, no use of outcomes outside training.
    values=[]
    for d in (2,3):
        ss=between=denom=0.;width=df=0
        for j in np.unique(b):
            mask=(b==j)&(degree[c]==d)
            if not mask.any():continue
            ix=np.flatnonzero(mask); cc,ii,n=np.unique(c[ix],return_inverse=True,return_counts=True)
            ix=ix[np.argsort(ii,kind='stable')]
            v=x[ix].astype('d')
            means=np.add.reduceat(v,np.r_[0,np.cumsum(n)[:-1]],axis=0)/n[:,None]
            ss+=np.square(v-means.repeat(n,0)).sum()/v.shape[1]
            df+=len(ix)-len(n)
            between+=n@np.square(means-v.mean(0)).mean(1)
            denom+=len(ix)-(n@n)/len(ix)
            width+=len(n)-1
        assert df>0 and denom>0
        sig=ss/df
        tau=max(sig*1e-8,(between-sig*width)/denom)
        assert sig>0 and tau>0
        values.append([sig,tau])
    return np.asarray(values)
```

## `group_map`

第 28 至 45 行。

```python
def group_map(c,b,degree,s,shuffle):
    # Shuffle the group index only; all true doses and batch inputs stay unchanged.
    rng=np.random.default_rng(s+713309)
    lab=c.copy()
    for d in (2,3):
        for j in np.unique(b):
            z=np.flatnonzero((degree[c]==d)&(b==j))
            if shuffle:lab[z]=rng.permutation(c[z])
            assert np.array_equal(np.sort(lab[z]),np.sort(c[z]))
    valid=degree[c]>=2
    assert np.array_equal(lab[~valid],c[~valid])
    assert np.array_equal(degree[lab],degree[c])
    active=np.flatnonzero(valid);keys,ind,n=np.unique(lab[active],return_inverse=True,return_counts=True)
    ids=np.zeros(len(c),np.int64);ids[active]=ind+1
    assert np.array_equal(np.bincount(ids)[1:],n)
    order=active[np.argsort(ind,kind='stable')]
    assert np.array_equal(lab[order],np.repeat(keys,n))
    return lab,ids,keys,n,order
```

## `post`

第 46 至 49 行。

```python
def post(sigma2,tau2,n,sums):
    v=(tau2*sigma2)/(sigma2+n*tau2)
    m=(tau2/(sigma2+n*tau2))*sums
    return m,v
```

## `Mixed`

第 50 至 103 行。

```python
class Mixed:
    def __init__(self,z,s,k,folder):
        self.mc=k in ['MC','Shuffle']
        c,b,x=z['c'],z['b'],z['x'];deg=order_id(z)
        ini=variance_start(x,c,b,deg)
        lab,ids,keys,n,order=group_map(c,b,deg,s,k in ['Shuffle','ExactShuffle'])
        if 'Shuffle' in k:assert (c!=lab).any()
        else:assert (c==lab).all()
        self.rng=torch.Generator(device='cuda');self.rng.manual_seed(s+583101)
        self.ix=tensor(order);self.ids=tensor(ids);self.end=tensor(n.cumsum()-1)
        self.n=tensor(n.astype('f')[:,None]);self.deg=tensor(deg[keys]-2)
        self.sigma=tensor(ini[:,0].astype('f'))
        self.tau=tensor(ini[:,1].astype('f'))
        self.groups=[int((deg[keys]==d).sum()) for d in (2,3)]
        assert min(self.groups)>0 and np.all(np.diff(deg[keys])>=0)
        self.u=torch.zeros((1+len(n),x.shape[1]),device='cuda')
        self.var=torch.zeros((1+len(n),),device='cuda')
        self.meta=dict(type='MC2' if self.mc else 'conditional_expectation',groups=self.groups,
                       group_sha=nphash(lab),train_combinations=len(order),shuffled_rows=int((lab!=c).sum()),
                       sigma2=ini[:,0].tolist(),initial_tau2=ini[:,1].tolist(),draw_seed=s+583101,permutation_seed=s+713309,
                       lambda_fixed=1.,tau_floor_ratio=1.e-8,labels_unchanged=True,zero_at_query=True)
        pack(folder/'assignment.npz',combination=c,random_group=lab,batch=b,keys=keys,n=n,order=deg[keys],ids=ids)
    @torch.no_grad()
    def update(self,net,xx,dd,bc,ref):
        net.eval()
        j=self.ix
        base=T.call(net,xx.index_select(0,ref.index_select(0,j)),dd.index_select(0,j),bc.index_select(0,j))
        residual=xx.index_select(0,j)-base
        # Consecutive sorted group sums, no nondeterministic segmented GPU atomics.
        last=residual.cumsum(0,dtype=torch.float64).index_select(0,self.end)
        sums=torch.cat([last[:1],last[1:]-last[:-1]],0).float()
        sigma=self.sigma.index_select(0,self.deg)[:,None];tau=self.tau.index_select(0,self.deg)[:,None]
        m,v=post(sigma,tau,self.n,sums)
        if self.mc:
            eps=torch.randn((2,)+tuple(m.shape),device='cuda',generator=self.rng)
            samples=m[None]+eps*v.sqrt()[None]
            u=samples.mean(0)
            scatter=(samples[0]-samples[1]).square().sum(1)*.25
        else:
            u=m;scatter=v[:,0]*m.shape[1]
        self.u[1:].copy_(u);self.var[1:].copy_(scatter)
        second=(u.square().sum(1)+scatter)/m.shape[1]
        n2=self.groups[0]
        self.tau=torch.maximum(torch.stack([second[:n2].mean(),second[n2:].mean()]),self.sigma*1.e-8)
        self.info=torch.cat([self.tau,torch.stack([m.square().mean().sqrt(),u.square().mean().sqrt(),(self.n*tau/(sigma+self.n*tau)).mean()])])
        net.train()
    def objective(self,ids,pred,target,mask):
        # E[(f+u-y)^2] = (f+mean(u)-y)^2 + Var(u) per gene (sum over genes).
        key=self.ids.index_select(0,ids)
        resid=pred-target
        raw=(resid.square().sum(1)*mask).sum()
        adj=((resid+self.u.index_select(0,key)).square().sum(1)+self.var.index_select(0,key))
        reg=(adj*mask).sum()
        return raw,(raw+reg)*.5
```

## `numeric_check`

第 104 至 121 行。

```python
def numeric_check():
    # Verify the conjugate mean/variance against a direct covariance inversion and verify the mixed loss gradient.
    import numpy.linalg as la
    rng=np.random.default_rng(41065);errors=[]
    for n in [1,2,17,85]:
        S=.47;T0=.0025;R=rng.normal(size=(n,19));V=S*np.eye(n)+T0*np.ones((n,n))
        x,v=post(S,T0,n,R.sum(0));truth=(T0*np.ones(n))@la.solve(V,R)
        vv=T0-T0**2*np.ones(n)@la.solve(V,np.ones(n))
        errors.extend([np.max(abs(x-truth)),abs(v-vv)])
    w=torch.tensor(rng.normal(size=(37,15)),dtype=torch.float64,requires_grad=True)
    y=torch.tensor(rng.normal(size=(37,15)));u=torch.tensor(rng.normal(size=(2,37,15)))
    class M:pass
    g=M();g.u=u.mean(0);g.ids=torch.arange(37);g.var=.25*(u[0]-u[1]).square().sum(1)
    a,b=Mixed.objective(g,g.ids,w,y,torch.ones(37))
    alt=.5*((w-y).square().sum()+((w[None]+u-y[None]).square().sum((1,2))).mean())
    errors.extend([abs((b-alt).item()),(torch.autograd.grad(b,w)[0]-torch.autograd.grad(alt,w)[0]).abs().max().item()])
    assert max(errors)<1e-9
    return float(max(errors))
```
