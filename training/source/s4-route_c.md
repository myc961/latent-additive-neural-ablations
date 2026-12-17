# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `route_c.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `prepare`

第 6 至 28 行。

```python
def prepare(z):
 c,b,dose,X=z['c'],z['b'],z['dose'],z['x']
 kids=[tuple(np.flatnonzero(v).tolist()) for v in dose]
 observed=defaultdict(list)
 for ii,(bj,kj) in enumerate(zip(b.tolist(),c.tolist())):
  if len(kids[kj])>=2:observed[(bj,kj)].append(ii)
 buckets=defaultdict(list);means=[];notes=[]
 for (bj,kj),ids in sorted(observed.items()):
  ii=len(means);m=X[ids].mean(0,dtype='d');means.append(m)
  notes.append((bj,kj,len(ids)))
  for v in kids[kj]:
   bg=tuple(i for i in kids[kj] if i!=v)
   buckets[bj,bg].append((v,ii))
 pr=[];recs=[]
 for (j,bg),v in sorted(buckets.items()):
  for (a,k),(b1,h) in combinations(sorted(v),2):
   assert a<b1 and a not in bg and b1 not in bg
   assert notes[k][0]==notes[h][0]==j
   assert set(kids[notes[k][1]])==set(bg)|{a} and set(kids[notes[h][1]])==set(bg)|{b1}
   pr.append((j,a,b1,k,h))
   recs.append(dict(batch=z['batch'][j],background=ckname(z['voc'][list(bg)].tolist()),left=z['voc'][a],right=z['voc'][b1],slots_left=notes[k][2],slots_right=notes[h][2]))
 assert len(pr)>0 and len(set(pr))==len(pr)
 return np.asarray(pr,dtype=np.int64),np.stack(means).astype('f'),recs
```

## `ctrlarray`

第 29 至 32 行。

```python
def ctrlarray(z):
 c,b=z['c'],z['b'];ids=[np.flatnonzero((b==i)&(c==0)) for i in range(len(z['batch']))]
 count=np.array([len(k) for k in ids]);assert count.min()>0
 return np.stack([np.pad(q,(0,int(count.max()-len(q))),mode='edge') for q in ids]),count
```

## `SwapLoss`

第 33 至 71 行。

```python
class SwapLoss:
 def __init__(self,z,k,s,pairs,means):
  import train as a
  self.rng=np.random.default_rng(104729+s)
  self.control,self.n=ctrlarray(z)
  self.pairs=pairs;self.zeros=k=='C_null'
  self.means=a.tensor(means)
  self.ex=a.tensor(z['x'])
  self.E=a.tensor(np.eye(len(z['voc']),dtype='f'))
  self.B=a.tensor(np.eye(len(z['batch']),dtype='f'))
  self.buf=a.torch.empty((PAIRS,7),dtype=a.torch.long,device='cuda')
  self.used=0;self.hash=hashlib.sha256();self.hits=np.zeros(len(pairs),dtype=np.int64)
 def epoch(self,e,steps):
  from train import tensor
  n=steps*PAIRS
  pick=self.rng.integers(len(self.pairs),size=n);pp=self.pairs[pick];j=pp[:,0]
  ix=self.control[j,self.rng.integers(self.n[j])]
  mask=np.argsort(self.rng.random((steps,PAIRS)),axis=1)<PAIRS//2
  sign=(1-2*mask.reshape(-1).astype(np.int64)) if self.zeros else np.ones(n,dtype='int64')
  assert not self.zeros or not sign.reshape(steps,PAIRS).sum(1).any()
  self.used+=n;self.hits+=np.bincount(pick,minlength=len(self.hits));self.hash.update(pick.tobytes()+ix.tobytes())
  self.bank=tensor(np.column_stack((pp,ix,sign)).reshape(steps,PAIRS,7))
 def pick(self,j):self.buf.copy_(self.bank[j])
 def loss(self,net):
  import train as a
  torch=a.torch
  net.eval()
  j,p,q,m,n,r,sign=self.buf.T.unbind(0)
  xx=self.ex.index_select(0,r);bc=self.B.index_select(0,j)
  h=net.gene_encoder(torch.cat((xx,bc),1))
  shift=net.pert_encoder(self.E.index_select(0,torch.cat([p,q])))
  pieces=torch.cat((h,h),0)+shift
  out=net.decoder(torch.cat((pieces,torch.cat((bc,bc),0)),1),library_size=None)
  observed=self.means.index_select(0,m)-self.means.index_select(0,n)
  left,right=out.chunk(2,0)
  result=(left-right-sign[:,None]*observed).square().sum(1).mean()*.05
  net.train()
  return result
 def close(self):return dict(sample_hash=self.hash.hexdigest(),pairs_drawn=int(self.used),pairs_used=int((self.hits>0).sum()))
```
