# 周二 · 模拟隐藏、方向约束与门控

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `direct.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `projectors`

第 9 至 21 行。

```python
def projectors():
    X=np.array([[1,0,0],[0,1,0],[0,0,1],[0,1,1],[1,0,1],[1,1,0],[1,1,1]],float)
    k=X.sum(1).astype('i8')
    a=np.column_stack([np.ones(7),X])
    b=np.column_stack([np.eye(3)[k-1],X])
    assert np.linalg.matrix_rank(a)==4 and np.linalg.matrix_rank(b)==5
    joint=np.eye(7)-a@np.linalg.pinv(a)
    free=np.eye(7)-b@np.linalg.pinv(b)
    cur=joint-free
    for m in [joint,free,cur]:
        assert abs(m@m-m).max()<1.e-12 and abs(m-m.T).max()<1.e-12
    assert abs(free@cur).max()<1.e-12
    return free,cur,joint
```

## `Terms`

第 22 至 57 行。

```python
class Terms:
    def __init__(self,order):
        self.order=torch.tensor(np.asarray(order),device='cuda',dtype=torch.long)
        self.all=torch.cat([self.order,7^self.order,self.order.new_tensor([7])])
        assert sorted(self.all.tolist())==list(range(1,8))
    def extra(self,seven,arm):
        p=seven[:,:3];q=seven[:,3:6];r=seven[:,6]
        m=p.mean(1);n=q.mean(1)
        a=p-m[:,None];b=q-n[:,None]
        z=seven.new_zeros(())
        if arm in ('Complement','JointUV'):u=(3./14)*(a+b).square().mean()
        elif arm=='NoCross':u=(3./14)*(a.square().mean()+b.square().mean())
        elif arm=='Reverse':u=(3./14)*(a-b).square().mean()
        elif arm=='Cycle':u=(3./14)*(a+b.roll(1,dims=1)).square().mean()
        else:assert arm=='Curvature';u=z
        c=(3./56)*(m-2*n+r).square().mean() if arm in ('Curvature','JointUV') else z
        return u,c
    def evaluate(self,fn,net,arm):
        eff,_,rec,vm=fn(net)
        seven=eff.index_select(1,self.all)
        u,c=self.extra(seven,arm)
        loss=rec+u+c
        point=torch.stack([rec,u,c,loss,vm]).detach().cpu().tolist()
        assert min(point)>=0 and np.isfinite(point).all()
        return seven[:,:3],loss,dict(zip(('train','complement','curvature','objective','val'),point))
    def audit(self,eff):
        v=eff.index_select(1,self.all).detach().requires_grad_(True)
        w=v.detach().cpu().numpy()
        worst=0.
        for a,M in zip(ARMS[:3],projectors()):
            val=sum(self.extra(v,a));grad=torch.autograd.grad(val,v)[0].cpu().numpy()
            R=M@w
            worst=max(worst,abs(float(val.detach())-np.mean(R**2)),abs(grad-2*R/w.size).max())
        u,f,g=[float(sum(self.extra(v,a)).detach()) for a in ['Complement','Reverse','NoCross']]
        assert abs((u+f)*.5-g)<1.e-12 and worst<1.e-11
        return float(worst)
```

## `control`

第 75 至 76 行。

```python
def control(mode,u,d,s):
    return (PREV/'validation'/'runs'/str(s)/u/'Off') if mode=='regular' else (PREV/'edges'/mode/'runs'/f'{d}_{s}'/u/'Off')
```
