# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `TabM/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 19 行。

```python
class RoleAdapter(nn.Module):
    """MiniEnsemble-style input factors. Output averaging is in the latent space."""
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.factors=nn.Parameter(2.*torch.randint(0,2,(4,24),dtype=torch.float32)-1.)
        self.trunk=nn.Sequential(nn.Linear(24,64,bias=False),nn.ReLU(),nn.Linear(64,64,bias=False),nn.ReLU())
        self.heads=nn.Parameter(torch.empty(4,64,32).uniform_(-1/8,1/8))
    def forward(self,index):
        x=self.X.index_select(0,index)
        z=self.trunk(x[:,None,:]*self.factors[None,:,:])
        return torch.bmm(z.transpose(0,1),self.heads).mean(0)
```

## `attach`

第 21 至 29 行。

```python
def attach(net,z,k,s):
    assert k=='TabM'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 34 至 37 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
