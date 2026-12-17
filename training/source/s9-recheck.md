# 周四 · 专家与交互的独立消融

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `recheck.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `mlp`

第 6 至 13 行。

```python
def mlp(w,name,x):
    for i in (0,1,5,9):
        p=name+'.network.'+str(i)
        x=x@w[p+'.weight'].T+w[p+'.bias']
        if i in (1,5):
            x=x-x.mean(1,keepdims=True)
            x=np.maximum(x/np.sqrt((x*x).mean(1,keepdims=True)+1e-5),0)
    return x
```

## `sim`

第 14 至 16 行。

```python
def sim(x):
    a=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    return float((a@a.T)[np.triu_indices(len(x),1)].mean())
```

## `spread`

第 17 至 18 行。

```python
def spread(x):
    return float(np.linalg.norm(x-x.mean(0))/np.sqrt(len(x)))
```

## `branch_numpy`

第 20 至 67 行。

```python
def branch_numpy(k,z,tr,w,cfg):
    node=z['dose'].astype('d')
    # Calculate distinct training cells and slots independently of the training layer.
    nr=np.zeros(len(node),int)
    distinct={int(i):int(c) for i,c in zip(tr,z['c'])}
    np.add.at(nr,list(distinct.values()),1)
    if k=='All':return np.zeros((len(node),32))
    if k in A:
        down=w['gmodule.down.weight'].reshape(4,4,24)
        prod=np.einsum('erk,erd->ekd',down,w['gmodule.up'])
        xx=node@w['gmodule.gate.weight'].T
        cho=np.argsort(-xx,axis=1)[:,:2]
        pp=np.take_along_axis(xx,cho,1)
        pp=np.exp(pp-pp.max(1,keepdims=True))
        ww=np.zeros_like(xx)
        np.put_along_axis(ww,cho,pp/pp.sum(1,keepdims=True),1)
        v=node@w['gmodule.common.weight'].T+np.einsum('ce,ci,eid->cd',ww,node,prod)
        if k!='MLoRE':
            joint=node.sum(1)>1
            alpha=np.ones((len(node),1))
            wgt=nr/(nr+20.0)
            mix=np.average(wgt[z['c'][z['c']>=25]])
            assert abs(mix-cfg['module']['mean_weight'])<1e-12
            alpha[joint,0]={'Member':0,'Fixed':mix,'Count':wgt[joint]}[k]
            assert cfg['module']['w_hash']==nphash(alpha.astype('f'))
            members=node@v[1:25]
            v=members+alpha*(v-members)
        return v
    assert k in B
    raw=z['dose']; idxs=np.arange(len(raw))
    if k in PERMS or k=='FMBPerm':
        rg=np.random.default_rng({'VecPerm1':74123,'VecPerm2':74124,'VecPerm3':74125,'FMBPerm':74123}[k])
        for nc in [2,3]:
            ix=rg.permutation(np.where(raw.sum(1)==nc)[0])
            order=ix[np.argsort(nr[ix],kind='stable')]
            for part in np.array_split(order,int(len(ix)/16)):
                perm=rg.permutation(part)
                idxs[perm]=np.concatenate((perm[1:],perm[:1]))
        assert np.sum(idxs!=np.arange(len(raw)))==624
        assert cfg['module']['alternative']==nphash(raw[idxs])
    X=node[idxs];i,j=np.triu_indices(24,k=1)
    m=X[:,i]*X[:,j];e=w['gmodule.E']
    vals=e[i]*e[j]
    cross=m*vals.sum(-1) if k in B[:2] else m@vals
    a=cross@w['gmodule.read.0.weight'].T
    v=(a/(1+np.exp(-a)))@w['gmodule.read.2.weight'].T
    assert not np.any(v[:25])
    return v
