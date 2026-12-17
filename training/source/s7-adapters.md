# 周三 · CDS 适配

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `adapters.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `tokens`

第 9 至 26 行。

```python
def tokens(dose):
    # For each condition, rotate every active label as a focal target. Others are one multi-hot mean.
    x=np.zeros((len(dose),3,2,24),dtype='f')
    weights=np.zeros((len(dose),3,2,1),dtype='f')
    for i,row in enumerate(dose):
        members=np.flatnonzero(row);n=len(members)
        assert n<=3
        for slot,j in enumerate(members):
            x[i,slot,0,j]=1
            if n>1:
                x[i,slot,1]=(row-x[i,slot,0])/(n-1)
                weights[i,slot,:,0]=1/(2*n)
            else:
                # Duplicate A inside the two identical attention tokens, then explicitly mask out the background output.
                x[i,slot,1]=x[i,slot,0]
                weights[i,slot,0,0]=1
    assert np.allclose(weights.sum((1,2,3)),(dose.sum(1)>0).astype('f'))
    return x,weights
```

## `RoleAttention`

第 28 至 42 行。

```python
class RoleAttention(nn.Module):
    """Multi-head self-attention on a 2-token sequence with readout at one role, bias free."""
    def __init__(self,slot):
        super().__init__()
        self.slot=slot
        self.qkv=nn.Linear(24,96,bias=False)
        self.output=nn.Linear(32,32,bias=False)
    def forward(self,x):
        # Flatten batch and 3 rotations, keep 4 separate heads of width 8.
        q,k,v=self.qkv(x).view(-1,2,3,4,8).unbind(dim=2)
        query=q[:,self.slot]
        # Softmax on two logits is exactly sigmoid of their difference.
        p=torch.sigmoid(((k[:,0]-k[:,1])*query).sum(-1,keepdim=True)/math.sqrt(8))
        out=v[:,1]+p*(v[:,0]-v[:,1])
        return F.normalize(self.output(out.reshape(-1,32)),dim=-1,eps=1e-6).view(-1,3,32)
```

## `RoleAdapter`

第 44 至 56 行。

```python
class RoleAdapter(nn.Module):
    def __init__(self,dose):
        super().__init__()
        x,w=tokens(dose)
        self.register_buffer('X',torch.from_numpy(x),persistent=False)
        self.register_buffer('W',torch.from_numpy(w),persistent=False)
        self.focus=RoleAttention(0)
        self.partners=RoleAttention(1)
    def reduce(self,x,w):
        a=self.focus(x);b=self.partners(x)
        return (w[:,:,0]*a+w[:,:,1]*b).sum(1)
    def forward(self,index):
        return self.reduce(self.X.index_select(0,index),self.W.index_select(0,index))
```

## `attach`

第 58 至 66 行。

```python
def attach(net,z,k,s):
    assert k=='CDS'
    rng=torch.cuda.get_rng_state()
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        g=RoleAdapter(z['dose'])
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),heads=4,head_width=8,labels=nphash(z['dose']))
```

## `estimate`

第 71 至 74 行。

```python
def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)
```

## `validate`

第 76 至 80 行。

```python
@torch.inference_mode()
def validate(net,val,indices):
    net.eval()
    x,d,b,y=val
    return (estimate(net,x,d,b,indices)-y).square().sum(1).double().mean().item()/2000
```

## `queries`

第 82 至 95 行。

```python
@torch.inference_mode()
def queries(net,z,x,ctrl,disable=False):
    net.eval()
    nb=len(ctrl);nk=len(z['voc']);out=[]
    vc=net.pert_encoder(torch.eye(nk,device='cuda'))
    ids=torch.arange(1,nk+1,device='cuda')
    if not disable:vc=vc+net.gmodule(ids)
    for j,ix in enumerate(ctrl):
        xx=tensor(x[ix]);cb=torch.eye(nb,device='cuda')[j].expand(len(ix),-1)
        h=net.gene_encoder(torch.cat([xx,cb],1))
        h=h.unsqueeze(0)+vc.unsqueeze(1)
        y=net.decoder(torch.cat((h,cb.unsqueeze(0).expand(nk,-1,-1)),2).reshape(nk*len(ix),-1),library_size=None)
        out.append(y.view(nk,len(ix),-1).double().mean(1).cpu().numpy()-z['ctrl'][j])
    return np.stack(out)
```
