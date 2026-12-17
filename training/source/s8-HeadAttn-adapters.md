# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `HeadAttn/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 26 行。

```python
class RoleAdapter(nn.Module):
    def __init__(self,z):
        super().__init__()
        dose=z['dose']
        count=np.bincount(z['c'].astype(int),minlength=len(dose))
        many=(dose.sum(1)>1)&(count>=50)
        assert many.sum()==17 and int(((dose.sum(1)>1)&(count<50)).sum())==607
        small=np.clip((50-count)/50,0,1)*(dose.sum(1)>0)
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.register_buffer('anchor',torch.from_numpy(dose[many]))
        self.register_buffer('gate',torch.from_numpy(small.astype('f').reshape(-1,1)))
        self.E=nn.Parameter(torch.randn(24,32)*.18)
        self.read=nn.Sequential(nn.Linear(32,64,bias=False),nn.SiLU(),nn.Linear(64,32,bias=False))
    def forward(self,index):
        q=F.normalize(self.X.index_select(0,index)@self.E,dim=1,eps=1e-6)
        a=F.normalize(self.anchor@self.E,dim=1,eps=1e-6)
        weights=F.softmax((q@a.T)*5.,dim=-1)
        delta=weights@a-q
        return self.read(delta)*self.gate.index_select(0,index)
```

## `attach`

第 27 至 35 行。

```python
def attach(net,z,k,s):
    assert k=='HeadAttn'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z)
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']))
```

## `estimate`

第 40 至 43 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```
