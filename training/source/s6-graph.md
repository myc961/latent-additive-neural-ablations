# 周三 · DCDA 与两种对照

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `graph.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `adjacency`

第 9 至 52 行。

```python
def adjacency(z,kind,seed):
    X=z['dose']
    n,k=X.shape
    assert kind in ARMS and (n,k)==(649,24)
    assert np.array_equal(X[1:k+1],np.eye(k)) and not X[0].any()
    assert np.isin(X,[0.,1.]).all() and np.array_equal(z['names'][1:k+1],z['voc'])
    order=X.sum(1).astype(int)
    combos=np.unique(z['c'][order[z['c']]>=2])
    # Strictly require that every combination node has a training observation.
    assert np.array_equal(combos,np.arange(k+1,n))
    assert np.array_equal(np.unique(order[combos],return_counts=True)[1],[246,378])
    member=X[combos].astype(np.uint8)
    assert (member.sum(0)>0).all()
    single=slice(1,k+1)
    true=np.eye(n,dtype=np.uint8)
    true[0,0]=0
    true[single,single]=((member.astype('i4').T@member)>0).astype('u1')
    true[combos,single]=member
    true[single,combos]=member.T
    perm=np.arange(n)
    if kind=='Shuffle':
        rng=np.random.default_rng([seed,20261216,721])
        for w in [2,3]:
            ids=np.flatnonzero(order==w)
            # A random cycle within each order keeps degrees exactly fixed.
            seq=rng.permutation(ids)
            perm[seq]=np.roll(seq,1)
        assert (perm[combos]!=combos).all()
    a=true[np.ix_(perm,perm)]
    assert np.array_equal(a.sum(1),true.sum(1)) and np.array_equal(a,a.T)
    if kind=='Self':
        a=np.eye(n,dtype=np.uint8);a[0,0]=0
    neighbors=a[combos,single]
    if kind=='DCDA':assert np.array_equal(member,neighbors)
    if kind=='Shuffle':
        assert not (member==neighbors).all(1).any()
        assert np.array_equal(member.sum(0),neighbors.sum(0))
        assert np.array_equal(member.sum(1),neighbors.sum(1))
    assert a[0].sum()==0 and np.all(np.diag(a)[1:]==1)
    out=a.astype('f')/np.maximum(1,a.sum(1,keepdims=True).astype('f'))
    assert np.allclose(out[1:].sum(1),1) and not out[0].any()
    summary=dict(arm=kind,seed=int(seed),n_targets=k,combos=len(combos),edges_no_loops=int((a.sum()-np.trace(a))//2),
        incidence=int(neighbors.sum()),shared_incidence=int((member*neighbors).sum()),hash=nphash(a),identities=nphash(X))
    return out,perm,summary
```

## `GraphAdapter`

第 54 至 68 行。

```python
class GraphAdapter(nn.Module):
    # The first aggregation is constant because node input is a fixed identity vector.
    # A @ (X @ W1) == (A @ X) @ W1. Second aggregation is computed only for queried rows.
    def __init__(self,X,adj):
        super().__init__()
        self.register_buffer('A',torch.from_numpy(adj),persistent=False)
        self.register_buffer('P',torch.from_numpy(adj@X),persistent=False)
        self.register_buffer('mask',torch.from_numpy((X.sum(1)>0).astype('f')[:,None]),persistent=False)
        self.l1=nn.Linear(X.shape[1],32)
        self.l2=nn.Linear(32,32)
    def forward(self,index):
        h=F.relu(self.l1(self.P))
        msg=self.A.index_select(0,index)@h
        y=F.normalize(self.l2(msg),dim=1)
        return self.mask.index_select(0,index)*y
```

## `attach`

第 70 至 81 行。

```python
def attach(net,z,k,s):
    adj,perm,meta=adjacency(z,k,s)
    rng=torch.cuda.get_rng_state()
    # CPU-only isolated initialization, no perturbation of dropout or backbone.
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=GraphAdapter(z['dose'],adj)
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    meta['initial']=signature(g)
    meta['added']=sum(v.numel() for v in g.parameters())
    return meta
```

## `estimate`

第 86 至 89 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```

## `validate`

第 91 至 95 行。

```python
@torch.inference_mode()
def validate(net,val,indices):
    net.eval()
    x,d,b,y=val
    return (estimate(net,x,d,b,indices)-y).square().sum(1).double().mean().item()/2000
```

## `queries`

第 97 至 110 行。

```python
@torch.inference_mode()
def queries(net,z,x,ctrl,disable=False):
    net.eval()
    nb=len(ctrl);nk=len(z['voc']);out=[]
    vc=net.pert_encoder(torch.eye(nk,device='cuda'))
    ids=torch.arange(1,nk+1,device='cuda')
    if not disable:vc=vc+net.gmodule(ids)
    for j,ix in enumerate(ctrl):
        xx=tensor(x[ix]);cb=torch.eye(nb,device='cuda')[j].expand(len(ix),-1)
        h=net.gene_encoder(torch.cat([xx,cb],1))
        h=h.unsqueeze(0)+vc.unsqueeze(1)
        y=net.decoder(torch.cat((h,cb.unsqueeze(0).expand(nk,-1,-1)),2).reshape(nk*len(ix),-1),library_size=None)
        out.append(y.view(nk,len(ix),-1).double().mean(1).cpu().numpy()-z['ctrl'][j])
    return np.stack(out)
```
