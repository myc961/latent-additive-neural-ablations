# 周三 · 组合随机效应的神经网络分支

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `fit_gm.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `fit`

第 29 至 118 行。

```python
def fit(t,k,r,s,z,tr,cfg,source=None):
    guard();start=time.perf_counter();u=r['unit']
    folder=dest(t,k,s,u);ok=folder/'ok.json'
    if ok.exists():return runcheck(t,k,s,r),'saved'
    if folder.exists() and any(folder.iterdir()):folder.rename(folder.with_name(folder.name+'.partial_'+str(time.time_ns())))
    folder.mkdir(parents=True,exist_ok=True)
    x,c,b,ctrl,val=T.data(z,'All',s)
    rng=np.random.default_rng(s);torch.manual_seed(s);np.random.seed(s);random.seed(s)
    nb=len(ctrl);nk=len(z['voc']);n=len(c);steps=math.ceil(n/128);pad=128*steps-n
    net=T.construct(nk,nb);param=sum(v.numel() for v in net.parameters())
    assert param==cfg['parameters'] and cfg['steps']==cfg['epochs']*steps
    init=hashlib.sha256(b''.join(t0.detach().cpu().numpy().tobytes() for t0 in net.state_dict().values())).hexdigest()
    assert np.array_equal(x,z['x']) and len(np.unique(tr))==n
    if source is not None:
        orig=dest(t,k,s,source['unit']);info=runcheck(t,k,s,source)
        assert info['initial']==init and info['training_rows']==nphash(tr) and info['val_control']==nphash(val[0].cpu().numpy())
        for name in ['model.pt','history.csv','assignment.npz','posterior.npz']:shutil.copyfile(orig/name,folder/name)
        net.load_state_dict(torch.load(folder/'model.pt',map_location='cpu',weights_only=True))
        best=info['best_val'];pred=T.queries(net,z,x,ctrl)
        assert abs(T.validate(net,val)-best)<1.e-7 and np.max(abs(pred-get(orig/'pred.npz')['pred']))<1e-7
        pack(folder/'pred.npz',pred=pred,voc=z['voc'],lab=z['lab'],genes=z['genes'])
        info.update(done=stamp(),unit=u,input=cfg['input'],ref=sha(dest(t,'All',s,u)/'ok.json'),reused=source['unit'],seconds=time.perf_counter()-start,files={f:sha(folder/f) for f in info['files']})
        js(ok,info);return info,'identical'
    opt=torch.optim.Adam(net.parameters(),lr=3e-4,weight_decay=1e-8,capturable=True,fused=True)
    xx,dd,bc=map(tensor,(x,z['dose'][c],np.eye(nb,dtype='f')[b]))
    nonce=torch.cuda.get_rng_state()
    mix=Mixed(z,s,k,folder)
    assert torch.equal(nonce,torch.cuda.get_rng_state())
    M=tensor((np.arange(steps*128)<n).astype('f').reshape(steps,-1))
    tridx=torch.zeros((steps,128),device='cuda',dtype=torch.int64);coidx=torch.zeros_like(tridx)
    h=[];best=major=math.inf;best_epoch=last=0
    cap=cfg['cap'];threshold=cfg['threshold']
    def step(ids,ref,keep):
        opt.zero_grad(set_to_none=True)
        pred=T.call(net,xx.index_select(0,ref),dd.index_select(0,ids),bc.index_select(0,ids))
        raw,obj=mix.objective(ids,pred,xx.index_select(0,ids),keep)
        (obj/keep.sum()).backward();opt.step()
        return torch.stack([raw.detach(),obj.detach()])
    g=None
    ii=torch.empty(128,device='cuda',dtype=torch.int64);jj=torch.empty_like(ii)
    mm=torch.empty(128,device='cuda');vloss=torch.empty((steps,2),device='cuda')
    stream=hashlib.sha256()
    for e in range(1,cap+1):
        if e%5==1:guard()
        net.train();order=rng.permutation(n);a=T.sample(ctrl,b[order],rng)
        assert (b[a]==b[order]).all() and not c[a].any()
        stream.update(order.tobytes());stream.update(a.tobytes())
        reference=np.empty(n,'i8');reference[order]=a
        if e==1:before=torch.cuda.get_rng_state()
        mix.update(net,xx,dd,bc,tensor(reference))
        if e==1:assert torch.equal(before,torch.cuda.get_rng_state()) and net.training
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
        raw,obj=(vloss.double().sum(0)/n/2000).tolist()
        vl=T.validate(net,val)
        stats=mix.info.tolist()
        assert all(math.isfinite(x) for x in [raw,obj,vl]+stats)
        h.append(dict(epoch=e,train_mse=raw,val_mse=vl,objective=obj,tau2_pair=stats[0],tau2_triple=stats[1],posterior_rms=stats[2],applied_rms=stats[3],avg_factor=stats[4],order_sha=stream.hexdigest()))
        if vl<best:
            best=vl;best_epoch=e;state={key:q.detach().clone() for key,q in net.state_dict().items()}
            post=mix.u.detach().clone(),mix.var.detach().clone(),mix.tau.detach().clone()
        if vl<major*(1-threshold):major=vl;last=e
        if e-last>=50:break
        if e%200==0:log('training',t,k,u,s,e,best_epoch,round(vl,7))
    assert all(int(a['step'].item())==e*steps for a in opt.state.values())
    net.load_state_dict(state);err=abs(T.validate(net,val)-best);assert err<1e-7
    pred=T.queries(net,z,x,ctrl);assert np.isfinite(pred).all() and pred.shape==(nb,nk,2000)
    del g
    fn=folder/'model.pt';tmp=fn.with_suffix('.tmp')
    torch.save({key:v.cpu() for key,v in state.items()},tmp);tmp.replace(fn)
    tab(folder/'history.csv',h);pack(folder/'pred.npz',pred=pred,voc=z['voc'],lab=z['lab'],genes=z['genes'])
    pack(folder/'posterior.npz',offset=post[0].cpu().numpy(),var_sum=post[1].cpu().numpy(),tau2=post[2].cpu().numpy())
    net.load_state_dict(torch.load(fn,map_location='cpu',weights_only=True))
    errp=float(np.max(abs(T.queries(net,z,x,ctrl)-pred)))
    assert errp<1.e-7 and abs(T.validate(net,val)-best)<1.e-7
    if priors(t):
        borig=dest(t,'B',s,u);q=rd(borig/'ok.json')
        assert all(row['order_sha']==o['order_sha'] for row,o in zip(h,rows(borig/'history.csv')))
        assert q['initial']==init and q['val_control']==nphash(val[0].cpu().numpy()) and q['training_rows']==nphash(tr)
    info=dict(done=stamp(),group=t,unit=u,kind=k,seed=s,reused='',plan=sha(ROOT/'plan.json'),ref=sha(dest(t,'All',s,u)/'ok.json'),input=cfg['input'],initial=init,training_rows=nphash(tr),aux=mix.meta,upstream=T.sha0,version=str(torch.__version__),gpu=torch.cuda.get_device_name(),train=n,validation=len(val[0]),val_control=nphash(val[0].cpu().numpy()),target_train=cfg['target_train'],parameters=param,width=nk,cap=cap,epochs=e,steps=e*steps,selected=best_epoch,best_val=best,last_major=last,threshold=threshold,patience=50,reason='validation_plateau' if e-last>=50 else 'epoch_limit',max_replay_error=err,pred_replay=errp,seconds=time.perf_counter()-start,files={q:sha(folder/q) for q in ['history.csv','model.pt','pred.npz','assignment.npz','posterior.npz']})
    js(ok,info)
    return info,'trained'
```
