# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `QuANN/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 30 行。

```python
class RoleAdapter(nn.Module):
    """Neuralized Kolmogorov mean via additive coupling and its analytic inverse."""
    def __init__(self,dose):
        super().__init__()
        w=dose/np.maximum(dose.sum(1,keepdims=True),1.)
        self.register_buffer('W',torch.from_numpy(w),persistent=False)
        self.E=nn.Parameter(.2*torch.randn(24,32))
        self.left=nn.Linear(16,16,bias=False)
        self.right=nn.Linear(16,16,bias=False)
        self.out=nn.Linear(32,32,bias=False)
    def trans(self,x):
        a,b=x.chunk(2,dim=1)
        a=a+torch.tanh(self.left(b))
        b=b+torch.tanh(self.right(a))
        return torch.cat([a,b],1)
    def inv(self,x):
        a,b=x.chunk(2,dim=1)
        b=b-torch.tanh(self.right(a))
        a=a-torch.tanh(self.left(b))
        return torch.cat([a,b],1)
    def forward(self,index):
        pooled=self.W.index_select(0,index)@self.trans(self.E)
        return self.out(self.inv(pooled))
```

## `attach`

第 32 至 40 行。

```python
def attach(net,z,k,s):
    assert k=='QuANN'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 45 至 48 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
