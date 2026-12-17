"""Recreate the archived ordinary CPU training path used only for full-size seed 1905."""
import numpy as np
import torch
from cellwise import Path as Network,aligned,refs

@torch.no_grad()
def cpu_prediction(net,z):
    """Use the same CPU sums and batch sizes as the original 1905 benchmark."""
    assert next(net.parameters()).device.type=='cpu' and not net.training
    (train,_),groups=aligned(z)
    out=[]
    for i,ids in enumerate(groups):
        xs=train[0][ids];parts=[]
        for start in range(0,len(xs),256):
            part=xs[start:start+256]
            bc=torch.zeros((len(part),7));bc[:,i]=1.
            t=torch.zeros((len(part),3));t[:,int(z['hid']).bit_length()-1]=1.
            parts.append(net(torch.from_numpy(part),t,{'batch':bc}).numpy())
        out.append(np.concatenate(parts).mean(0,dtype=np.float64)-xs.mean(0,dtype=np.float64))
    return np.stack(out)

def train_cpu(base,fold,seed=1905,replay_first=False):
    assert seed==1905
    torch.set_num_threads(3);torch.manual_seed(seed)
    wrapped=Network(base,fold,'Base',seed)
    model=wrapped.original()
    z=fold.z
    ((x,c,bt,d,b),(v,cv,bv,dv,bvc)),ctrl=aligned(z)
    xv,dv,bvc=map(torch.from_numpy,(v,dv,bvc))
    xx,dd,bb=map(torch.from_numpy,(x,d,b))
    rng=np.random.default_rng(seed)
    valid=refs(np.arange(len(v)),bv,np.random.default_rng(seed+1),ctrl)
    optimizer=torch.optim.Adam(model.parameters(),lr=3.e-4,weight_decay=1.e-8)
    best=float('inf');selected=0;history=[]
    def loss(rows,ix,D,B,Y):
        return model.decoder.reconstruction_loss(model(xx[ix],D[rows],{'batch':B[rows]}),Y[rows])
    for epoch in range(1,2501):
        wrapped.train()
        order=rng.permutation(len(x));total=0.
        for i in range(0,len(x),128):
            rows=order[i:i+128];ids=refs(rows,bt,rng,ctrl)
            step=loss(rows,ids,dd,bb,xx)
            optimizer.zero_grad(set_to_none=True)
            step.backward();optimizer.step()
            total+=float(step.detach())*len(rows)
        wrapped.eval()
        with torch.no_grad():
            val=sum(float(loss(slice(i,i+128),valid[i:i+128],dv,bvc,xv))*len(valid[i:i+128]) for i in range(0,len(v),128))/len(v)
        assert np.isfinite(total) and np.isfinite(val)
        history.append(dict(epoch=epoch,train=total/len(x)/2000,val=val/2000,objective=total/len(x)/2000))
        if val<best:
            best=val;selected=epoch;winner={k:t.detach().clone()for k,t in wrapped.state_dict().items()}
        if replay_first or epoch>=5 and epoch-selected>=50:break
    wrapped.load_state_dict(winner,strict=True)
    pred=cpu_prediction(model,z)
    return wrapped,history,dict(selected=selected,best=best/2000,backend='CPU'),dict(active=pred,disabled=pred)
