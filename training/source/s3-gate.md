# 周二 · 模拟隐藏、方向约束与门控

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `gate.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `edge`

第 16 至 24 行。

```python
def edge(m,v,T,order,j,k):
    # Only this partner's measured single is visible. No j single or l single.
    a,b=int(order[j]),int(order[k])
    c=7^a^b
    assert a!=b and c in (1,2,4)
    y=m[:,b]
    x=np.stack([y,m[:,a|b]-y,m[:,7]-m[:,b|c],y+m[:,a|c]-m[:,b|c],T[:,j],y+T[:,j]-T[:,k]],-1)
    noise=np.stack([v[:,b]+v[:,0],v[:,a|b]+v[:,b],v[:,7]+v[:,b|c],v[:,b]+v[:,0]+v[:,a|c]+v[:,b|c]],-1)
    return x,noise
```

## `make_edges`

第 25 至 38 行。

```python
def make_edges(z,si,check=False):
    m=z['mean'];v=z['var'];T=z['aux'][si];order=z['order'];vis=sorted(map(int,z['sel']))
    pairs=[(j,k) for j in range(3) for k in vis if k!=j]
    x=[];n=[]
    for j,k in pairs:
        a,b=edge(m,v,T,order,j,k)
        if check:
            m2=m.copy();v2=v.copy()
            for l in range(3):
                if l!=k:m2[:,order[l]]=np.nan;v2[:,order[l]]=np.nan
            a2,b2=edge(m2,v2,T,order,j,k)
            assert np.array_equal(a,a2) and np.array_equal(b,b2)
        x.append(a);n.append(b)
    return np.ascontiguousarray(np.stack(x),dtype='f4'),np.ascontiguousarray(np.stack(n),dtype='f4'),pairs
```

## `design`

第 39 至 55 行。

```python
def design(x,n,seed):
    # Scale per directed edge and capture, over genes and candidates. No training labels.
    def norm(i,k):
        sc=np.sqrt(np.mean(x[...,:k]**2,axis=(-1,-2),keepdims=True)+1.e-10)
        a=np.arcsinh((x-x[...,i:i+1])/sc) if i is not None else np.arcsinh((x-x[...,:k].mean(-1,keepdims=True))/sc)
        a[...,k:]=0
        return a,np.arcsinh(np.sqrt(n)/sc)
    a,b=norm(4,6)
    c,d=norm(None,4)
    plain=np.concatenate([a,b],axis=-1)
    mats=np.broadcast_to(plain,(len(ARMS),*plain.shape)).copy()
    mats[0]=0;mats[1,...,6:]=0;mats[2,...,:6]=0
    perm=np.random.default_rng(int(seed)+13211).permutation(n.shape[-2])
    mats[4,...,6:]=b[:,:,perm,:]
    mats[6,...,:6]=c;mats[6,...,6:]=d
    assert np.isfinite(mats).all() and mats.dtype==np.float32
    return mats
```

## `Mixer`

第 56 至 73 行。

```python
class Mixer(nn.Module):
    def __init__(self,seed,device='cuda'):
        super().__init__()
        torch.manual_seed(int(seed))
        self.count=len(ARMS)
        def replicate(x):
            return nn.Parameter(x.unsqueeze(0).repeat(self.count,1,1).to(device))
        first=nn.Linear(10,16)
        self.W=replicate(first.weight.T);self.b=replicate(first.bias.view(1,16))
        self.V=replicate(torch.zeros(16,6));self.c=replicate(torch.zeros(1,6))
        mask=torch.zeros(self.count,1,6,device=device)
        mask[-1,:,4:]=-torch.inf
        self.register_buffer('mask',mask)
    def forward(self,m,x):
        hidden=torch.tanh(torch.bmm(m.flatten(1,3),self.W)+self.b)
        y=(torch.bmm(hidden,self.V)+self.c+self.mask).softmax(-1)
        alpha=y.view(self.count,*x.shape)
        return (alpha*x[None]).sum(-1),alpha
