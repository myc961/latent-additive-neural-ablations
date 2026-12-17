# 周二 · 模拟隐藏、方向约束与门控

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `extend.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `extend`

第 5 至 54 行。

```python
def extend(z,si,base,check=False):
    dev='cuda';seed=int(z['seeds'][si])
    x,n,pairs=make_edges(z,si,check)
    mats=design(x,n,seed)
    v,labels,val=targets(z,dev)
    use=[i for i,(j,k) in enumerate(pairs) if j in v]
    trpairs=[pairs[i] for i in use]
    assert len(use)==len(v)*(len(v)-1)
    x=torch.from_numpy(x).to(dev);m=torch.from_numpy(mats).to(dev)
    xt=x[use];mt=m[:,use].contiguous()
    net=Mixer(seed,dev)
    for name,p in net.named_parameters():p.data.copy_(torch.from_numpy(base[name]).to(dev))
    opt=torch.optim.Adam(net.parameters(),lr=START,foreach=False)
    params=list(net.parameters())
    snap=[torch.empty((MORE+1,*a.shape),device=dev) for a in params]
    history=[]
    for step in range(MORE+1):
        q,_=net(mt,xt)
        out=combine(q,trpairs,v)
        loss=(out-labels).square().mean((1,2,3))
        with torch.no_grad():
            vl=(out-val).square().mean((1,2,3))
            history.append(torch.stack([loss.detach(),vl],1))
            for a,h in zip(params,snap):h[step].copy_(a)
        if step<MORE:
            opt.param_groups[0]['lr']=END+(START-END)*.5*(1+math.cos(math.pi*step/(MORE-1)))
            opt.zero_grad(set_to_none=True)
            loss.sum().backward()
            opt.step()
    with torch.no_grad():
        curve=torch.stack(history,0).cpu().numpy()
        old=base['curve'][base['best'],np.arange(len(ARMS)),:]
        assert np.allclose(curve[0],old,rtol=5.e-6,atol=2e-8)
        best=curve[:,:,1].argmin(0)
        assert np.isfinite(curve).all()
        take=torch.as_tensor(best,device=dev)
        ix=torch.arange(len(ARMS),device=dev)
        fixed={name:t[take,ix] for (name,_),t in zip(net.named_parameters(),snap)}
        for name,p in net.named_parameters():p.copy_(fixed[name])
        pred,alpha=net(m,x)
        G=combine(pred,pairs,[0,1,2])
        avgw=combine(alpha,pairs,[0,1,2]).mean((1,3))
        vcheck=(G[:,:,v]-val).square().mean((1,2,3)).cpu().numpy()
        assert np.allclose(vcheck,curve[best,np.arange(len(ARMS)),1],rtol=2.e-5,atol=2.e-8)
        assert torch.allclose(avgw.sum(-1),torch.ones_like(avgw[:,:,0]),atol=1.e-5)
        simple=combine(x.permute(3,0,1,2),pairs,[0,1,2])
        allp=torch.cat([G,simple,simple.mean(0,keepdim=True),simple[:4].mean(0,keepdim=True)],0)
        state={nr+'_'+key:opt.state[pr][key].detach().cpu().numpy() for nr,pr in net.named_parameters() for key in ('exp_avg','exp_avg_sq')}
        final={nr+'_last':buf[-1].cpu().numpy() for (nr,_),buf in zip(net.named_parameters(),snap)}
        return dict(pred=allp.cpu().numpy(),**state,**final,curve=curve,best=best,weights=avgw.cpu().numpy(),**{k:a.cpu().numpy() for k,a in fixed.items()})
```
