# 周四 · 专家与交互的独立消融

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `score.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `readout`

第 30 至 126 行。

```python
def readout(t):
    assert t in GROUPS
    a=verify(PLAN)
    f=ROOT/'audit'/(t+'_sealed.json')
    if not f.is_file():raise SystemExit('未封存，不打开测试向量 '+t)
    seal=verify(f)
    assert seal['fits']==432 and seal['group']==t
    root=OUT/t;root.mkdir(exist_ok=True,parents=True)
    baseline=BASE/'results/main/long.csv';prior=BASE/'results/main/audit.json'
    locked=rd(prior)['files']
    assert sha(baseline)==locked['results/main/long.csv']
    refs={(q['unit'],int(q['seed'])):q for q in rows(baseline) if q['code']=='All' and q['dataset']=='GSE90063'}
    if t!='g9zero':
        name={'g9alllow':'scarce','g9cap':'cap49'}[t]
        altbase=BASE/name/'long.csv'
        assert sha(altbase)==rd(BASE/name/'audit.json')['files'][name+'/long.csv']
        refs={(q['unit'],int(q['seed'])):q for q in rows(altbase) if q['code']=='All' and q['dataset']=='GSE90063'}
    pastfile=OLD/'reports'/'by_fit.csv'
    previous={(a['unit'],int(a['seed']),a['model']):a for a in rows(pastfile) if a['model'] in PRIOR}
    assert len(previous)==144
    checks={(q['unit'],int(q['seed'])):q for q in rows(ROOT/'audit/models.csv') if q['group']==t}
    paths=[PLAN,f,baseline,prior,BASE/'evaluate.py',BASE/'independent.py',Path(__file__)]
    paths.extend([pastfile,ROOT/'audit'/(t+'_cpu.json'),ROOT/'audit'/'inputs.json',ROOT/'audit'/'splits.csv'])
    if t!='g9zero':paths.extend([altbase,BASE/name/'audit.json'])
    scores=[];all_hist=[];loss=[];errors=[];predfiles=[]
    for r in cases(t):
        u=r['unit'];hfile=BASE/'holdout'/(u+'.npz')
        assert sha(hfile)==locked['holdout/'+u+'.npz']
        paths.append(hfile)
        truth=get(hfile)
        assert truth['counts'].sum()==int(r['target_test'])
        assert truth['genes'].shape==(2000,)
        with np.load(DAT/'folds'/(u+'.npz'),allow_pickle=False) as z:
            genes=z['genes'];voc=z['voc'];lab=z['lab'];sub=lab-1
        assert str(voc[sub[0]])==r['target'] and np.array_equal(genes,truth['genes'])
        # Reconstruct the test vector from cell-level counts and compare with historical frozen vectors.
        other=raw_truth(r)
        err_truth=max(float(np.max(np.abs(truth[k]-other[k]))) for k in ('y','h','alt','counts'))
        assert err_truth<1.e-10
        values=[];contrasts=[]
        for s in SEEDS:
            yhs=[];tags=[];prev=None
            for k in CODES:
                d=folder(t,k,s,u);ok=d/'ok.json';rec=rd(ok);paths.append(ok)
                if k=='All':
                    base=sha(ok);assert base==checks[u,s]['ref']
                else:
                    reg=OLD/k/'audit'/'registration.json' if reuse(t,k) else PLAN
                    assert base==rec['ref'] and rec['plan']==sha(reg) and rec['timing']==checks[u,s]['mode']
                    assert rec['initial']==checks[u,s]['initial'] and rec['val_control']==checks[u,s]['vctrl']
                assert (rec['unit'],rec['seed'],rec['kind'])==(u,s,k)
                assert rec['input']==checks[u,s]['train_sha']
                info=dict(group=t,mode=SETN[t],unit=u,panel=int(r['panel']),triplet=r['atoms'],target=r['target'],seed=s,model=k,reused=reuse(t,k))
                hist,meta=certify(d,rec)
                if k!='All':
                    if prev is not None:assert all(x['order_sha']==y['order_sha'] for x,y in zip(hist,prev))
                    prev=hist
                loss.append(dict(**info,**meta))
                for row in hist:
                    all_hist.append(dict(**info,epoch=int(row['epoch']),train_mse=float(row['train_mse']),val_mse=float(row['val_mse']),selected=int(row['epoch'])==rec['selected']))
                p=get(d/'pred.npz')
                for nm,v in [('genes',genes),('voc',voc),('lab',lab)]:assert np.array_equal(p[nm],v)
                part=p['pred'][:,sub]
                assert part.shape==(7,3,2000) and np.isfinite(part).all()
                yhs.append(part)
                tags.append(dict(**info,test_cells=int(r['target_test']),test_hash=r['tested_hash'],source=rel(d/'pred.npz')))
            pred=np.stack(yhs)
            q,h=pools(pred,truth)
            vals=scoreall(q,h,truth)
            chk=backup(q[:,0],truth)
            a0=np.column_stack([vals[k] for k in FOUR+['independent_r','mae']])
            err_alt=float(np.max(abs(a0-chk)))
            err_base=max(abs(float(refs[u,s][key])-vals[key][0]) for key in METRICS)
            err_contrast=max(abs(np.corrcoef(row,truth['h'])[0,1]-vals['same_r'][j]) for j,row in enumerate(h))
            assert max(err_alt,err_base,err_contrast)<1e-10 and np.isfinite(a0).all()
            old_err=0.
            if t=='g9zero':
                for j,k in enumerate(CODES):
                    if k not in PRIOR:continue
                    ref=previous[u,s,k]
                    assert ref['test_hash']==r['tested_hash']
                    old_err=max(old_err,max(abs(float(ref[f])-vals[f][j]) for f in METRICS))
                assert old_err<1e-10,old_err
            errors.append(dict(old_table_error=old_err,group=t,unit=u,seed=s,ref=base,truth_error=err_truth,ref_error=err_base,separate_scoring_error=err_alt,contrast_error=err_contrast,original_vs_counts=float(other['error'])))
            for j,row in enumerate(tags):
                for key in METRICS:row[key]=float(vals[key][j]);row['delta_'+key]=float(vals[key][j]-vals[key][0])
                scores.append(row)
            values.append(q[:,0]);contrasts.append(h)
        fv=root/'vectors'/(u+'.npz')
        pack(fv,seed=np.array(SEEDS),code=np.array(CODES),genes=genes,y=truth['y'],p=np.stack(values),contrast=truth['h'],ph=np.stack(contrasts),counts=truth['counts'])
        predfiles.append(fv)
    assert len(scores)==432 and len(errors)==36
    for nm,body in [('scores',scores),('history',all_hist),('fits',loss),('checks',errors)]:
        csvfile=root/(nm+'.csv');tab(csvfile,body,True);paths.append(csvfile)
    assert not pd.DataFrame(scores).duplicated(['unit','model','seed']).any()
    assert np.isfinite(pd.DataFrame(scores)[METRICS].values).all()
    return paths+predfiles
```
