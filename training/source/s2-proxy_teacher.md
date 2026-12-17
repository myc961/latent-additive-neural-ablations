# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `proxy_teacher.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `subgroup`

第 6 至 34 行。

```python
def subgroup(scope,u,d):
    z,_,ix=input0(scope,u,d)
    aux={k:z[k] for k in ('batches','genes','unit','hid','atoms','target')}
    train_keys=[];counts={}
    nb=len(z['batches'])
    for part in ('train','val'):
        code=z['code_'+part];bt=z['batch_'+part]
        ok=np.isin(code,[0,3,5,6,7]);rm=np.isin(code,[1,2,4])
        assert np.array_equal(ok,~rm)
        for nm in ('X','code','batch'):
            k=nm+'_'+part;aux[k]=z[k][ok].copy();train_keys.append(k)
        keep=aux['code_'+part];assert not np.isin(keep,[1,2,4]).any()
        n=np.bincount(8*bt[ok].astype('i8')+keep,minlength=nb*8).reshape(nb,8)
        assert (n[:,0]>0).all() and n[:,[1,2,4]].sum()==0
        assert sum(n[:,3:].ravel())>0
        if part=='train':
            assert n[:,[3,5,6,7]].min()>0
            assert np.isin(ix[ok],np.flatnonzero(ok)).all()
            counts['unique_training_rows']=int(len(np.unique(ix[ok])))
        counts['included_'+part]=int(ok.sum());counts['removed_'+part]=int(rm.sum())
        counts['ctrl_'+part]=int(n[:,0].sum())
        counts['single_'+part]=int(n[:,[1,2,4]].sum())
    # Label queried at inference does not affect training. All three predictions are cached in canonical order.
    aux['hid']=1
    key=hashlib.sha256()
    key.update(u.split('__')[0].encode())
    for k in train_keys+['batches','genes','atoms']:
        arr=aux[k];key.update((k+'|'+str(arr.shape)+'|'+str(arr.dtype)+'|'+vid(arr)).encode())
    return aux,key.hexdigest(),counts
```

## `singles`

第 63 至 73 行。

```python
def singles(dst,z,s):
    st=torch.load(dst/'selected.pt',map_location='cpu',weights_only=True)
    m=Variant(len(z['batches']),'Base',s).cuda()
    m.load_state_dict(st['weights'],strict=True);m.eval()
    data=pack(z)
    with torch.no_grad():
        x=[predict(m,*data[:2],dict(hid=j)) for j in (1,2,4)]
    out=np.stack(x,axis=1)
    assert out.shape==(len(z['batches']),3,2000) and np.isfinite(out).all()
    assert np.max(abs(out[:,0]-np.load(dst/'effects.npy',allow_pickle=False)))<5.e-7
    return out
```
