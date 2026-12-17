# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `label_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `fit`

第 3 至 30 行。

```python
def fit(z,d,pk,s,aug,m,k):
    b,fold=z['unit'].split('__',1)
    if not (d/'receipt.json').is_file():
        stop();t=time.perf_counter()
        net,h,epoch,vr,last,ns=train_info(s,b,fold,*pk,aug,k)
        assert ns==math.ceil(len(aug)/128) and m['val_refs']==vid(vr)
        assert epoch==np.argmin([v[2] for v in h])+1
        assert len(h)-last==50 or len(h)==(2500 if b=='zero' else 500)
        assert np.isfinite(h).all() and max(abs(np.array(h)[:,1]-np.array(h)[:,3]))<1.e-6
        arr=grouped(net,pk,z,aug,k)
        tmp=tempdir(d)
        torch.save(dict(weights={k0:v.detach().cpu() for k0,v in net.state_dict().items()},epoch=epoch,best_val=h[epoch-1][2]),tmp/'selected.pt')
        np.save(tmp/'singles.npy',arr,allow_pickle=False)
        table(tmp/'trace.csv',[dict(epoch=i,train_mse=tr,val_mse=vl,objective=obj) for i,tr,vl,obj in h])
        record(tmp/'receipt.json',dict(meta=m,epoch=epoch,best_val=h[epoch-1][2],epochs=len(h),steps=ns*len(h),major=last,
          stop='plateau' if len(h)-last==50 else 'cap',created=now(),seconds=time.perf_counter()-t,files={q.name:sha(q) for q in tmp.iterdir()}))
        tmp.rename(d);del net
    rc=confirm(d);assert rc['meta']==m
    obj=torch.load(d/'selected.pt',map_location='cpu',weights_only=True)
    check=WithInfo(len(z['batches']),'Base',s,aug.shape[1]).cuda().eval()
    check.load_state_dict(obj['weights'],strict=True)
    vr,val=condition(pk,aug,s,k);assert vid(vr)==m['val_refs']
    assert np.argmin([float(q['val_mse']) for q in rows(d/'trace.csv')])+1==rc['epoch']==obj['epoch']
    gap=abs(check_validation(check,val)-rc['best_val'])
    err=float(abs(grouped(check,pk,z,aug,k)-np.load(d/'singles.npy',allow_pickle=False)).max())
    norm=float(check.W.detach().norm().item())
    assert gap<1e-7 and err<1e-6 and norm>0. and math.isfinite(norm)
    return dict(**m,epochs=rc['epochs'],epoch=rc['epoch'],loss_gap=gap,pred_gap=err,norm=norm,checksum=sha(d/'receipt.json'))
```
