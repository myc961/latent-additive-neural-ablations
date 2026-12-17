# 周四 · 专家与交互的独立消融

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `fit.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `fit`

第 19 至 104 行。

```python
def fit(t,r,s,k,z,tr,cfg,check):
    guard();begin=time.perf_counter();u=r['unit'];d=folder(t,k,s,u);receipt=d/'ok.json'
    assert not reuse(t,k) and k in fresh(t)
    if receipt.exists():return existing(t,k,s,u),'reused'
    if d.exists() and any(d.iterdir()):
        assert d.resolve().is_relative_to((ROOT/'runs').resolve()) and not receipt.exists() and not reuse(t,k)
        assert all(f.is_file() and f.name.split('.')[0] in ('model','pred','history','ok') for f in d.iterdir())
        d.rename(d.with_name(d.name+'.incomplete_'+str(time.time_ns())))
    d.mkdir(exist_ok=True,parents=True)
    x,c,b,ctrl,val=T.data(z,'All',s);vi=tensor(z['v'])
    rng=np.random.default_rng(s);torch.manual_seed(s);np.random.seed(s);random.seed(s)
    n=len(c);steps=math.ceil(n/128);pad=128*steps-n;nb=len(ctrl);nk=len(z['voc'])
    net=T.construct(nk,nb)
    assert signature(net)==check['initial'] and nphash(tr)==check['rows']
    assert nphash(val[0].cpu().numpy())==check['vctrl']
    assert cfg['parameters']==sum(p.numel() for p in net.parameters()) and cfg['input']==check['train_sha']
    block=attach(net,z,k,s,tr)
    assert block['added']>0 and cfg['steps']==cfg['epochs']*steps
    opt=torch.optim.Adam(net.parameters(),lr=3e-4,weight_decay=1e-8,capturable=True,fused=True)
    xx,dd,bc,labels=map(tensor,(x,z['dose'][c],np.eye(nb,dtype='f')[b],c))
    M=tensor((np.arange(steps*128)<n).astype('f').reshape(steps,-1))
    tridx=torch.zeros((steps,128),device='cuda',dtype=torch.int64);coidx=torch.zeros_like(tridx)
    h=[];best=major=math.inf;best_epoch=last=0;cap=cfg['cap'];threshold=cfg['threshold']
    def step(ids,ref,keep):
        opt.zero_grad(set_to_none=True)
        pred=estimate(net,xx.index_select(0,ref),dd.index_select(0,ids),bc.index_select(0,ids),labels.index_select(0,ids))
        per=net.decoder.reconstruction_loss(pred,xx.index_select(0,ids),reduction='none')
        raw=(per*keep).sum()
        (raw/keep.sum()).backward()
        opt.step()
        return raw.detach()
    ii=torch.empty(128,device='cuda',dtype=torch.int64);jj=torch.empty_like(ii)
    mm=torch.empty(128,device='cuda');vloss=torch.empty(steps,device='cuda')
    stream=hashlib.sha256();g=None;mode=check['mode']
    for e in range(1,cap+1):
        if e%5==1:guard()
        net.train();order=rng.permutation(n);a=T.sample(ctrl,b[order],rng)
        assert (b[a]==b[order]).all() and not c[a].any()
        stream.update(order.tobytes());stream.update(a.tobytes())
        if pad:a=np.pad(a,(0,pad),mode='edge');order=np.pad(order,(0,pad),mode='edge')
        tridx.copy_(torch.from_numpy(order.reshape(steps,-1)));coidx.copy_(torch.from_numpy(a.reshape(steps,-1)))
        for j in range(steps):
            # Reuse the baseline's already audited epoch-1 dropout mode, independent of validation/test performance.
            if e==1 and j==4 and mode=='restart':
                mask=torch.ones((128,128),device='cuda')
                for _ in range(6):F.dropout(mask,.1,True)
                normal=torch.cuda.get_rng_state()
                torch.cuda.manual_seed(s)
            ii.copy_(tridx[j]);jj.copy_(coidx[j]);mm.copy_(M[j])
            if e==1 and j<4:vloss[j].copy_(step(ii,jj,mm))
            else:
                if g is None:
                    g=torch.cuda.CUDAGraph()
                    with torch.cuda.graph(g,stream=torch.cuda.current_stream()):res=step(ii,jj,mm)
                g.replay();vloss[j].copy_(res)
                if e==1 and j==4 and mode=='restart':torch.cuda.set_rng_state(normal)
        trloss=vloss.double().sum().item()/n/2000;vl=validate(net,val,vi)
        assert math.isfinite(trloss) and math.isfinite(vl)
        h.append(dict(epoch=e,train_mse=trloss,val_mse=vl,order_sha=stream.hexdigest()))
        if vl<best:
            best=vl;best_epoch=e;state={key:q.detach().clone() for key,q in net.state_dict().items()}
        if vl<major*(1-threshold):major=vl;last=e
        if e-last>=cfg['patience']:break
        if e%200==0:log('epoch',t,k,u,s,e,best_epoch,vl)
    assert all(int(a['step'].item())==e*steps for a in opt.state.values())
    net.load_state_dict(state)
    assert abs(validate(net,val,vi)-best)<1e-7
    pred=queries(net,z,x,ctrl)
    assert np.isfinite(pred).all() and pred.shape==(nb,nk,2000)
    del g
    fn=d/'model.pt';tmp=fn.with_suffix('.tmp')
    torch.save({key:v.cpu() for key,v in state.items()},tmp);tmp.replace(fn)
    tab(d/'history.csv',h)
    pack(d/'pred.npz',pred=pred,voc=z['voc'],lab=z['lab'],genes=z['genes'])
    net.load_state_dict(torch.load(fn,map_location='cpu',weights_only=True))
    errp=float(np.max(abs(queries(net,z,x,ctrl)-pred)))
    errv=abs(validate(net,val,vi)-best)
    assert errp<1e-7 and errv<1e-7 and signature(net.gmodule)!=block['initial']
    receipt_data=dict(group=t,unit=u,seed=s,kind=k,plan=sha(PLAN),ref=check['ref'],initial=check['initial'],timing=mode,
        train_rows=check['rows'],val_control=check['vctrl'],input=cfg['input'],train=n,validation=len(val[0]),target_train=cfg['target_train'],
        parameters=sum(v.numel() for v in net.parameters()),module=block,cap=cap,patience=cfg['patience'],threshold=threshold,
        epochs=e,steps=e*steps,selected=best_epoch,best_val=best,last_major=last,reason='validation_plateau' if e-last>=cfg['patience'] else 'epoch_limit',
        val_error=errv,pred_error=errp,done=stamp(),seconds=time.perf_counter()-begin,
        files={q:sha(d/q) for q in ['history.csv','model.pt','pred.npz']})
    js(receipt,receipt_data)
    return receipt_data,'trained'
