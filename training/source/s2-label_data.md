# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `label_data.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `WithInfo`

第 7 至 14 行。

```python
class WithInfo(Variant):
    def __init__(self,nb,which,seed,k):
        super().__init__(nb,which,seed)
        self.W=nn.Parameter(torch.zeros((k,32),dtype=torch.float32))
    def forward(self,x,dose,bc,which):
        z=self.net.gene_encoder(torch.cat([x,bc],1))
        u=self.net.pert_encoder(dose)
        return self.net.decoder(torch.cat([z+u+which@self.W,bc],1),library_size=None)
```

## `inputs`

第 15 至 16 行。

```python
def inputs(aug,vr,kind):
    return aug[vr] if kind.startswith('Depth') else np.zeros((len(vr),aug.shape[1]),dtype='f')
```

## `channels`

第 38 至 46 行。

```python
def channels(u):
    with np.load(Y/'channels'/(u+'.npz'),allow_pickle=False) as d:
        assert set(d.files)==set(kinds(u))
        out={k:d[k] for k in kinds(u)}
    for k in kinds(u)[::2]:
        x=out[k];fake=out[k+'Shuffle']
        assert x.dtype==np.float32 and x.shape==fake.shape and np.isfinite(x).all()
        assert (x!=fake).any() and len(x)>0
    return out
```

## `condition`

第 47 至 53 行。

```python
def condition(pack0,extra,s,kind):
    r,ctrl,m,b=pack0
    vr,v=validation(r,ctrl,s)
    assert np.isfinite(extra).all() and len(extra)==len(r[0][0])
    if kind.startswith('Depth'):assert not extra[r[0][1]!=0].any()
    else:assert not extra[r[0][1]==0].any()
    return vr,(v[0],v[1],v[2],tensor(inputs(extra,vr,kind)),v[-1])
```

## `grouped`

第 54 至 74 行。

```python
@torch.inference_mode()
def grouped(net,pack0,z,aug,kind):
    ro,ctrls,m,b=pack0
    assert not net.training
    bc=torch.eye(len(ctrls),device='cuda')
    tags=route_order(z)[0]
    batch=[]
    for i,idx in enumerate(ctrls):
        means=[];x0=ro[0][0][idx]
        for target in tags:
            preds=[]
            for j in range(0,len(idx),256):
                jj=idx[j:j+256]
                x=tensor(ro[0][0][jj]);label=torch.zeros((len(jj),8),device='cuda');label[:,target]=1
                hot=bc[i].reshape(1,-1).repeat(len(jj),1)
                extra=tensor(inputs(aug,jj,kind))
                preds.append(net(x,label@net.sets,hot,extra).cpu().numpy())
            means.append(np.concatenate(preds).mean(0,dtype=np.float64)-x0.mean(0,dtype=np.float64))
        batch.append(np.stack(means))
    out=np.stack(batch);assert out.shape==(len(ctrls),3,2000) and np.isfinite(out).all()
    return out
```

## `settings`

第 83 至 84 行。

```python
def settings():
    return [(s,k,u) for s in SDS for u in UNITS for k in kinds(u)]
```

## `check_channel_alignment`

第 85 至 95 行。

```python
def check_channel_alignment(z,avail):
    cd=z['code_train'];ba=z['batch_train']
    for k in kinds(z['unit'])[::2]:
        for g in np.unique(ba):
            for a in (np.unique(cd) if k=='Guide' else [0]):
                m=(ba==g)&(cd==a)
                if m.sum()==0:continue
                x=avail[k][m];r=avail[k+'Shuffle'][m]
                assert np.max(abs(x.mean(0,dtype=float)))<1e-6
                assert np.array_equal(np.sort(x,axis=0),np.sort(r,axis=0))
                assert sorted(row.tobytes() for row in x)==sorted(row.tobytes() for row in r)
```