```

## `combine`

第 74 至 75 行。

```python
def combine(z,pairs,idx):
    return torch.stack([z[:,[i for i,(a,b) in enumerate(pairs) if a==j]].mean(1) for j in idx],2)
```

## `targets`

第 76 至 82 行。

```python
def targets(z,dev):
    vis=list(map(int,z['sel']))
    a=torch.as_tensor(z['train'],dtype=torch.float32,device=dev)
    labels=a.unsqueeze(0).repeat(len(ARMS),1,1,1)
    labels[5]=torch.roll(a,1,dims=1)
    val=torch.as_tensor(z['val'],dtype=torch.float32,device=dev)
    return vis,labels,val
```

## `fit`

第 83 至 126 行。

```python
def fit(z,si,check=False):
    dev='cuda';seed=int(z['seeds'][si])
    x,n,pairs=make_edges(z,si,check)
    mats=design(x,n,seed)
    v,labels,val=targets(z,dev)
    use=[i for i,(j,k) in enumerate(pairs) if j in v]
    trpairs=[pairs[i] for i in use]
    assert len(use)==len(v)*(len(v)-1)
    x=torch.from_numpy(x).to(dev);m=torch.from_numpy(mats).to(dev)
    xt=x[use];mt=m[:,use].contiguous()
    net=Mixer(seed,dev)
    opt=torch.optim.Adam(net.parameters(),lr=RATE,foreach=False)
    params=list(net.parameters())
    snap=[torch.empty((NSTEP+1,*a.shape),device=dev) for a in params]
    history=[]
    for step in range(NSTEP+1):
        q,_=net(mt,xt)
        out=combine(q,trpairs,v)
        loss=(out-labels).square().mean((1,2,3))
        with torch.no_grad():
            vl=(out-val).square().mean((1,2,3))
            history.append(torch.stack([loss.detach(),vl],1))
            for a,h in zip(params,snap):h[step].copy_(a)
        if step<NSTEP:
            opt.zero_grad(set_to_none=True)
            loss.sum().backward()
            opt.step()
    with torch.no_grad():
        curve=torch.stack(history,0).cpu().numpy()
        best=curve[:,:,1].argmin(0)
        assert np.isfinite(curve).all()
        take=torch.as_tensor(best,device=dev)
        ix=torch.arange(len(ARMS),device=dev)
        fixed={name:t[take,ix] for (name,_),t in zip(net.named_parameters(),snap)}
        for name,p in net.named_parameters():p.copy_(fixed[name])
        pred,alpha=net(m,x)
        G=combine(pred,pairs,[0,1,2])
        avgw=combine(alpha,pairs,[0,1,2]).mean((1,3))
        vcheck=(G[:,:,v]-val).square().mean((1,2,3)).cpu().numpy()
        assert np.allclose(vcheck,curve[best,np.arange(len(ARMS)),1],rtol=2.e-5,atol=2.e-8)
        assert torch.allclose(avgw.sum(-1),torch.ones_like(avgw[:,:,0]),atol=1.e-5)
        simple=combine(x.permute(3,0,1,2),pairs,[0,1,2])
        allp=torch.cat([G,simple,simple.mean(0,keepdim=True),simple[:4].mean(0,keepdim=True)],0)
        return dict(pred=allp.cpu().numpy(),curve=curve,best=best,weights=avgw.cpu().numpy(),**{k:a.cpu().numpy() for k,a in fixed.items()})
```

## `coeff`

第 127 至 136 行。

```python
def coeff(z,si,g):
    sel=z['sel'];val=z['val']
    out=[]
    for k in ['Base','Tune001']:
        ref=z[k][si][:,sel]
        delta=g.astype('f8')[:,:,sel]-ref
        num=np.sum((val-ref)*delta,axis=(1,2,3))
        den=np.sum(delta**2,axis=(1,2,3))
        out.append(np.clip(num/np.maximum(den,1.e-25),0,1))
    return np.stack(out)
```
