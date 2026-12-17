# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `align_factor_fit.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `compute`

第 17 至 59 行。

```python
def compute(arm):
    assert arm in NEW_ARMS;side,factor=arm.split('_');src=FA/arm;dst=src/'arms'
    if (src/'output.json').is_file():verify(src/'output.json');return
    plan=freeze_f();guard();fr=verify(src/'frozen.json')
    assert fr['runs']==144 and fr['lock']==sha(src/'lock.json') and fr['pred_gap']<5e-7 and fr['loss_gap']<1.e-7
    files=[FA/'plan.json',src/'frozen.json'];dst.mkdir(exist_ok=True)
    # VP uses pairs only. Changing only triples does not change any input of eta.
    base_mode='regular' if factor=='triple' else side
    rates={(r['unit'],int(r['draw'])):float(r['eta']) for r in rows(P/'support'/base_mode/'estimates.csv')}
    ctx=make_ctx(side);FOLDERS[arm]=RAW/arm;sd=ctx['seeds'];ds=ctx['draws']
    jobs={(r['unit'],int(r['draw']),int(r['seed'])):r for r in rows(src/'index.csv')}
    assert sd==[42,314,2718] and ds==[1103,1217] and len(jobs)==144
    weights=[]
    for u in ctx['units']:
        guard();bank=dict(genes=None,seeds=np.array(sd),draws=np.array(ds),arms=np.array(CODES))
        with np.load(RAW/arm/'queries'/(u+'.npz'),allow_pickle=False) as init:
            for d in ds:
                t=visibility(u,arm,d,ctx['bp'][u,sd[0]])
                assert t['branch']=='FBMPT'
                e=rates[u,0 if factor=='triple' else d];assert 0<e<1.
                bank['genes']=t['genes'];H=np.repeat(t['obs'].mean(1,keepdims=True),3,axis=1)
                for s in sd:
                    q=init[f'{d}_{s}'].astype('f8');z=src/'runs'/f'{d}_{s}'/u
                    job=jobs[u,d,s];ref=rc(z,job['checksum'],'singles.npy')
                    assert ref['meta']['lock']==fr['lock'] and ref['meta']['unit']==u and ref['meta']['arm']=='Off'
                    init0=q.copy();select=np.load(z/'singles.npy',allow_pickle=False)
                    z=RAW/arm/'runs'/f'{d}_{s}'/u
                    m=rc(z,job['base'],'effects.npy')
                    assert m['meta']['lock']==sha(RAW/arm/'lock.json') and m['meta']['unit']==u
                    pred=np.load(z/'effects.npy',allow_pickle=False)
                    assert abs(q[:,0]-pred).max()<5.e-6;q[:,0]=pred
                    fused=q+(select-init0);x,obj=features(fused,t);w=solve(obj);val,gap=optimal(obj,w)
                    assert gap<1.e-9
                    tuned=x@w
                    assert abs(val-np.mean((tuned[:,t['sel']]-t['val'])**2))<1.e-10
                    bank[f'{d}_{s}']=np.stack([q,tuned,(1-e)*q+e*H,(1-e)*tuned+e*H,H])
                    weights.append(dict(unit=u,arm=arm,draw=d,seed=s,off_step=ref['selected'],eta=e,source=base_mode,val_mse=val,gap=gap,
                        **{'w_'+k:float(w[j]) for j,k in enumerate(t['branch'])}))
        f=dst/(u+'.npz');save_npz(f,bank);files.append(f)
    wf=src/'weights.csv';table(wf,weights);files.append(wf)
    assert len(weights)==144
    save(src/'output.json',dict(files=hashes(files),units=ctx['units'],arms=CODES,draws=ds,seeds=sd,arm=arm,n=len(weights)*len(CODES),created=now().isoformat()))
    print(arm,'Frozen',len(weights),len(CODES),flush=True)
```
