# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `size_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `adjust`

第 32 至 56 行。

```python
def adjust(z,d,seed,md,model):
    fn=forward_fn(z)
    order=torch.as_tensor(route_order(z)[0],dtype=torch.long,device='cuda')
    with torch.no_grad():
        effect,_,re,va=fn(model)
        init=effect.index_select(1,order); q=-(.5*(init[:,1]+init[:,2])).mean(0)
        inp=[dict(loss=float(re),val_mse=float(va))]
        assert q.shape==(2000,) and torch.isfinite(q).all()
    results=[]
    for a,wt in [('Off',0.),('Null0',1.)]:
        dest=d/a
        config=dict(**md,arm=a,a=1.,w=wt,cue=vid(q.cpu().numpy()),base=sha(d/'Base/receipt.json'))
        if not (dest/'receipt.json').is_file():
            stop();fit_one(dest,model,fn,order,q,config,inp)
        rc=confirm(dest);assert rc['meta']==config
        hist=rows(dest/'trace.csv')
        assert len(hist)==41 and np.argmin([float(t['val_mse']) for t in hist])==rc['selected']
        check=copy.deepcopy(model)
        check.load_state_dict(torch.load(dest/'selected.pt',weights_only=True,map_location='cpu'),strict=True)
        with torch.no_grad():sc,_,mt=loss_parts(check,fn,order,q,1.,wt)
        gap=float(abs(sc.cpu().numpy()-np.load(dest/'singles.npy',allow_pickle=False)).max())
        err=max(abs(float(hist[rc['selected']][k])-v) for k,v in mt.items())
        assert err<1.e-10 and gap<1.e-9,(err,gap)
        results.append((a,rc['selected'],err,gap))
    return init.cpu().numpy(),results
```
