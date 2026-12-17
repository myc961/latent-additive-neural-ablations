# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `construct`

第 23 至 26 行。

```python
def construct(nk,nb):
 return LA(n_genes=2000,n_perts=nk,transform=None,context={'batch_count':nb},evaluation=None,
        n_layers=2,encoder_width=128,decoder_width=128,latent_dim=32,softplus_output=False,
        inject_covariates_encoder=True,inject_covariates_decoder=True,dropout=.1).cuda()
```

## `call`

第 27 至 29 行。

```python
def call(net,x,dose,bc):
 h=net.gene_encoder(torch.cat([x,bc],dim=1))
 return net.decoder(torch.cat([h+net.pert_encoder(dose),bc],dim=1),library_size=None)
```

## `indices`

第 30 至 33 行。

```python
def indices(z,kind):
 if kind=='All':return np.arange(len(z['x'])),np.arange(len(z['y']))
 key={'Focus':'foc','Local':'local'}[kind]
 return z[key],z[key+'val']
```

## `sample`

第 34 至 39 行。

```python
def sample(ctrl,b,rng):
 if len(ctrl)==1:return rng.choice(ctrl[0],len(b))
 out=np.empty(len(b),np.int64)
 for j,group in enumerate(ctrl):
  k=b==j;out[k]=rng.choice(group,k.sum())
 return out
```

## `data`

第 40 至 49 行。

```python
def data(z,kind,s):
 it,iv=indices(z,kind)
 x=z['x'][it];c=z['c'][it];b=z['b'][it];v=z['v'][iv];vb=z['z'][iv]
 nb=len(z['batch']);nk=len(z['voc'])
 ctrl=[np.flatnonzero((b==j)&(c==0)) for j in range(nb)]
 assert all(len(g)>0 and np.array_equal(z['ctrl'][i],x[g].mean(0,dtype='f8')) for i,g in enumerate(ctrl))
 vr=sample(ctrl,vb,np.random.default_rng(s+1))
 assert not c[vr].any() and np.array_equal(b[vr],vb)
 val=[tensor(u) for u in (x[vr],z['dose'][v],np.eye(nb,dtype='f')[vb],z['y'][iv])]
 return x,c,b,ctrl,val
```

## `validate`

第 50 至 53 行。

```python
@torch.inference_mode()
def validate(net,val):
 net.eval();x,d,h,y=val
 return (call(net,x,d,h)-y).square().sum(1).double().mean().item()/2000
```

## `queries`

第 54 至 65 行。

```python
@torch.inference_mode()
def queries(net,z,x,ctrl):
 net.eval();nb=len(ctrl);nk=len(z['voc']);out=[]
 for j,k in enumerate(ctrl):
  xx=tensor(x[k]);bc=torch.eye(nb,device='cuda')[j].expand(len(k),-1)
  # The same network is queried for every possible single for within-fit diagnostics.
  h=net.gene_encoder(torch.cat([xx,bc],1))
  pert=net.pert_encoder(torch.eye(nk,device='cuda'))
  latent=h.unsqueeze(0)+pert.unsqueeze(1)
  raw=net.decoder(torch.cat([latent,bc.unsqueeze(0).expand(nk,-1,-1)],2).reshape(nk*len(k),-1),library_size=None)
  out.append(raw.view(nk,len(k),-1).double().mean(1).cpu().numpy()-z['ctrl'][j])
 return np.stack(out)
```

## `fit`

第 75 至 140 行。

