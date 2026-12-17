# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `FMBPerm/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 25 至 37 行。

```python
class RoleAdapter(nn.Module):
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.register_buffer('pairs',torch.triu_indices(24,24,offset=1),persistent=False)
        self.E=nn.Parameter(torch.randn(24,16)*.25)
        self.read=nn.Sequential(nn.Linear(276,64,bias=False),nn.SiLU(),nn.Linear(64,32,bias=False))
    def forward(self,index):
        i,j=self.pairs.unbind(0)
        a=self.X.index_select(0,index)
        g=self.E@self.E.T
        x=(a.index_select(1,i)*a.index_select(1,j))*g[i,j]
        return self.read(x)
```

## `attach`

第 39 至 47 行。

```python
def attach(net,z,k,s):
    assert k=='FMBPerm'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'][remap(z)])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']),alternative=nphash(z['dose'][remap(z)]))
```

## `estimate`

第 52 至 55 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
