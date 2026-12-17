# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `PrePR/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 24 至 43 行。

```python
class RoleAdapter(nn.Module):
    """Control-only coexpression GAT. Gene IDs are separate from the intervention vocabulary."""
    def __init__(self,z):
        super().__init__()
        f,a=control_graph(z)
        self.register_buffer('X',torch.from_numpy(z['dose']),persistent=False)
        self.register_buffer('nodes',torch.from_numpy(f))
        self.register_buffer('allowed',torch.from_numpy(a))
        self.W=nn.Linear(2,8,bias=False)
        self.att=nn.Linear(8,2,bias=False)
        self.pool=nn.Linear(64*8,32,bias=False)
        self.cue=nn.Linear(24,32,bias=False)
    def graph(self):
        h=self.W(self.nodes)
        a=self.att(h)
        score=F.leaky_relu(a[:,:,0,None]+a[:,None,:,1],.2)
        alpha=F.softmax(score.masked_fill(~self.allowed,-10000.),dim=-1)
        return self.pool(F.elu(torch.bmm(alpha,h)).flatten(1))
    def forward(self,index,bc):
        return self.cue(self.X.index_select(0,index))*torch.tanh(bc@self.graph())
```

## `attach`

第 45 至 53 行。

```python
def attach(net,z,k,s):
    assert k=='PrePR'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z)
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 58 至 61 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx,bc)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