```python
def fit(r,k,s):
 start=time.perf_counter();u=r['unit'];folder=destination(k,u,s);path=folder/'ok.json'
 if path.exists():return audit(k,u,s),'existing'
 guard()
 folder.mkdir(parents=True,exist_ok=True)
 assert meta[u]['sha256']==sha(DAT/'folds'/(u+'.npz'))
 z=inp(u);x,c,b,ctrl,val=data(z,k,s)
 rng=np.random.default_rng(s);torch.manual_seed(s);np.random.seed(s);random.seed(s)
 nb=len(ctrl);nk=len(z['voc']);n=len(c);steps=math.ceil(n/128);pad=128*steps-n
 net=construct(nk,nb);opt=torch.optim.Adam(net.parameters(),lr=3e-4,weight_decay=1e-8,capturable=True,fused=True)
 xx,dd,bc=map(tensor,(x,z['dose'][c],np.eye(nb,dtype='f')[b]))
 M=tensor((np.arange(steps*128)<n).astype('f').reshape(steps,-1))
 tridx=torch.zeros((steps,128),device='cuda',dtype=torch.int64);coidx=torch.zeros_like(tridx)
 h=[];best=major=math.inf;best_epoch=last=0
 cap=2500 if r['budget']=='zero' else 500
 threshold=0 if r['budget']=='zero' else .002
 def step(ids,ref,keep):
  opt.zero_grad(set_to_none=True)
  pred=call(net,xx.index_select(0,ref),dd.index_select(0,ids),bc.index_select(0,ids))
  per=net.decoder.reconstruction_loss(pred,xx.index_select(0,ids),reduction='none')
  val0=(per*keep).sum()
  (val0/keep.sum()).backward();opt.step()
  return val0.detach()
 # Capture a single update; each replay consumes a different batch and random dropout draw.
 g=None
 ii=torch.empty(128,device='cuda',dtype=torch.int64);jj=torch.empty_like(ii)
 mm=torch.empty(128,device='cuda');vloss=torch.empty(steps,device='cuda')
 for e in range(1,cap+1):
  if e%5==1:guard()
  net.train();order=rng.permutation(n);a=sample(ctrl,b[order],rng)
  assert (b[a]==b[order]).all() and not c[a].any()
  if pad:a=np.pad(a,(0,pad),mode='edge');order=np.pad(order,(0,pad),mode='edge')
  tridx.copy_(torch.from_numpy(order.reshape(steps,-1)));coidx.copy_(torch.from_numpy(a.reshape(steps,-1)))
  for j in range(steps):
   ii.copy_(tridx[j]);jj.copy_(coidx[j]);mm.copy_(M[j])
   if e==1 and j<4:vloss[j].copy_(step(ii,jj,mm))
   else:
    if g is None:
     g=torch.cuda.CUDAGraph()
     with torch.cuda.graph(g):res=step(ii,jj,mm)
    g.replay();vloss[j].copy_(res)
  tr=vloss.double().sum().item()/n/2000;vl=validate(net,val)
  assert math.isfinite(tr) and math.isfinite(vl)
  h.append(dict(epoch=e,train_mse=tr,val_mse=vl))
  if vl<best:
   best=vl;best_epoch=e;state={a:q.detach().clone() for a,q in net.state_dict().items()}
  if vl<major*(1-threshold):major=vl;last=e
  if e-last>=50:break
  if e%200==0:progress('fit','running',u,k,s,e,best_epoch,round(vl,7))
 assert all(int(a['step'].item())==e*steps for a in opt.state.values())
 net.load_state_dict(state);err=abs(validate(net,val)-best)
 assert err<1e-7,err
 pred=queries(net,z,x,ctrl);assert np.isfinite(pred).all() and pred.shape==(nb,nk,2000)
 del g
 fn=folder/'model.pt';tmp=fn.with_suffix('.tmp')
 torch.save({key:v.cpu() for key,v in state.items()},tmp);tmp.replace(fn)
 # No receipt exists until all saved files pass recomputation.
 for child in ('history.csv','pred.npz'):
  if (folder/child).exists() and not path.exists():
   q=folder/child;q.rename(folder/(child+'.orphan_'+str(time.time_ns())))
 tab(folder/'history.csv',h);pack(folder/'pred.npz',pred=pred,voc=z['voc'],lab=z['lab'],genes=z['genes'])
 net.load_state_dict(torch.load(fn,map_location='cpu',weights_only=True))
 assert np.max(abs(queries(net,z,x,ctrl)-pred))<1.e-7 and abs(validate(net,val)-best)<1.e-7
 rc=dict(started_from='scratch',done=stamp(),unit=u,kind=k,seed=s,input=meta[u]['sha256'],code=sha(P/'train.py'),upstream=sha0,adapter=sha(ADAPTER),version=str(torch.__version__),gpu=torch.cuda.get_device_name(),train=n,validation=len(val[0]),target_train=int(sum(c==z['lab'][0])),parameters=sum(v.numel() for v in net.parameters()),width=nk,cap=cap,epochs=e,steps=e*steps,selected=best_epoch,best_val=best,last_major=last,threshold=threshold,patience=50,reason='validation_plateau' if e-last>=50 else 'epoch_limit',max_replay_error=err,seconds=time.perf_counter()-start,files={q:sha(folder/q) for q in ['history.csv','model.pt','pred.npz']})
 js(path,rc)
 return rc,'fit'
```
