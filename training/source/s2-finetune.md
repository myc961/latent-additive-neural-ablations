# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `finetune.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `start`

第 19 至 24 行。

```python
def start(z,s,fn,prior):
    u=z['unit']
    net,init,off,h,meta=load_pair(z,s,fn)
    assert prior['base_hash']==meta['base_hash'] and prior['off_hash']==meta['off_receipt']
    assert int(prior['off_step'])==meta['off_step'] and int(prior['base_epoch'])==meta['base_epoch']
    return net,h,init
```

## `penalty`

第 25 至 27 行。

```python
def penalty(sc,ref,a,w):
    h=(sc[:,0]-.5*(sc[:,1]+sc[:,2])).mean(dim=0)
    return (h-a*ref).square().mean()*(w/1.5)
```

## `loss_parts`

第 28 至 35 行。

```python
def loss_parts(net,fn,order,ref,a,w):
    eff,_,rec,vm=fn(net)
    sc=eff.index_select(1,order)
    extra=penalty(sc,ref,a,w)
    loss=rec+extra
    nums=torch.stack([rec,extra,loss,vm]).detach().cpu().tolist()
    assert np.isfinite(nums).all()
    return sc,loss,dict(zip(('train_rec','contrast','objective','val_mse'),nums))
```

## `gradient_check`

第 36 至 49 行。

```python
def gradient_check(model,fn,order,ref,cs):
    with torch.no_grad():v=fn(model)[0].index_select(1,order)
    v=v.detach().requires_grad_(True)
    results=[]
    for key,(a,w) in cs.items():
        obj=penalty(v,ref,a,w)
        grad=torch.autograd.grad(obj,v)[0].cpu().numpy()
        sc=v.detach().cpu().numpy().mean(0)
        e=(sc[0]-(sc[1]+sc[2])/2)-a*ref.cpu().numpy()
        target=(2*w/(1.5*len(e)*len(v)))*e[None,None,:]*np.array([1,-.5,-.5])[None,:,None]
        gap=max(float(abs(grad-target).max()),float(abs(grad.sum(1)).max()),abs(float(obj.detach())-w*(e@e)/len(e)/1.5))
        assert gap<1.e-10
        results.append(gap)
    return max(results)
```

## `fit_one`

第 50 至 78 行。

```python
def fit_one(dest,net,fn,order,ref,info,h):
    begin=time.perf_counter();model=copy.deepcopy(net).eval().requires_grad_(True)
    pars=list(model.parameters())
    opt=torch.optim.Adam(pars,lr=3.e-5,foreach=True)
    best=math.inf;trace=[]
    for j in range(41):
        stop();opt.zero_grad(set_to_none=True)
        with torch.set_grad_enabled(j<40):
            sc,loss,metrics=loss_parts(model,fn,order,ref,info['a'],info['w'])
            if j==0:
                assert metrics['train_rec']==float(h[0]['loss']) and metrics['val_mse']==float(h[0]['val_mse'])
            logrow=dict(step=j,**metrics,grad_norm='')
            if metrics['val_mse']<best:
                selected=j;best=metrics['val_mse'];sc_best=sc.detach().cpu().numpy().copy()
                state={k:v.detach().cpu().clone() for k,v in model.state_dict().items()}
            if j<40:
                loss.backward()
                logrow['grad_norm']=float(torch.nn.utils.clip_grad_norm_(pars,1.,error_if_nonfinite=True))
                opt.step()
            trace.append(logrow)
    assert opt.state and all(int(q['step'])==40 for q in opt.state.values())
    assert selected==np.argmin([x['val_mse'] for x in trace])
    tmp=tempdir(dest)
    torch.save(state,tmp/'selected.pt')
    np.save(tmp/'singles.npy',sc_best,allow_pickle=False)
    table(tmp/'trace.csv',trace)
    record(tmp/'receipt.json',dict(meta=info,selected=selected,created=now(),elapsed=time.perf_counter()-begin,
           files={p.name:sha(p) for p in tmp.iterdir()}))
    tmp.rename(dest)
```
