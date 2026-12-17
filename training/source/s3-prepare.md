# 周二 · 模拟隐藏、方向约束与门控

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `prepare.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `moments`

第 4 至 35 行。

```python
def moments(u,mode,d,ch,t):
    budget,fold=u.split('__',1)
    path=sf.DATA[budget]/'data'/fold/'cells.npz'
    assert sha(path)==ch['cells_sha']
    with np.load(path,allow_pickle=False) as z:
        assert set(z.files)=={key+'_'+split for key in ('X','code','batch') for split in ('train','val')}
        x=z['X_train'];k=z['code_train'];b=z['batch_train']
    ix=np.arange(len(x))
    if mode!='regular':
        with np.load(sf.FOLDERS[mode]/'mappings'/(u+'.npz'),allow_pickle=False) as z:ix=z[str(d)]
    assert np.array_equal(ix[ix],ix) and np.array_equal(k[ix],k) and np.array_equal(b[ix],b)
    assert np.array_equal(ix[np.isin(k,[0,1,2,4])],np.flatnonzero(np.isin(k,[0,1,2,4])))
    m=np.zeros((len(t['batches']),8,2000),'f8')
    count=np.zeros(m.shape[:2],dtype='i8');eff=np.zeros_like(count,dtype='f8');v=np.zeros_like(m)
    for i in range(len(m)):
        for j in range(8):
            ids,mult=np.unique(ix[(b==i)&(k==j)],return_counts=True)
            if not len(ids):assert j==t['order'][0] and budget=='zero';continue
            a=x[ids].astype('f8');pr=mult/mult.sum()
            count[i,j]=len(ids);eff[i,j]=1/(pr@pr)
            m[i,j]=pr@a
            if len(ids)>1:v[i,j]=a.var(0,ddof=1)/eff[i,j]
            else:
                assert j!=0 and count[i,0]>1
                v[i,j]=v[i,0]*eff[i,0]
    m-=m[:,:1].copy()
    vv=[t['order'][j] for j in t['sel']]
    assert np.max(np.abs(m[:,vv]-t['obs']))<1.e-8
    for i,j in enumerate(t['order']):
        assert np.max(np.abs(m[:,7]-m[:,7^j]-t['emp'][:,i,:,2]))<1.e-8
    assert np.isfinite(v).all() and np.isfinite(m).all()
    return m,v,count,eff
```