```

## `training_orders`

第 69 至 81 行。

```python
def training_orders(z,s):
    c=z['c'];b=z['b'];n=len(c)
    ctrl=[np.where((b==j)&(c==0))[0] for j in range(7)]
    rng=np.random.default_rng(s);h=hashlib.sha256()
    while True:
        order=rng.permutation(n)
        ids=np.empty(n,dtype=np.int64)
        for i,group in enumerate(ctrl):
            mask=b[order]==i
            ids[mask]=rng.choice(group,mask.sum())
        assert np.array_equal(b[ids],b[order]) and not c[ids].any()
        h.update(order.tobytes());h.update(ids.tobytes())
        yield h.hexdigest()
```

## `inspect`

第 83 至 133 行。

```python
def inspect(t,k,s,u,z,tr,force=False):
    d=folder(t,k,s,u);cfg=rd(d/'ok.json')
    out=FILE/t/str(s)/u/(k+'.json')
    if out.exists() and not force:
        prev=rd(out)
        if prev['script']==sha(Path(__file__)) and prev['ref']==sha(d/'ok.json'):
            assert all(sha(d/f)==h for f,h in cfg['files'].items())
            return prev
    assert cfg['unit']==u and cfg['seed']==s and cfg['kind']==k
    assert all(sha(d/f)==h for f,h in cfg['files'].items())
    w={key:v.numpy().astype('d') for key,v in torch.load(d/'model.pt',map_location='cpu',weights_only=True).items()}
    node=z['dose'].astype('d');p=mlp(w,'pert_encoder',node)
    ids=z['lab']

    v=branch_numpy(k,z,tr,w,cfg)
    p=p+v
    cos,sd=(None,None) if k=='All' or k in B else (sim(v[1:25]),spread(v[1:25]))
    nb=len(z['batch']);one=np.eye(nb)
    pred=get(d/'pred.npz')
    assert np.array_equal(pred['lab'],ids) and np.array_equal(pred['genes'],z['genes'])
    ctrls=[np.flatnonzero((z['b']==i)&(z['c']==0)) for i in range(nb)]
    pos=np.empty(len(z['b']),int)
    err=0.;raw=[]
    for j,ci in enumerate(ctrls):
        a=z['x'][ci].astype('d')
        b=np.tile(one[j],(len(a),1))
        pos[ci]=np.arange(len(ci))+sum(len(x) for x in raw)
        h=mlp(w,'gene_encoder',np.column_stack((a,b)))
        raw.append(h)
        for idx in ids:
            y=mlp(w,'decoder.network',np.column_stack((h+p[idx],b)))
            delta=y.mean(0)-a.mean(0)-pred['pred'][j,idx-1]
            err=max(err,float(np.max(abs(delta))))
    ref=np.empty(len(z['v']),dtype='i8')
    rng=np.random.default_rng(s+1)
    for j,ci in enumerate(ctrls):
        m=z['z']==j
        ref[m]=rng.choice(ci,m.sum())
    assert not z['c'][ref].any() and np.array_equal(z['b'][ref],z['z'])
    latent=np.vstack(raw)[pos[ref]]+p[z['v']]
    decin=np.column_stack((latent,one[z['z']]))
    loss=0.
    for i in range(0,len(decin),512):
        fit=mlp(w,'decoder.network',decin[i:i+512])
        loss+=np.square(fit-z['y'][i:i+512]).sum()
    val=loss/z['y'].size
    # Tolerances for GPU single precision vs independent CPU double precision.
    assert err<2e-5 and abs(val-cfg['best_val'])<1e-6,(t,k,u,s,err,val,cfg['best_val'])
    record=dict(group=t,unit=u,model=k,seed=s,script=sha(Path(__file__)),ref=sha(d/'ok.json'),max_pred_error=err,max_val_error=float(abs(val-cfg['best_val'])),val_replayed=float(val),residual_cos=cos,residual_spread=sd,combined_cos=sim(p[1:25]),combined_spread=spread(p[1:25]))
    js(out,record,True)
    return record
```
