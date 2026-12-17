# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `route_p.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `keysplit`

第 7 至 12 行。

```python
def keysplit(ids,tr,j,h,parts):
 p=np.asarray(ids,dtype='int64')
 p=p[np.argsort(tr[p])]
 assert len(p)>=parts and len(np.unique(tr[p]))==len(p)
 seed0=np.random.SeedSequence([761423,int(j),int(h)])
 return np.array_split(np.random.default_rng(seed0).permutation(p),parts)
```

## `centered`

第 66 至 66 行。

```python
def centered(x):return x-x.mean(dim=-1,keepdim=True)
```

## `unit`

第 67 至 69 行。

```python
def unit(q):
 n=q.norm(dim=-1,keepdim=True)
 return q/n.clamp_min(EPS),n
```

## `revised`

第 70 至 78 行。

```python
def revised(u,v,w):
 def component(x):return x-(x*u).sum(-1,keepdim=True)*u
 a=component(v);b=component(w)
 d=.5*(a+b)
 m=d*((a*b)>0).to(d.dtype)
 t=component(centered(m))
 dh,h=unit(t)
 new=dh*d.norm(dim=-1,keepdim=True)
 return d,new.where(h>=EPS,d)
```

## `pearson`

第 79 至 86 行。

```python
def pearson(p,v,w,adjust):
 u,n=unit(centered(p))
 loss=1-(u*(.5*(v+w))).sum(-1)
 if adjust:
  d,star=revised(u.detach(),v.detach(),w.detach())
  # Forward correction is identically zero. Only the auxiliary gradient changes.
  loss=loss+((u-u.detach())*(d-star)).sum(-1)
 return (loss*(n[:,0]>=EPS).to(loss.dtype)).mean()
```

## `View`

第 87 至 113 行。

```python
class View:
 def __init__(self,z,k,s,lookup,v,w,ctrl):
  import train as a
  self.rng=np.random.default_rng(129763+s);self.lookup=lookup;self.adjust=(k=='P')
  self.v,self.w,self.ctrl,self.ex,self.dose,self.bc=map(a.tensor,(v,w,ctrl,z['x'],z['dose'],np.eye(len(z['batch']),dtype='f')))
  self.buf=a.torch.empty((TASKS,3+INPUTS),dtype=a.torch.long,device='cuda')
  self.hash=hashlib.sha256();self.hits=np.zeros(len(v),dtype='int64');self.draws=0
 def epoch(self,e,steps):
  import train as a
  x=draw(self.rng,self.lookup,steps)
  self.hash.update(x.tobytes());self.hits+=np.bincount(x[:,:,0].ravel(),minlength=len(self.hits));self.draws+=steps*TASKS
  self.bank=a.tensor(x)
 def pick(self,j):self.buf.copy_(self.bank[j])
 def loss(self,net):
  import train as a
  net.eval()
  task,j,k=self.buf[:,:3].T.unbind(0)
  ids=self.buf[:,3:].reshape(-1)
  bc=self.bc.index_select(0,j).repeat_interleave(INPUTS,dim=0)
  dd=self.dose.index_select(0,k).repeat_interleave(INPUTS,dim=0)
  y=a.call(net,self.ex.index_select(0,ids),dd,bc)
  p=y.reshape(TASKS,INPUTS,-1).mean(1)-self.ctrl.index_select(0,j)
  loss=pearson(p,self.v.index_select(0,task),self.w.index_select(0,task),self.adjust)
  net.train()
  return WEIGHT*loss
 def close(self):
  return dict(sample_hash=self.hash.hexdigest(),tasks_drawn=int(self.draws),tasks_used=int((self.hits>0).sum()))
```
