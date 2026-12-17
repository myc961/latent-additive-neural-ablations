# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `CODEX/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 18 行。

```python
class RoleAdapter(nn.Module):
    """Tied across contexts, untied across treatments. No context-specific fitted parameters."""
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.hidden=nn.Linear(32,24*8,bias=False)
        self.mix=nn.Linear(24*8,32,bias=False)
    def forward(self,index,h):
        state=F.silu(self.hidden(h)).view(-1,24,8)
        active=self.X.index_select(0,index).unsqueeze(-1)
        return self.mix((state*active).flatten(1))
```

## `attach`

第 20 至 28 行。

```python
def attach(net,z,k,s):
    assert k=='CODEX'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 33 至 36 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx,h)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
