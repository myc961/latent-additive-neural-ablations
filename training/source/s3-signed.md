# 周二 · 模拟隐藏、方向约束与门控

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `signed.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `weighted_stats`

第 9 至 25 行。

```python
def weighted_stats(t,u):
    order=t['order'];a,b,c=map(int,order)
    m=t['mean'];var=t['var']
    pairs=[(a|b,b),(a|c,c),(7,b|c)]
    assert sorted(k for pair in pairs for k in pair)==sorted(set(range(1,8))-{a})
    assert np.min(t['n'][:,np.ravel(pairs)])>0
    d=np.stack([(m[:,x]-m[:,y]).mean(0) for x,y in pairs])
    v=np.stack([(var[:,x]+var[:,y]).sum(0)/(len(m)**2) for x,y in pairs])
    scale=np.sqrt(d*d+v)
    ss=np.divide(d,scale,out=np.zeros_like(d),where=scale>0)
    weight=np.maximum(0.,(ss[0]*ss[1]+ss[0]*ss[2]+ss[1]*ss[2])/3)
    assert np.isfinite(weight).all() and min(weight)>=0. and max(weight)<=1.
    seed=int(hashlib.sha256((u+'-sign-20261215').encode()).hexdigest()[:8],16)
    order0=np.random.default_rng(seed).permutation(2000)
    target=d.mean(0)
    assert np.allclose(weight,np.maximum(0.,((ss.sum(0))**2-(ss*ss).sum(0))/6))
    return weight,target,order0
```

## `Terms`

第 26 至 61 行。

```python
class Terms:
    def __init__(self,t,u):
        self.order=torch.tensor(np.asarray(t['order']),device='cuda',dtype=torch.long)
        w,y,o=weighted_stats(t,u)
        self.initial=w;self.avg=float(w.mean())
        self.w=torch.as_tensor(w,device='cuda',dtype=torch.float64)
        self.shuffle=torch.as_tensor(w[o],device='cuda',dtype=torch.float64)
        self.flat=torch.full_like(self.w,self.avg)
        self.y=torch.as_tensor(y,device='cuda',dtype=torch.float64)
    def extra(self,p,arm):
        z=p.new_zeros(())
        a=self.w
        if arm=='Permute':a=self.shuffle
        if arm=='Flat':a=self.flat
        if arm=='Uniform':a=torch.ones_like(a)
        y=-self.y if arm=='Reverse' else self.y
        loss1=(a*(p-y).square()).mean() if arm!='Dampen' else z
        loss2=((1.-a)*p.square()).mean() if arm not in ['Evidence','Uniform'] else z
        return loss1,loss2
    def evaluate(self,fn,net,arm):
        eff,_,rec,vm=fn(net)
        sc=eff.index_select(1,self.order)
        u,c=self.extra(sc[:,0].mean(0),arm)
        loss=rec+u+c
        point=torch.stack([rec,u,c,loss,vm]).detach().cpu().tolist()
        assert min(point)>=0 and np.isfinite(point).all()
        return sc,loss,dict(zip(('train','support','penalty','objective','val'),point))
    def audit(self,eff):
        p=eff.index_select(1,self.order)[:,0].mean(0).detach().requires_grad_(True)
        w=self.w.detach().cpu().numpy();x=p.detach().cpu().numpy();y=self.y.detach().cpu().numpy()
        total=sum(self.extra(p,'Together'))
        gap=abs(float(total.detach())-np.mean((x-w*y)**2+w*(1.-w)*y**2))
        err=abs(torch.autograd.grad(total,p)[0].cpu().numpy()-2*(x-w*y)/len(w)).max()
        gap=max(gap,err,float(abs(self.shuffle.mean()-self.w.mean())),float(abs(self.flat.mean()-self.w.mean())))
        assert gap<1e-11
        return float(gap)
```

## `control`

第 79 至 80 行。

```python
def control(mode,u,d,s):
    return (PREV/'validation'/'runs'/str(s)/u/'Off') if mode=='regular' else (PREV/'edges'/mode/'runs'/f'{d}_{s}'/u/'Off')
```
