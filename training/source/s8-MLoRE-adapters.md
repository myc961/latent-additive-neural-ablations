# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `MLoRE/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 26 行。

```python
class RoleAdapter(nn.Module):
    """Common label path plus sparse low-rank experts shared by the many label combinations."""
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.common=nn.Linear(24,32,bias=False)
        self.down=nn.Linear(24,16,bias=False)
        self.up=nn.Parameter(torch.empty(4,4,32).uniform_(-.5,.5))
        self.gate=nn.Linear(24,4,bias=False)
    def forward(self,index):
        x=self.X.index_select(0,index)
        generic=self.common(x)
        v=self.down(x).reshape(-1,4,4)
        local=torch.bmm(v.transpose(0,1),self.up).transpose(0,1)
        logits=self.gate(x)
        top,ids=logits.topk(2,dim=1)
        weights=F.softmax(top,dim=1)
        ids3=ids.unsqueeze(-1).expand(-1,-1,32)
        return generic+(local.gather(1,ids3)*weights[:,:,None]).sum(1)
```

## `attach`

第 28 至 36 行。

```python
def attach(net,z,k,s):
    assert k=='MLoRE'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 41 至 44 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
