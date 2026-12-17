# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `OptFusion/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 31 行。

```python
class RoleAdapter(nn.Module):
    """A single soft operation-selection edge from observed cell state and dosage."""
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.proj=nn.Linear(24,32,bias=False)
        self.cstate=nn.Linear(32,32,bias=False)
        self.cdose=nn.Linear(32,32,bias=False)
        self.astate=nn.Linear(32,1,bias=False)
        self.adose=nn.Linear(32,1,bias=False)
        self.mix=nn.Parameter(torch.zeros(4))
    def forward(self,index,h):
        p=self.proj(self.X.index_select(0,index))
        z=self.cstate(h)
        a=self.astate(h)
        b=self.adose(p)
        weight=torch.sigmoid(b-a)
        zero_weight=torch.sigmoid(-a)
        add=p
        prod=p*h
        concat=F.silu(z+self.cdose(p))-F.silu(z)
        attend=weight*p+(zero_weight-weight)*h
        combo=torch.stack([add,prod,concat,attend],dim=-1)
        return combo@self.mix.softmax(dim=0)
```

## `attach`

第 33 至 41 行。

```python
def attach(net,z,k,s):
    assert k=='OptFusion'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 46 至 49 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx,h)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
