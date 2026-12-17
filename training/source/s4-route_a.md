# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `route_a.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `make_tasks`

第 6 至 50 行。

```python
def make_tasks(z,tr):
 b,c,X=z['b'],z['c'],z['x'];voc=z['voc'];dose=z['dose']
 groups=[frozenset(np.flatnonzero(row)) for row in dose];code={v:i for i,v in enumerate(groups)}
 assert len(groups)==len(code)
 ids=defaultdict(list);unique=np.unique(tr,return_index=True)[1]
 for i in np.sort(unique):ids[int(b[i]),int(c[i])].append(int(i))
 rng=np.random.default_rng(15731)
 for g in sorted(ids):rng.shuffle(ids[g])
 vals=[];pool=[];records=[];counts=Counter();cells=Counter()
 for j in range(len(z['batch'])):
  combos=[x for bj,x in sorted(ids) if bj==j and len(groups[x])>1]
  for a in range(len(voc)):
   if (j,a+1) not in ids:continue
   assert groups[a+1]=={a}
   valid=[x for x in combos if a in groups[x]]
   outer=ids[j,a+1]
   y=X[outer].mean(0,dtype='d')
   for an in valid:
    tri=groups[an]
    if len(tri)!=3:continue
    pair=[code.get(frozenset(v)) for v in combinations(sorted(tri),2)]
    if not all((j,k) in ids for k in pair):continue
    inside=[];outside=[]
    for k in valid:
     rows0=ids[j,k]
     if groups[k]<=tri:inside.extend(rows0[:(len(rows0)+3)//4])
     else:outside.extend(rows0)
    if not len(outside):continue
    task=np.asarray(inside+outside,np.int64)
    assert len(inside)>0 and len(np.unique(tr[task]))==len(task)
    assert np.all(b[task]==j) and np.all(dose[c[task],a]>0) and np.all(dose[c[task]].sum(1)>1)
    assert not np.intersect1d(tr[task],tr[outer]).size
    counts[a,j]+=1;cells[a,j]=1;pool.append(task);vals.append((a,j,y))
    records.append(dict(batch=z['batch'][j],pseudo_target=voc[a],triple=z['names'][an],internal=len(inside),external=len(outside),single_target=len(outer),rows_sha=nphash(tr[task]),query_sha=nphash(tr[outer])))
 assert pool and min(len(k) for k in pool)>0
 nb=Counter(a for a,j in cells)
 p=np.array([1/(len(nb)*nb[a]*counts[a,j]) for a,j,y in vals])
 assert np.isclose(p.sum(),1)
 count=np.array([len(k) for k in pool])
 packed=np.concatenate(pool)
 offset=np.cumsum(count)-count
 tag=np.array([[a,j] for a,j,_ in vals])
 for r,v in zip(records,p):r['probability']=float(v)
 if not (c==z['lab'][0]).any():assert np.all(tag[:,0]!=z['lab'][0]-1)
 return (tag,packed,offset,count,p,np.stack([y for a,j,y in vals]).astype('f')),records
```

## `Episode`

第 51 至 107 行。

```python
class Episode:
 def __init__(self,z,s,k,pack0):
  import train as a
  self.tag,self.ix,self.offset,self.length,self.prob,y=pack0
  self.y=a.tensor(y);self.key=a.tensor(self.tag);self.rng=np.random.default_rng(131071+s)
  self.plain=k=='A_plain'
  self.seen=np.zeros(len(self.tag),np.int64);self.checksum=hashlib.sha256()
  self.B=a.tensor(np.eye(len(z['batch']),dtype='f'));self.E=a.tensor(np.eye(len(z['voc']),dtype='f'))
  self.X=a.tensor(z['x']);self.dose=a.tensor(z['dose'][z['c']])
  self.buf=a.torch.empty((N,1+K+K+Q),device='cuda',dtype=a.torch.long)
  ctrl=[np.flatnonzero((z['c']==0)&(z['b']==j)) for j in range(len(z['batch']))]
  self.nctrl=np.array(list(map(len,ctrl)))
  self.ctrl=np.stack([np.pad(k,(0,self.nctrl.max()-len(k)),mode='edge') for k in ctrl])
  self.fast=a.torch.zeros((N,32),device='cuda',requires_grad=True)
 def epoch(self,e,steps):
  from train import tensor
  n=steps*N;r=self.rng
  idx=r.choice(len(self.tag),size=n,p=self.prob)
  self.seen+=np.bincount(idx,minlength=len(self.tag))
  j=self.tag[idx,1,None]
  order=self.offset[idx,None]+r.integers(self.length[idx,None],size=(n,K))
  sup=self.ix[order]
  co=self.ctrl[j,r.integers(self.nctrl[j],size=(n,K+Q))]
  a=np.column_stack((idx,sup,co)).astype('int64')
  self.checksum.update(a.tobytes())
  self.bank=tensor(a.reshape(steps,N,-1))
 def pick(self,j):self.buf.copy_(self.bank[j])
 def loss(self,net):
  import train as a
  torch=a.torch;net.eval()
  task=self.buf[:,0];lab,batch=self.key.index_select(0,task).unbind(1)
  sup=self.buf[:,1:1+K].reshape(-1)
  # No Hessian terms. The virtual offset is the only variable differentiated in the inner step.
  with torch.no_grad():
   ref=self.buf[:,1+K:1+2*K].reshape(-1)
   cov=self.B.index_select(0,batch.repeat_interleave(K))
   h=net.gene_encoder(torch.cat([self.X.index_select(0,ref),cov],1))
   embedding=h+net.pert_encoder(self.dose.index_select(0,sup))
  updated=embedding+self.fast.repeat_interleave(K,0)
  decode=net.decoder(torch.cat([updated,cov],1),library_size=None)
  loss0=(decode-self.X.index_select(0,sup)).square().sum()/K
  grad=torch.autograd.grad(loss0,self.fast,create_graph=False,retain_graph=False)[0].detach()
  delta=-.001*grad
  delta=delta/torch.clamp_min(torch.linalg.vector_norm(delta,dim=1,keepdim=True)/.1,1.)
  if self.plain:delta=delta*0.
  query=self.buf[:,1+2*K:].reshape(-1)
  bq=self.B.index_select(0,batch.repeat_interleave(Q))
  hq=net.gene_encoder(torch.cat((self.X.index_select(0,query),bq),1))
  pq=net.pert_encoder(self.E.index_select(0,lab))+delta
  low=hq+pq.repeat_interleave(Q,0)
  qhat=net.decoder(torch.cat((low,bq),1),library_size=None).view(N,Q,-1).mean(1)
  err=(qhat-self.y.index_select(0,task)).square().sum(1).mean()*.1
  net.train()
  return err
 def close(self):
  assert self.fast.grad is None and not self.fast.detach().abs().any().item()
  return dict(sample_hash=self.checksum.hexdigest(),tasks_drawn=int(self.seen.sum()),tasks_used=int((self.seen>0).sum()),targets_used=len(np.unique(self.tag[self.seen>0,0])))
```
