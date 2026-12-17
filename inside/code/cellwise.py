"""Paired cell-wise training from the first epoch for the internal branch."""
import math, random, hashlib, numpy as np, torch
from torch import nn
from inside import InsideAdditive

class Joint(InsideAdditive):
    def branch(self):
        # The usual path still uses the original dropout masks. The extra
        # reference calls share the same trainable encoders without consuming RNG.
        switched=[m for m in (self.main.gene_encoder,self.main.pert_encoder) if m.training]
        for m in switched:m.eval()
        try:return super().branch()
        finally:
            for m in switched:m.train()

class Path(nn.Module):
    def __init__(self, base_class, fold, arm, seed):
        super().__init__()
        self.net=base_class(7)
        if arm!='Base':
            self.net=Joint(self.net,fold.z['mu_train'][:,0],fold.contexts[arm],seed)

    def forward(self,x,dose,batch):
        return self.net(x,dose,{'batch':batch})

    def original(self):
        return self.net.main if isinstance(self.net,Joint) else self.net

def tensor(x):return torch.as_tensor(x,device='cuda')
def aligned(z):
    rows=[];treatments=((np.arange(8)[:,None]&[1,2,4])!=0).astype('f')
    for key in ('train','val'):
        x=z['X_'+key];codes=z['code_'+key].astype('int64');bt=z['batch_'+key].astype('int64')
        assert x.shape==(len(codes),2000) and x.dtype==np.float32
        assert z['hid'] in (1,2,4) and not (codes==z['hid']).any()
        rows.append((x,codes,bt,treatments[codes],np.eye(7,dtype='f')[bt]))
    controls=[np.flatnonzero((rows[0][1]==0)&(rows[0][2]==i)) for i in range(7)]
    assert min(map(len,controls))>0
    return rows,controls

def refs(indices,bt,rng,controls):
    out=np.empty(len(indices),dtype=np.int64)
    selected=bt[indices]
    for k,pool in enumerate(controls):
        mask=selected==k
        out[mask]=rng.choice(pool,mask.sum())
    return out

def validation(z,seed):
    ((x,c,bt,d,bc),(v,vc,vb,vd,vbc)),controls=aligned(z)
    vr=refs(np.arange(len(v)),vb,np.random.default_rng(seed+1),controls)
    assert np.all(bt[vr]==vb) and not c[vr].any()
    return vr,tuple(map(tensor,(x[vr],vd,vbc,v)))

