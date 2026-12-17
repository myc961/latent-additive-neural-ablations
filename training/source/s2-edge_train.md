# 周二 · 组内表征、少样本与标签

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `edge_train.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `Terms`

第 4 至 56 行。

```python
class Terms:
    def __init__(self,data):
        self.order=torch.as_tensor(data['order'],dtype=torch.long,device='cuda')
        self.a,self.b=torch.as_tensor(PAIRS.T,dtype=torch.long,device='cuda')
        self.pos=torch.as_tensor(data['position'],dtype=torch.long,device='cuda')
        self.anchor=torch.as_tensor(data['anchor'],dtype=torch.float64,device='cuda')
        self.identity=torch.as_tensor(data['single'],dtype=torch.float64,device='cuda')
        self.sq=self.identity.square().sum(1)
        self.targets={};self.flags={}
        for arm in VARIANTS:
            tag,goal=plan(arm,data)
            self.targets[arm]=torch.as_tensor(goal,dtype=torch.float64,device='cuda')
            self.flags[arm]=tag
    def extra(self,sc,arm):
        p=sc.mean(0);z=sc.new_zeros(())
        mean,edge,use,_=self.flags[arm]
        common=(p.mean(0)-self.anchor).square().mean() if mean else z
        v=p.index_select(0,self.a)-p.index_select(0,self.b)
        edge_loss=(v-self.targets[arm]).square().sum()/(9*p.shape[-1]) if edge else z
        if use:
            signed=use*torch.nn.functional.cosine_similarity(v.index_select(0,self.pos),self.identity,dim=1,eps=1e-12)
            identity=(2.*self.sq*(1-signed)).sum()/(9*p.shape[-1])
        else:identity=z
        return common,edge_loss,identity
    def evaluate(self,fn,net,arm):
        eff,_,rec,vm=fn(net);sc=eff.index_select(1,self.order)
        cc,edge,identity=self.extra(sc,arm)
        loss=rec+cc+edge+identity
        v=torch.stack([rec,cc,edge,identity,loss,vm]).detach().cpu().tolist()
        assert min(v)>-1.e-12 and np.isfinite(v).all()
        return sc,loss,dict(zip(('train','common','edges','identity','objective','val'),v))
    def check_terms(self,init,bag):
        # Check the new terms against NumPy and several independent gradient identities, without test labels.
        p=init.detach().cpu().numpy().mean(0)
        v=p[PAIRS[:,0]]-p[PAIRS[:,1]]
        y=bag['single'];xx=v[bag['position']]
        ang=(xx*y).sum(1)/np.maximum(np.linalg.norm(xx,axis=1),1.e-12)/np.maximum(np.linalg.norm(y,axis=1),1.e-12)
        gaps=[]
        for arm in VARIANTS:
            tag,edge=plan(arm,bag)
            truth=[np.mean((p.mean(0)-bag['anchor'])**2) if tag[0] else 0.,
              np.sum((v-edge)**2)/(9*2000) if tag[1] else 0.,
              2.*np.sum((y*y).sum(1)*(1.-tag[2]*ang))/(9*2000) if tag[2] else 0.]
            a=init.detach().requires_grad_(True)
            c=self.extra(a,arm)
            gaps.append(max(abs(float(q.detach())-t) for q,t in zip(c,truth)))
            if arm in ('Mean','Edge','ID'):
                dv=torch.autograd.grad(sum(c),a)[0].cpu().numpy()
                if arm=='Mean':gaps.append(float(np.max(abs(dv-dv[:,:1]))))
                else:gaps.append(float(np.max(abs(dv.sum(1)))))
                if arm=='ID' and len(y)==1:gaps.append(float(np.max(abs(dv[:,0]))))
        assert max(gaps)<1.e-10
        return max(gaps)
```

## `compare_rc`

第 57 至 59 行。

```python
def compare_rc(dst,info):
    rc=confirm(dst);assert rc['meta']==info
    return rc
```

## `fit`

第 60 至 93 行。

```python
def fit(dst,net,fn,terms,arm,info,init):
    if (dst/'receipt.json').exists():return compare_rc(dst,info)
    start=time.perf_counter();model=copy.deepcopy(net).eval().requires_grad_(True)
    pars=list(model.parameters());opt=torch.optim.Adam(pars,lr=3.e-5,foreach=True)
    trace=[];best=math.inf
    for step in range(41):
        stop();opt.zero_grad(set_to_none=True)
        with torch.set_grad_enabled(step<40):
            sc,loss,point=terms.evaluate(fn,model,arm)
            if step==0:assert torch.equal(init,sc)
            row=dict(step=step,**point,grad_norm='')
            if point['val']<best:
                best=point['val'];picked=step
                best_sc=sc.detach().cpu().numpy().copy()
                weights={k:x.detach().cpu().clone() for k,x in model.state_dict().items()}
            if step<40:
                loss.backward()
                row['grad_norm']=float(torch.nn.utils.clip_grad_norm_(pars,1.,error_if_nonfinite=True))
                opt.step()
        trace.append(row)
    assert opt.state and all(int(q['step'])==40 for q in opt.state.values())
    assert picked==np.argmin([r['val'] for r in trace])
    temp=tempdir(dst)
    torch.save(weights,temp/'selected.pt');table(temp/'trace.csv',trace)
    np.save(temp/'singles.npy',best_sc,allow_pickle=False)
    del pars,opt
    model.load_state_dict(torch.load(temp/'selected.pt',map_location='cpu',weights_only=True),strict=True)
    with torch.no_grad():sc,_,values=terms.evaluate(fn,model,arm)
    g=float(np.max(abs(sc.cpu().numpy()-np.load(temp/'singles.npy',allow_pickle=False))))
    h=max(abs(float(trace[picked][k])-v) for k,v in values.items())
    assert g<1.e-10 and h<1.e-10
    record(temp/'receipt.json',dict(meta=info,selected=picked,best_val=best,loss_gap=h,pred_gap=g,created=now(),duration=time.perf_counter()-start,
      files={f.name:sha(f) for f in temp.iterdir()}))
    temp.rename(dst);return compare_rc(dst,info)
```
