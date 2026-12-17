# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `block_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `term`

第 76 至 77 行。

```python
def term(name,data):
    return data['levels'][W_ARMS.index(name)]
```

## `Anchor`

第 111 至 131 行。

```python
class Anchor:
    def __init__(self,bag):
        self.order=torch.as_tensor(bag['order'],device='cuda',dtype=torch.long)
        self.h=torch.as_tensor(bag['H'],device='cuda',dtype=torch.float64)
        self.w={k:torch.as_tensor(term(k,bag),device='cuda',dtype=torch.float64) for k in W_ARMS}
    def compute(self,sc,arm):
        return (self.w[arm]*(sc[:,0].mean(0)-self.h).square()).mean()
    def evaluate(self,fn,model,arm):
        eff,_,rec,val=fn(model);sc=eff.index_select(1,self.order)
        penalty=self.compute(sc,arm);loss=rec+penalty
        vals=torch.stack([rec,penalty,loss,val]).detach().cpu().tolist()
        assert min(vals)>=0 and np.isfinite(vals).all()
        return sc,loss,dict(zip(('train','penalty','objective','val'),vals))
    def check(self,init,bag):
        x=init.detach().cpu().numpy();a=init.detach().requires_grad_(True);diffs=[]
        for k in W_ARMS:
            w=term(k,bag);v=self.compute(a,k);g=torch.autograd.grad(v,a)[0].cpu().numpy()
            dx=x[:,0].mean(0)-bag['H'];grad=np.zeros_like(x)
            grad[:,0]=2*w*dx/(len(x)*2000)
            diffs.extend([abs(float(v.detach())-float(w@(dx*dx)/2000)),float(abs(g-grad).max())])
        assert max(diffs)<1.e-10;return max(diffs)
```

## `run_w`

第 132 至 169 行。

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
                if limit and count>=limit:progress('block_'+mode,'pilot',count);return
            gc.collect();torch.cuda.empty_cache()
            progress('block_'+mode,count,'/',cfg['work'],u,d,round(time.perf_counter()-tic,1))
    assert count==cfg['work'] and len(index)==cfg['n']
    for name,rr in [('index',index),('checks',checks)]:
        f=path/(name+'.csv');table(f,rr);fs.append(f.relative_to(P).as_posix())
    record(path/'frozen.json',dict(files=fingerprint(fs),lock=lock,n=cfg['n'],fits=count,
        check=max(g['error'] for g in checks),max_gap=max(max(r['loss_gap'],r['pred_gap']) for r in index)))
    progress('block_'+mode,'FROZEN',count,len(index))
```