def first_epoch_study(base_class,fold,seed,arm,stop,*,graph_mode=True,replay_first=False):
    """The historical zero-shot cell-wise schedule, with one modified forward call."""
    z=fold.z
    ((x,c,bt,d,bc),(v,vc,vb,vd,vbc)),controls=aligned(z)
    torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    rng=np.random.default_rng(seed)
    net=Path(base_class,fold,arm,seed).cuda()
    vr,(vx,vd,vbc,vy)=validation(z,seed)
    n=len(x)
    yt,dt,bct=map(tensor,[x,d,bc])
    opt=torch.optim.Adam(net.parameters(),lr=3e-4,weight_decay=1e-8,capturable=True,fused=True)
    Y=torch.empty((128,2000),device='cuda');X=torch.empty_like(Y)
    DD=torch.empty((128,3),device='cuda');BB=torch.empty((128,7),device='cuda')
    MM=torch.empty(128,device='cuda')
    nstep=math.ceil(n/128)
    pad=nstep*128-n
    keep=tensor((np.arange(nstep*128)<n).astype('f').reshape(-1,128))
    def step():
        opt.zero_grad(set_to_none=True)
        pred=net(X,DD,BB)
        lossvec=net.original().decoder.reconstruction_loss(pred,Y,reduction='none')
        total=(lossvec*MM).sum()
        loss=total/MM.sum()
        loss.backward()
        opt.step()
        return total.detach(),loss.detach()*MM.sum()

    def probe():
        before=torch.cuda.get_rng_state()
        active=net(X,DD,BB)
        after=torch.cuda.get_rng_state()
        torch.cuda.set_rng_state(before)
        ordinary=net.original()(X,DD,{'batch':BB})
        assert torch.equal(active,ordinary)
        assert torch.equal(torch.cuda.get_rng_state(),after)
        torch.cuda.set_rng_state(before)
        return hashlib.sha256(active.detach().cpu().numpy().tobytes()).hexdigest()
    def ident():
        h=hashlib.sha256()
        for p in net.original().parameters():h.update(p.detach().cpu().numpy().tobytes())
        return h.hexdigest()

    graph=None;history=[];best=math.inf;selected=0;state=None
    audit=dict(first_weight=ident(),val_refs=hashlib.sha256(vr.tobytes()).hexdigest())
    for epoch in range(1,2501):
        stop()
        net.train()
        order=rng.permutation(n)
        ref=np.concatenate([refs(order[j:j+128],bt,rng,controls) for j in range(0,n,128)])
        assert (bt[ref]==bt[order]).all() and not c[ref].any()
        key=hashlib.sha256(order.tobytes()+ref.tobytes()).hexdigest()
        if pad:
            order=np.pad(order,(0,pad),mode='edge');ref=np.pad(ref,(0,pad),mode='edge')
        ii=tensor(order);jj=tensor(ref)
        xx=yt.index_select(0,jj).view(nstep,128,-1);yy=yt.index_select(0,ii).view(nstep,128,-1)
        dd=dt.index_select(0,ii).view(nstep,128,-1);bb=bct.index_select(0,ii).view(nstep,128,-1)
        values=torch.empty((2,nstep),device='cuda')
        for i in range(nstep):
            X.copy_(xx[i]);Y.copy_(yy[i]);DD.copy_(dd[i]);BB.copy_(bb[i]);MM.copy_(keep[i])
            if epoch==1 and i==0:
                with torch.no_grad():audit['first_batch']=probe()
            if not graph_mode or (epoch==1 and i<4):
                result=step()
                if epoch==1 and i==0 and arm!='Base':
                    audit['grad']=float(net.net.projection.weight.grad.norm())
                    assert math.isfinite(audit['grad'])
            else:
                if graph is None:
                    graph=torch.cuda.CUDAGraph()
                    with torch.cuda.graph(graph):
                        captured=step()
                graph.replay()
                result=captured
            values[0,i].copy_(result[0]);values[1,i].copy_(result[1])
        net.eval()
        with torch.inference_mode():
            err=(net(vx,vd,vbc)-vy).square().sum(-1)
            train,obj,val=torch.stack([values[0].double().sum()/n/2000,values[1].double().sum()/n/2000,err.double().mean()/2000]).tolist()
        assert math.isfinite(train) and math.isfinite(val)
        history.append(dict(epoch=epoch,train=train,val=val,objective=obj,order=key))
        if val<best:
            best=val;selected=epoch
            state={k:p.detach().clone() for k,p in net.state_dict().items()}
        if replay_first or (epoch>=5 and epoch-selected>=50):break
    assert all(int(z['step'].item())==epoch*nstep for z in opt.state.values())
    del graph
    net.load_state_dict(state,strict=True);net.eval()
    with torch.inference_mode():
        check=float((net(vx,vd,vbc)-vy).square().sum(-1).double().mean()/2000)
    assert abs(check-best)<1e-7
    audit.update(selected=selected,best=best,nstep=nstep,steps=nstep*epoch)
    return net,history,audit

@torch.no_grad()
def query(model,z):
    """Return batch-level target effect and disabled forward, never an output mixture."""
    model.eval()
    out=[];bare=[]
    (train,_),controls=aligned(z)
    for i,ix in enumerate(controls):
        x=train[0][ix];j=len(x)
        assert j<=256
        hot=torch.zeros((j,7),device='cuda');hot[:,i]=1
        y=torch.zeros((j,3),device='cuda');y[:,int(z['hid']).bit_length()-1]=1
        xx=tensor(x)
        ab=model(xx,y,hot)
        original=model.original()(xx,y,{'batch':hot})
        if isinstance(model.net,Joint):
            model.net.enabled=False
            check=model(xx,y,hot)
            model.net.enabled=True
            assert torch.equal(check,original)
        else:assert torch.equal(ab,original)
        out.append(ab.cpu().numpy().mean(0,dtype='float64')-x.mean(0,dtype='float64'))
        bare.append(original.cpu().numpy().mean(0,dtype='float64')-x.mean(0,dtype='float64'))
    return np.stack(out),np.stack(bare)
