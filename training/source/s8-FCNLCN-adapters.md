# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `FCNLCN/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 18 至 28 行。

```python
class RoleAdapter(nn.Module):
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.E=nn.Parameter(torch.randn(24,4)*.5)
        self.first=Cross()
        self.second=Cross()
        self.out=nn.Linear(96,32,bias=False)
    def forward(self,index):
        x=self.X.index_select(0,index)[:,:,None]*self.E
        return self.out(self.second(x,self.first(x,x)).flatten(1))
```

## `attach`

第 30 至 38 行。

```python
def attach(net,z,k,s):
    assert k=='FCNLCN'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 43 至 46 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
