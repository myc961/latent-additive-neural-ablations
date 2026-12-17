# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `reference_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `fit`

第 7 至 24 行。

```python
def fit(parent,net,fn,order,q,job,h,steps):
    temp=tempdir(parent)
    # Pass the target vector with outer coefficient 1 to the original training function.
    # The stored mix_fraction and mix_sign give the actual coefficient of the observed z.
    j=0;snaps={}
    def tap(m):
        nonlocal j
        value=fn(m)
        if j in steps:
            snaps[str(j)]=value[0].detach().index_select(1,order).cpu().numpy().copy()
        j+=1
        return value
    fit_one(temp/'fit',net,tap,order,q,job,h)
    assert j==41 and tuple(map(int,snaps))==steps
    np.savez(temp/'states.npz',**snaps)
    record(temp/'receipt.json',dict(steps=list(steps),unit=job['unit'],seed=job['seed'],arm=job['arm'],
        files={n:sha(temp/n) for n in ['fit/receipt.json','states.npz']}))
    temp.rename(parent)
```

## `validate`

第 25 至 37 行。

```python
def validate(parent,net,fn,order,q,job,h,init,steps):
    extra=confirm(parent);assert extra['steps']==list(steps)
    assert (extra['unit'],extra['seed'],extra['arm'])==(job['unit'],job['seed'],job['arm'])
    ev=replay(parent/'fit',net,fn,order,q,job,h,init)
    with np.load(parent/'states.npz',allow_pickle=False) as snap:
        assert list(snap.files)==list(map(str,steps))
        for step in steps:
            a=snap[str(step)]
            assert a.shape==(len(init),3,2000) and np.isfinite(a).all()
            if step==0:assert np.array_equal(a[:,0],init)
            if step==ev['selected']:assert np.array_equal(a,np.load(parent/'fit/singles.npy',allow_pickle=False))
    ev['capture']=sha(parent/'receipt.json')
    return ev
```
