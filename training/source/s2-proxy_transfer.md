# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `proxy_transfer.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `center`

第 6 至 7 行。

```python
def center(x):
    return x-x.mean(1,keepdims=True)
```

## `bc`

第 8 至 9 行。

```python
def bc(x):
    return (x[:,1]-x[:,2]).mean(0)
```

## `dose`

第 10 至 17 行。

```python
def dose(a,b,u):
    # analytic optimizer on the segment b -> a
    v=a-b;dd=float(v@v)
    if dd<1.e-25:return 0.5
    w=float(np.clip((v@(u-b))/dd,0.,1.))
    grad=float(v@(b+w*v-u))
    assert min(-w*grad,(1-w)*grad)>-1.e-9
    return w
```

## `opt`

第 18 至 20 行。

```python
def opt(x,y):
    s=bc(x);v=bc(y)
    return float((s-v)@(s-v)/2000)
```

## `adapt`

第 21 至 40 行。

```python
def adapt(cur,teacher,pair,y):
    mean=cur.mean(1,keepdims=True)
    f0=center(cur);t=center(teacher);d=center(pair)
    b=bc(y)
    assert np.isfinite(b).all()
    w=dose(bc(t),bc(d),b);sw=dose(bc(f0),bc(d),b)
    z=w*t+(1.-w)*d
    rho=dose(bc(z),np.zeros_like(b),b)
    alpha=dose(bc(z),bc(f0),b)
    variants=dict(Keep=f0,Aux=t,Pair=d,Half=.5*(t+d),Proxy=z,Self=sw*f0+(1.-sw)*d,Wrong=-z,
                  Shrink=rho*z,Retain=alpha*z+(1.-alpha)*f0)
    assert list(variants)==NAMES
    loss={a:opt(v,y) for a,v in variants.items()}
    assert loss['Proxy']<=min(loss[k] for k in ['Aux','Pair','Half'])+1.e-12
    assert loss['Retain']<=min(loss['Proxy'],loss['Keep'])+1.e-12 and loss['Shrink']<=loss['Proxy']+1.e-12
    assert loss['Self']<=min(loss['Keep'],loss['Pair'])+1.e-12
    out={k:(mean+x if k!='Keep' else cur) for k,x in variants.items()}
    assert max(abs(x.mean(1,keepdims=True)-mean).max() for x in out.values())<1.e-10
    v=dict(teacher=w,self_fraction=sw,retained=rho,replaced=alpha)
    return out,v,loss
```

## `aux`

第 75 至 81 行。

```python
def aux(path,unit,d,s,reg,t):
    r=reg[unit,d,s]
    q=path/'runs'/(r['source_draw']+'_'+str(s))/r['source']/'proxy_queries.npy'
    assert sha(q)==r['queries']
    mat=np.load(q,allow_pickle=False)
    idx=[(1,2,4).index(x) for x in t['order']]
    return mat[:,idx]
```
