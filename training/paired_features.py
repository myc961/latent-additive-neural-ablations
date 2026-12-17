"""Portable version of the paired expression features used in the GSE90063 experiment.

Only training arrays are accepted by make(). Labels on these arrays must already
exclude the hidden single-target response, validation cells, and test cells.
No expression matrix or pretrained weights are downloaded by this file.
"""
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from scipy.sparse import csr_matrix
NEW=('PairComplex','PairSym','PairFree','PairDiff','PairFlip')
WIDTH=8
FLIP_SEED=61743

def make(z,tr):
    x,c,b=z['x'],z['c'],z['b']
    ii=np.unique(tr,return_index=True)[1]
    dose=z['dose'].astype('i')
    assert len(dose)==len(z['names']) and x.shape[1]==2000
    assert np.array_equal(dose[1:25],np.eye(24,dtype='i')) and not dose[0].any()
    nb=len(z['batch']);n=len(dose)
    slot=c[ii]*nb+b[ii]
    cnt=np.bincount(slot,minlength=n*nb)
    hats=csr_matrix((1./cnt[slot],(slot,np.arange(len(ii)))),shape=(n*nb,len(ii)))
    mu=hats@x[ii].astype('f8')
    enc={tuple(np.flatnonzero(a)):i for i,a in enumerate(dose)}
    assert len(enc)==n and np.all(cnt[:nb]>0)
    # Each ordered record consists of a member, a condition containing it, the partner remainder, and a batch.
    edges=[]
    for atoms,i in enc.items():
        if not 2<=len(atoms)<=3:continue
        for j in atoms:
            k=enc.get(tuple(m for m in atoms if m!=j))
            if k is None:continue
            for q in range(nb):
                if cnt[i*nb+q] and cnt[k*nb+q]:edges.append((j,i,k,q))
    ed=np.array(edges,dtype='i')
    assert len(ed)>0
    flip=np.random.default_rng(FLIP_SEED).integers(0,2,size=len(ed),dtype='i')
    # Build two tables mapping query conditions to means of all eligible matched training pairs.
    row=[];rat=[];cols=[[],[],[],[]];num=np.zeros((n,24),dtype='i')
    for a,d in enumerate(dose):
        if a==0:continue
        jj=np.flatnonzero(d)
        for j in jj:
            good=np.flatnonzero((ed[:,0]==j)&((dose[ed[:,2]][:,jj].sum(1))==0))
            assert len(good)>0
            m,i,k,q=ed[good].T
            assert not np.any((i==a)|(k==a)) and np.all(k>0)
            assert np.all(dose[i]-dose[k]==np.eye(24,dtype='i')[j])
            num[a,j]=len(good)
            row.extend([a]*len(good));rat.extend([1./(len(jj)*len(good))]*len(good))
            ix=i*nb+q;iy=k*nb+q;sw=flip[good]
            for dest,src in zip(cols,[ix,iy,np.where(sw,iy,ix),np.where(sw,ix,iy)]):
                dest.extend(src.tolist())
    # Only used training cells contribute. Repeated slots are never counted as additional samples.
    ctr=mu[np.arange(len(mu))%nb]
    mapped=[]
    for col in cols:
        w=csr_matrix((np.array(rat),(np.array(row),np.array(col))),shape=(n,n*nb))
        assert np.allclose(w.sum(axis=1).A1,(dose.sum(1)>0).astype(float))
        non=w.tocoo()
        assert np.all(non.col//nb!=non.row)
        mapped.append((w@(mu-ctr)).astype('f'))
    x,y,fx,fy=mapped
    np.testing.assert_allclose(x+y,fx+fy,atol=3e-6)
    assert np.all(num.astype(bool)==dose.astype(bool))
    assert np.isfinite(np.stack(mapped)).all()
    return dict(plus=x,minus=y,fp=fx,fm=fy,counts=num,edges=ed,flip=flip)

def design(v,k):
    x,y=v['plus'],v['minus']
    if k=='PairDiff':x,y=x-y,np.zeros_like(y)
    elif k=='PairFlip':x,y=v['fp'],v['fm']
    else:assert k in NEW
    # Both channels share one scale per condition. The zero vector remains zero.
    h=np.stack([x,y],axis=1).astype('f8')
    scale=np.sqrt((h*h).mean(axis=(1,2),keepdims=True))
    return (h/np.where(scale>0,scale,1.)).astype('f')

class PairFeatures(nn.Module):
    """Use signed paired profiles as an extra channel of the first expression layer."""
    def __init__(self,bank,kind):
        super().__init__()
        self.kind=kind
        self.register_buffer('profile',torch.from_numpy(bank),persistent=False)
        self.u=nn.Linear(2000,WIDTH,bias=False)
        self.v=nn.Linear(2000,WIDTH,bias=False)
        self.mix=nn.Linear(2*WIDTH,128,bias=False)
        nn.init.zeros_(self.mix.weight)
        if kind=='PairFree':
            self.c=nn.Parameter(self.v.weight.detach().clone())
            self.d=nn.Parameter(self.u.weight.detach().clone())
    def features(self,p):
        x,y=p[:,0,:],p[:,1,:]
        a,b=self.u.weight,self.v.weight
        # Free starts at the same structured block as complex but the lower weights are untied.
        if self.kind=='PairFree':c,d=self.c,self.d
        else:c,d=b,a
        uv=torch.cat((torch.cat((a,b if self.kind=='PairSym' else -b),dim=1),torch.cat((c,d),dim=1)),dim=0)
        return F.linear(p.flatten(1),uv)
    def forward(self,index):
        p=self.profile.index_select(0,index)
        return self.mix(torch.tanh(self.features(p)))


def attach(net,profiles,kind,seed):
    """Call after constructing the backbone, before constructing the optimizer."""
    assert kind in NEW
    assert net.gene_encoder.network[0].in_features==2007 and net.gene_encoder.network[0].out_features==128
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed+611017)
        module=PairFeatures(design(profiles,kind),kind)
    net.gmodule=module.to(next(net.parameters()).device)
    return net

