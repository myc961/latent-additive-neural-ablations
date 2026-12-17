# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `matrices.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `logscale`

第 3 至 12 行。

```python
def logscale(M,ix,cc,colsall):
 sub=M[ix]
 total=np.asarray((sub if colsall else sub[:,cc]).sum(axis=1)).ravel().astype('f8')
 assert (total>0).all()
 ret=np.empty((len(ix),len(cc)),'f')
 for j in range(0,len(ix),256):
  y=sub[j:j+256,cc].toarray().astype('f8')
  ret[j:j+256]=np.log1p(y*10000/total[j:j+256,None])
 assert np.isfinite(ret).all()
 return ret
```

## `select`

第 13 至 18 行。

```python
def select(A,d):
 # Supplemental fixed panel determined entirely from shared zero training controls.
 ix=np.flatnonzero((d.zero.values=='train')&(d.condition.values=='control'))
 m=logscale(A,ix,np.arange(A.shape[1]),True)
 score=m.var(axis=0,dtype='f8')
 return np.argsort(-score,kind='stable')[:2000]
```

## `features`

第 19 至 23 行。

```python
def features(d):
 names=sorted(d.condition.unique(),key=lambda c:(len(toset(c)),c));genes=names[1:1+int(d.loc[d.ord==1,'condition'].nunique())]
 x=np.array([[int(t in toset(c)) for t in genes] for c in names],dtype='f')
 assert np.array_equal(x.sum(axis=1),[len(toset(c)) for c in names])
 return names,genes,x
```