```

## `seal`

第 107 至 138 行。

```python
def seal(t):
    paths=[PLAN];maxerr=0.;reused=0
    for s,r in jobs(t):
        u=r['unit'];first=None;init={};original=verify_input(t,r,s)
        for k in ARMS:
            d=folder(t,k,s,u)
            if reuse(t,k):
                rec=rd(d/'ok.json')
                assert rec['kind']==k and rec['unit']==u and rec['seed']==s
                for name,h in rec['files'].items():assert sha(d/name)==h
                reused+=1
            else:rec=existing(t,k,s,u)
            assert rec['train']==original['train'] and rec['validation']==original['validation']
            paths.append(d/'ok.json');h=rows(d/'history.csv')
            assert len(h)==rec['epochs'] and np.argmin([float(a['val_mse']) for a in h])+1==rec['selected']
            assert float(h[rec['selected']-1]['val_mse'])==rec['best_val']
            assert rec['input']==original['input'] and not rec['target_train']
            if k=='All':continue
            maxerr=max(maxerr,rec['val_error'],rec['pred_error'])
            if first is None:first=rec,h
            for f in ('input','ref','initial','train_rows','val_control','timing','train','validation','target_train','patience','cap','threshold'):
                assert first[0][f]==rec[f],(k,f)
            init[k]=rec['module']['initial']
            assert all(x['order_sha']==y['order_sha'] for x,y in zip(h,first[1]))
            assert rec['parameters']==original['parameters']+rec['module']['added']
        for subgroup in (A,B[:2],('Vector',*PERMS)):assert len({init[k] for k in subgroup})==1,subgroup
    path=AUD/(t+'_sealed.json')
    digests=manifest(paths)
    if not path.exists():js(path,dict(group=t,at=stamp(),fits=len(paths)-1,reused=reused,max_error=maxerr,files=digests))
    q=verify(path)
    assert q['files']==digests and q['fits']==432 and q['reused']==reused
    log('SEALED',t,q['fits'],'prior',reused,'max replay',maxerr)
```