def downstream(net,x):
    layers=net.gene_encoder.network
    for n in range(1,len(layers)):x=layers[n](x)
    return x

def estimate(net,x,dose,bc,idx):
    first=net.gene_encoder.network[0](torch.cat((x,bc),1))
    h=downstream(net,first+net.gmodule(idx))
    return net.decoder(torch.cat((h+net.pert_encoder(dose),bc),1),library_size=None)


def check_algebra():
    """Shape, initial state, algebra and gradient checks only. These are not benchmark scores."""
    torch.set_num_threads(1)
    ar=np.arange(3*2*2000,dtype=np.float32).reshape(3,2,2000)
    ar=np.sin(ar/23.).astype('f')
    ar[0]=0
    for kind in NEW:
        torch.manual_seed(611059)
        layer=PairFeatures(ar,kind)
        got=layer.features(layer.profile)
        x,y=layer.profile.unbind(1)
        assert got.shape==(3,16)
        assert torch.equal(layer(torch.arange(3)),torch.zeros(3,128))
        if kind in ('PairComplex','PairFree'):
            q=torch.complex(x,y)@torch.complex(layer.u.weight,layer.v.weight).T
            torch.testing.assert_close(got,torch.cat([q.real,q.imag],dim=1),rtol=2e-5,atol=4.e-6)
        assert sum(p.numel()for p in layer.parameters())==(66048 if kind=='PairFree'else 34048)
        with torch.no_grad():layer.mix.weight.fill_(0.01)
        out=layer(torch.arange(3))
        assert out[0].count_nonzero()==0
        out.square().mean().backward()
        assert all(p.grad is not None and torch.isfinite(p.grad).all() and p.grad.norm()>0 for p in layer.parameters())
    print('Paired feature shapes, zero-start, parameter counts, real/complex map and gradients checked.')
if __name__=='__main__':check_algebra()
