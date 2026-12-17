# 周三起 · 独立支路筛选

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `QPool/adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `RoleAdapter`

第 8 至 27 行。

```python
class RoleAdapter(nn.Module):
    def __init__(self,dose):
        super().__init__()
        # A fixed-width representation whose sorted values give 0, .5, 1 quantiles.
        maps=np.zeros((len(dose),3,dose.shape[1]),dtype=np.float32)
        eye=np.eye(dose.shape[1],dtype=np.float32)
        for j,row in enumerate(dose):
            i=np.flatnonzero(row)
            if not len(i):continue
            assert len(i)<=3 and np.all(row[i]==1.)
            maps[j,:len(i)]=eye[i]
            maps[j,len(i):]=eye[i].mean(0)
        self.register_buffer('members',torch.from_numpy(maps),persistent=False)
        self.E=nn.Parameter(torch.randn(24,32)*.18)
        self.read=nn.Sequential(nn.Linear(96,64,bias=False),nn.SiLU(),nn.Linear(64,32,bias=False))
    def forward(self,index):
        a=self.members.index_select(0,index)@self.E
        low=a.amin(1);high=a.amax(1)
        mid=(a.sum(1)-low)-high
        return self.read(torch.cat((low,mid,high),1))
```

## `attach`

第 28 至 36 行。

```python
def attach(net,z,k,s):
    assert k=='QPool'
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
