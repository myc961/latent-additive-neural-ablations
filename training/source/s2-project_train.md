# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `project_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `Anchor`

第 45 至 79 行。

```python
class Anchor:
    def __init__(self,bag):
        def tensor(k,dtype):return torch.as_tensor(bag[k],device='cuda',dtype=dtype)
        self.order=tensor('order',torch.long)
        self.ix=tensor('mask',torch.long);self.weight=tensor('weight',torch.float32)
        self.target=tensor('target',torch.float32);self.ref=tensor('ref',torch.float64)
        self.group=tensor('group',torch.long)
    def evaluate(self,fn,model,arm):
        with torch.enable_grad():
            eff,_,rec,val=fn(model);sc=eff.index_select(1,self.order)
            y=(eff+self.ref[:,None,:]).float().view(-1,2000).index_select(0,self.ix)
            v=(y-self.target).square().mean(1)*self.weight
            ls,ld,lt=[(v*(self.group==i)).sum() for i in [1,2,3]]
            params=list(model.parameters())
            def flat(obj):
                tensors=torch.autograd.grad(obj,params,retain_graph=True,create_graph=False)
                return torch.cat([g.detach().flatten() for g in tensors]).double()
            gs=flat(ls);ss=gs@gs
            def coef(obj,active):
                if not active:return ss*0.,ss*0.
                dot=gs@flat(obj)
                return dot,(-dot/torch.where(ss>0,ss,torch.ones_like(ss))).clamp_min(0.)
            dp,bp=coef(ld,arm!='ProjectTriple')
            dt,bt=coef(lt,arm!='ProjectPair')
            penalty=(bp+bt)*ls
            obj=rec+penalty
            raw=[rec,penalty,obj,val,ls,ld,lt,ss,dp,dt,bp,bt]
            out=torch.stack(raw).detach().cpu().tolist()
            assert np.isfinite(out).all() and min(out[:8])>=0
            assert abs(out[0]-sum(out[4:7]))<max(1.e-8,out[0]*1.e-6)
            assert all(abs(max(0.,-z/out[7] if out[7]>0 else 0.)-a)<1.e-9 for z,a in zip(out[8:10],out[10:]))
            return sc,obj,dict(zip(('train','penalty','objective','val','single','pair','triple','gs2','dot_pair','dot_triple','beta_pair','beta_triple'),out))
    def check(self,init,bag):
        assert bag['group'].min()==1 and abs(bag['weight'].sum()-1.)<1.e-12
        return abs(bag['weight'].sum()-1.)
```

## `run_w`

第 80 至 117 行。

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
                if limit and count>=limit:progress('project_'+mode,'pilot',count);return
            gc.collect();torch.cuda.empty_cache()
            progress('project_'+mode,count,'/',cfg['work'],u,d,round(time.perf_counter()-tic,1))
    assert count==cfg['work'] and len(index)==cfg['n']
    for name,rr in [('index',index),('checks',checks)]:
        f=path/(name+'.csv');table(f,rr);fs.append(f.relative_to(P).as_posix())
    record(path/'frozen.json',dict(files=fingerprint(fs),lock=lock,n=cfg['n'],fits=count,
        check=max(g['error'] for g in checks),max_gap=max(max(r['loss_gap'],r['pred_gap']) for r in index)))
    progress('project_'+mode,'FROZEN',count,len(index))
```
