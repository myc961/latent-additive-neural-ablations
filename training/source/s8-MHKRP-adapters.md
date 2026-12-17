# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `MHKRP/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 21 行。

```python
class RoleAdapter(nn.Module):
    """QNN-alpha-inspired column-wise multi-product, suppressing self interactions."""
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.register_buffer('allow',1.-torch.eye(24)[None,:,:],persistent=False)
        self.project=nn.Parameter(torch.empty(4,24,24).uniform_(-24**-.5,24**-.5))
        self.read=nn.Sequential(nn.Linear(24,64,bias=False),nn.SiLU(),nn.Linear(64,32,bias=False))
    def forward(self,index):
        x=self.X.index_select(0,index)
        p=F.linear(x,(self.project*self.allow).flatten(0,1)).reshape(-1,4,4,6)
        # Per head, sum the four column products. The baseline already contains the main effect.
        y=(x.reshape(-1,4,6)*p.relu().sum(dim=1)).flatten(1)
        return self.read(y)
```

## `attach`

第 22 至 30 行。

```python
def attach(net,z,k,s):
    assert k=='MHKRP'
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
