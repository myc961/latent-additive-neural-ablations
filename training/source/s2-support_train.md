# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `support_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `term`

第 45 至 50 行。

```python
def term(name,data):
    eta=float(data['eta'])
    k='center' if name=='Center' else ('batch' if name=='ByBatch' and len(data['HB'])>1 else 'single')
    w={'Half':.5,'Opposite':1.-eta,'Always':1.}.get(name,eta)
    h={'ToZero':np.zeros_like(data['H']),'Precision':data['HP']}.get(name,data['HB'] if k=='batch' else data['H'])
    return k,w,h
```

## `Anchor`

第 86 至 118 行。

```python
class Anchor:
    def __init__(self,bag):
        self.order=torch.as_tensor(bag['order'],device='cuda',dtype=torch.long)
        self.par={}
        for name in W_ARMS:
            k,w,h=term(name,bag);self.par[name]=k,w,torch.as_tensor(h,device='cuda',dtype=torch.float64)
    def compute(self,sc,arm):
        k,w,h=self.par[arm]
        v=sc[:,0] if k=='batch' else (sc.mean(0).mean(0) if k=='center' else sc[:,0].mean(0))
        return (v-h).square().mean()*w
    def evaluate(self,fn,model,arm):
        eff,_,rec,val=fn(model);sc=eff.index_select(1,self.order)
        penalty=self.compute(sc,arm);loss=rec+penalty
        vals=torch.stack([rec,penalty,loss,val]).detach().cpu().tolist()
        assert min(vals)>=0 and np.isfinite(vals).all()
        return sc,loss,dict(zip(('train','penalty','objective','val'),vals))
    def check(self,init,bag):
        ref=init.detach().cpu().numpy()
        diffs=[]
        for key in W_ARMS:
            a=init.detach().requires_grad_(True)
            k,w,h=term(key,bag);value=self.compute(a,key)
            gradient=torch.autograd.grad(value,a)[0].cpu().numpy()
            g=np.zeros_like(ref);b=len(ref)
            if k=='batch':
                delta=ref[:,0]-h;g[:,0]=2*w*delta/(b*2000)
            elif k=='single':
                delta=ref[:,0].mean(0)-h;g[:,0]=2*w*delta/(b*2000)
            else:
                delta=ref.mean((0,1))-h;g[:]=2*w*delta/(b*3*2000)
            diffs.extend([abs(float(value.detach())-float(w*np.mean(delta**2))),float(abs(g-gradient).max())])
        assert max(diffs)<1e-10
        return max(diffs)
```

## `run_w`

第 119 至 156 行。

```python
def run_w(mode,pre=False,limit=0):
    cfg=prepare_w(mode);path=ROOT_W/mode
    if pre:return
    lock=sha(path/'lock.json')
    if (path/'frozen.json').is_file():
        pack=read(path/'frozen.json');verify(pack['files']);assert pack['lock']==lock
        print(mode,'already frozen');return
    tic=time.perf_counter();index=[];checks=[];fs=[];count=0
    for u in cases0(mode):
        for d in draws0(mode):
            stop();z,z0,ix=input0(mode,u,d)
            with np.load(path/'moments'/(str(d)+'_'+u+'.npz'),allow_pickle=False) as g:bag={k:g[k] for k in g.files}
            fn=forward_fn(z);terms=Anchor(bag);lookup=unique(bag)
            for s in seeds0(mode):
                stop();net,init_tag=seed_net(mode,u,d,s,z,fn)
                with torch.no_grad():init=fn(net)[0].index_select(1,terms.order).detach()
                if s==seeds0(mode)[0]:checks.append(dict(unit=u,draw=d,seed=s,error=terms.check(init,bag)))
                saved={}
                for name in W_ARMS:
                    key=lookup[name]
                    if key not in saved:
                        dst=fpath(mode,u,d,s,key)
                        info=dict(mode=mode,unit=u,seed=s,draw=d,arm=key,lock=lock,initial=init_tag,rowmap=vid(ix),start=vid(init.cpu().numpy()))
                        a=fit(dst,net,fn,terms,key,info,init)
                        f=dst/'receipt.json';fs.append(f.relative_to(P).as_posix())
                        saved[key]=dict(selected=a['selected'],pred_gap=a['pred_gap'],loss_gap=a['loss_gap'],receipt=sha(f))
                        count+=1
                    index.append(dict(unit=u,draw=d,seed=s,arm=name,source=key,**saved[key]))
                del net,init
                if limit and count>=limit:progress('support_'+mode,'pilot',count);return
            gc.collect();torch.cuda.empty_cache()
            progress('support_'+mode,count,'/',cfg['work'],u,d,round(time.perf_counter()-tic,1))
    assert count==cfg['work'] and len(index)==cfg['n']
    for name,rr in [('index',index),('checks',checks)]:
        f=path/(name+'.csv');table(f,rr);fs.append(f.relative_to(P).as_posix())
    record(path/'frozen.json',dict(files=fingerprint(fs),lock=lock,n=cfg['n'],fits=count,
        check=max(g['error'] for g in checks),max_gap=max(max(r['loss_gap'],r['pred_gap']) for r in index)))
    progress('support_'+mode,'FROZEN',count,len(index))
```
