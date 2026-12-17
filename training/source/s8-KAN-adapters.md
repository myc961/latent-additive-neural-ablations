# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `KAN/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 20 行。

```python
class RoleAdapter(nn.Module):
    """Piecewise linear spline edge functions on continuous label projections."""
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.register_buffer('knots',torch.linspace(-1,1,9))
        self.encode=nn.Linear(24,16,bias=False)
        self.edges=nn.Linear(16*9,32,bias=False)
    def forward(self,index):
        h=torch.tanh(self.encode(self.X.index_select(0,index)))
        b=F.relu(1.-4.*torch.abs(h.unsqueeze(-1)-self.knots))
        b0=F.relu(1.-4.*torch.abs(self.knots))
        return self.edges((b-b0).flatten(1))
```

## `attach`

第 22 至 30 行。

```python
def attach(net,z,k,s):
    assert k=='KAN'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 35 至 38 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
