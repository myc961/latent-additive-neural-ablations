# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `IHNN/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 31 行。

```python
class RoleAdapter(nn.Module):
    """Truncated bidirectional node/hyperedge updates, retaining full triple identities."""
    def __init__(self,z):
        super().__init__()
        x=z['dose']
        seen=np.bincount(z['c'],minlength=len(x))>0
        keep=(x.sum(1)>1)&seen
        edges=x[keep].astype('d')
        assert len(edges)==624 and (edges.sum(0)>0).all()
        b=edges/np.sqrt(edges.sum(0,keepdims=True)*edges.sum(1,keepdims=True))
        n=x/np.maximum(x.sum(-1,keepdims=True),1.)
        self.register_buffer('X',torch.from_numpy(n.astype('f')))
        self.register_buffer('inc',torch.from_numpy(b.astype('f')))
        self.register_buffer('edges',torch.from_numpy(np.flatnonzero(keep).astype('int64')))
        self.init=nn.Linear(24,32,bias=False)
        self.W=nn.Linear(32,32,bias=False)
    def forward(self,index):
        raw=self.init(self.X)
        v0=raw[1:25]; e0=raw.index_select(0,self.edges)
        v=torch.tanh(v0);e=torch.tanh(e0)
        for _ in range(3):
            v,e=torch.tanh(v0+self.W(self.inc.T@e)),torch.tanh(e0+self.W(self.inc@v))
        table=torch.cat((raw[:1],v,e))
        return table.index_select(0,index)
```

## `attach`

第 33 至 41 行。

```python
def attach(net,z,k,s):
    assert k=='IHNN'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z)
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 46 至 49 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
