# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `pearson_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `fit`

第 6 至 93 行。

```python
def fit(t,k,s,r):
 u=r['unit'];folder=outpath(t,k,s,u)
 if (folder/'ok.json').exists():return auditone(t,k,s,u),'saved'
 guard();before=time.perf_counter()
 if folder.exists() and any(folder.iterdir()):
  folder.rename(folder.with_name(folder.name+'.partial_'+str(time.time_ns())))
 folder.mkdir(parents=True,exist_ok=True)
 z,tr,cfg=loadcase(t,r,s)
 x,c,b,ctrl,val=data(z,'All',s)
 assert cfg['upstream']==base.sha0 and cfg['adapter']==sha(base.ADAPTER)
 rng=np.random.default_rng(s);torch.manual_seed(s);np.random.seed(s);random.seed(s)
 nb=len(ctrl);nk=len(z['voc']);n=len(c);steps=math.ceil(n/128);pad=128*steps-n
 net=construct(nk,nb);opt=torch.optim.Adam(net.parameters(),lr=3e-4,weight_decay=1e-8,capturable=True,fused=True)
 param0=sum(v.numel() for v in net.parameters())
 assert param0==cfg['parameters'] and cfg['steps']//cfg['epochs']==steps
 init=hashlib.sha256(b''.join(t0.detach().cpu().numpy().tobytes() for t0 in net.state_dict().values())).hexdigest()
 xx,dd,bc=map(tensor,(x,z['dose'][c],np.eye(nb,dtype='f')[b]))
 nonce=torch.cuda.get_rng_state()
 mdl=importlib.import_module('route_'+k[0].lower())
 target,aux,stats,extra=mdl.setup(z,tr,k,s,folder,net)
 assert torch.equal(nonce,torch.cuda.get_rng_state()) and np.array_equal(x,z['x'])
 assert (target is None)!=(aux is None)
 if target is not None:
  assert target.shape==x.shape and np.array_equal(target[c==0],x[c==0]);target=tensor(target)
 M=tensor((np.arange(steps*128)<n).astype('f').reshape(steps,-1))
 tridx=torch.zeros((steps,128),device='cuda',dtype=torch.int64);coidx=torch.zeros_like(tridx)
 h=[];best=major=math.inf;best_epoch=last=0
 cap=2500 if r['budget']=='zero' else 500;threshold=0 if r['budget']=='zero' else .002
 assert cfg['cap']==cap and cfg['threshold']==threshold and cfg['patience']==50
 def step(ids,ref,keep):
  opt.zero_grad(set_to_none=True)
  pred=call(net,xx.index_select(0,ref),dd.index_select(0,ids),bc.index_select(0,ids))
  original=net.decoder.reconstruction_loss(pred,xx.index_select(0,ids),reduction='none')
  raw=(original*keep).sum()
  if target is not None:
   per=net.decoder.reconstruction_loss(pred,target.index_select(0,ids),reduction='none')
   obj=(per*keep).sum();additional=obj.detach()-raw.detach()
  else:
   additional=aux.loss(net)*keep.sum()
   obj=raw+additional
  (obj/keep.sum()).backward();opt.step()
  return torch.stack([raw.detach(),obj.detach(),additional.detach()])
 g=None
 ii=torch.empty(128,device='cuda',dtype=torch.int64);jj=torch.empty_like(ii)
 mm=torch.empty(128,device='cuda');vloss=torch.empty((steps,3),device='cuda')
 stream=hashlib.sha256()
 for e in range(1,cap+1):
  if e%4==1:guard()
  net.train();order=rng.permutation(n);a=sample(ctrl,b[order],rng)
  assert (b[a]==b[order]).all() and not c[a].any()
  stream.update(order.tobytes());stream.update(a.tobytes())
  if pad:a=np.pad(a,(0,pad),mode='edge');order=np.pad(order,(0,pad),mode='edge')
  tridx.copy_(torch.from_numpy(order.reshape(steps,-1)));coidx.copy_(torch.from_numpy(a.reshape(steps,-1)))
  if aux is not None:aux.epoch(e,steps)
  for j in range(steps):
   ii.copy_(tridx[j]);jj.copy_(coidx[j]);mm.copy_(M[j])
   if aux is not None:aux.pick(j)
   if e==1 and j<4:vloss[j].copy_(step(ii,jj,mm))
   else:
    if g is None:
     g=torch.cuda.CUDAGraph()
     with torch.cuda.graph(g):res=step(ii,jj,mm)
    g.replay();vloss[j].copy_(res)
  raw,obj,diff=(vloss.double().sum(0)/n/2000).tolist()
  vl=validate(net,val)
  assert all(math.isfinite(vv) for vv in [raw,obj,diff,vl])
  h.append(dict(epoch=e,train_mse=raw,val_mse=vl,objective=obj,adjustment=diff,order_sha=stream.hexdigest()))
  if vl<best:
   best=vl;best_epoch=e;state={a:q.detach().clone() for a,q in net.state_dict().items()}
  if vl<major*(1-threshold):major=vl;last=e
  if e-last>=50:break
  if e%200==0:progress('routes','running',t,k,u,s,e,best_epoch,round(vl,7))
 assert all(int(a['step'].item())==e*steps for a in opt.state.values())
 net.load_state_dict(state);err=abs(validate(net,val)-best)
 assert err<1e-7,err
 pred=queries(net,z,x,ctrl);assert np.isfinite(pred).all() and pred.shape==(nb,nk,2000)
 del g
 fn=folder/'model.pt';tmp=fn.with_suffix('.tmp')
 torch.save({key:v.cpu() for key,v in state.items()},tmp);tmp.replace(fn)
 tab(folder/'history.csv',h);pack(folder/'pred.npz',pred=pred,voc=z['voc'],lab=z['lab'],genes=z['genes'])
 net.load_state_dict(torch.load(fn,map_location='cpu',weights_only=True))
 errp=float(np.max(abs(queries(net,z,x,ctrl)-pred)))
 assert errp<1.e-7 and abs(validate(net,val)-best)<1.e-7
 if aux is not None:stats.update(aux.close())
 ref,mp=inputpath(t,u,s)
 rc=dict(done=stamp(),group=t,unit=u,kind=k,seed=s,plan=sha(D/t/k/'registered.json'),ref=sha(ref/'ok.json'),input=cfg['input'],initial=init,training_rows=nphash(tr),aux=stats,upstream=base.sha0,version=str(torch.__version__),gpu=torch.cuda.get_device_name(),train=n,unique_train=len(np.unique(tr)),validation=len(val[0]),val_control=nphash(val[0].cpu().numpy()),target_train=cfg['target_train'],parameters=param0,width=nk,cap=cap,epochs=e,steps=e*steps,selected=best_epoch,best_val=best,last_major=last,threshold=threshold,patience=50,reason='validation_plateau' if e-last>=50 else 'epoch_limit',max_replay_error=err,pred_replay=errp,seconds=time.perf_counter()-before,files={q:sha(folder/q) for q in ['history.csv','model.pt','pred.npz']+extra})
 js(folder/'ok.json',rc)
 return rc,'fit'
```
