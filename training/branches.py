"""Residual perturbation branches as run on GSE90063, with local import paths removed."""
import numpy as np
import hashlib
TAU=20.
A=('MLoRE','Member','Fixed','Count')
PERMS={'VecPerm1':74123,'VecPerm2':74124,'VecPerm3':74125}
B=('Wukong','FMBPerm','Vector','Wide',*PERMS)
def nphash(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
import torch
from torch import nn
from torch.nn import functional as F
def tensor(x):return torch.as_tensor(x,device='cuda')


def counts(z,tr):
    # Distinct cells. Repeated training slots never count as additional observations.
    return np.bincount(z['c'][np.unique(tr,return_index=True)[1]].astype(int),minlength=len(z['dose']))
def weights(z,tr,k):
    n=counts(z,tr);multi=z['dose'].sum(1)>1
    vals=n/(n+TAU)
    slots=np.bincount(z['c'].astype(int),minlength=len(n))
    centre=np.average(vals[multi],weights=slots[multi])
    if k=='Member':vals[:]=0
    if k=='Fixed':vals[:]=centre
    vals[~multi]=1
    return vals.astype('f')[:,None],float(centre)
def remap(z,tr,seed):
    x=z['dose']
    order=x.sum(1)
    n=counts(z,tr)
    idx=np.arange(len(x))
    rng=np.random.default_rng(seed)
    for size in (2,3):
        ids=np.flatnonzero(order==size)
        ids=rng.permutation(ids)
        ids=ids[n[ids].argsort(kind='stable')]
        for block in np.array_split(ids,len(ids)//16):
            mix=rng.permutation(block)
            idx[mix]=np.roll(mix,-1)
    assert np.all(order[idx]==order) and np.all((order>1)==(idx!=np.arange(len(x))))
    assert len(np.unique(idx))==len(x)
    return idx

class RoleAdapter(nn.Module):
    """Common label path plus sparse low-rank experts shared by the many label combinations."""
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.common=nn.Linear(24,32,bias=False)
        self.down=nn.Linear(24,16,bias=False)
        self.up=nn.Parameter(torch.empty(4,4,32).uniform_(-.5,.5))
        self.gate=nn.Linear(24,4,bias=False)
    def raw(self,x):
        generic=self.common(x)
        v=self.down(x).reshape(-1,4,4)
        local=torch.bmm(v.transpose(0,1),self.up).transpose(0,1)
        logits=self.gate(x)
        top,ids=logits.topk(2,dim=1)
        weights=F.softmax(top,dim=1)
        ids3=ids.unsqueeze(-1).expand(-1,-1,32)
        return generic+(local.gather(1,ids3)*weights[:,:,None]).sum(1)


    def forward(self,index):
        x=self.X.index_select(0,index)
        original=self.raw(x)
        if not hasattr(self,'alpha'):return original
        # Identical experts for standalone labels and their exposure in multiples.
        members=x@self.raw(self.X[1:25])
        w=self.alpha.index_select(0,index)
        return w*original+(1.-w)*members

class LegacyFMB(nn.Module):
    def __init__(self,dose):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.register_buffer('pairs',torch.triu_indices(24,24,offset=1),persistent=False)
        self.E=nn.Parameter(torch.randn(24,16)*.25)
        self.read=nn.Sequential(nn.Linear(276,64,bias=False),nn.SiLU(),nn.Linear(64,32,bias=False))
    def forward(self,index):
        i,j=self.pairs.unbind(0)
        a=self.X.index_select(0,index)
        g=self.E@self.E.T
        x=(a.index_select(1,i)*a.index_select(1,j))*g[i,j]
        return self.read(x)

class VectorFMB(nn.Module):
    """Pair feature pooling as in NFM Eq.3, followed by one common nonlinear readout."""
    def __init__(self,dose,width):
        super().__init__()
        self.register_buffer('X',torch.from_numpy(dose),persistent=False)
        self.E=nn.Parameter(torch.randn(24,16)*.25)
        self.read=nn.Sequential(nn.Linear(16,width,bias=False),nn.SiLU(),nn.Linear(width,32,bias=False))
    def forward(self,index):
        a=self.X.index_select(0,index)
        q=((a@self.E).square()-a@self.E.square())*.5
        q=q*(a.sum(1,keepdim=True)>1)
        return self.read(q)

def attach(net,z,k,s,tr):
    assert k in A+B
    rng=torch.cuda.get_rng_state();meta={}
    x=z['dose']
    assert np.array_equal(x[1:25],np.eye(24))
    if k=='FMBPerm' or k in PERMS:
        perm=remap(z,tr,PERMS.get(k,74123))
        x=x[perm];meta['alternative']=nphash(x)
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(s+950000)
        if k in A:
            g=RoleAdapter(x)
            if k!='MLoRE':
                w,mean=weights(z,tr,k)
                g.register_buffer('alpha',torch.from_numpy(w),persistent=False)
                meta.update(w_hash=nphash(w),mean_weight=mean)
        elif k in ('Wukong','FMBPerm'):g=LegacyFMB(x)
        else:g=VectorFMB(x,411 if k=='Wide' else 64)
    net.gmodule=g.cuda()
    assert torch.equal(rng,torch.cuda.get_rng_state())
    return dict(arm=k,initial=signature(g),added=sum(v.numel() for v in g.parameters()),labels=nphash(z['dose']),**meta)

def signature(net):
    return hashlib.sha256(b''.join(t.detach().cpu().numpy().tobytes() for t in net.state_dict().values())).hexdigest()

def estimate(net,x,dose,bc,idx):
    h=net.gene_encoder(torch.cat((x,bc),1))
    v=net.pert_encoder(dose)+net.gmodule(idx)
    return net.decoder(torch.cat((h+v,bc),1),library_size=None)

@torch.inference_mode()
def validate(net,val,indices):
    net.eval()
    x,d,b,y=val
    return (estimate(net,x,d,b,indices)-y).square().sum(1).double().mean().item()/2000

@torch.inference_mode()
def queries(net,z,x,ctrl,disable=False):
    net.eval()
    nb=len(ctrl);nk=len(z['voc']);out=[]
    vc=net.pert_encoder(torch.eye(nk,device='cuda'))
    ids=torch.arange(1,nk+1,device='cuda')
    if not disable:vc=vc+net.gmodule(ids)
    for j,ix in enumerate(ctrl):
        xx=tensor(x[ix]);cb=torch.eye(nb,device='cuda')[j].expand(len(ix),-1)
        h=net.gene_encoder(torch.cat([xx,cb],1))
        h=h.unsqueeze(0)+vc.unsqueeze(1)
        y=net.decoder(torch.cat((h,cb.unsqueeze(0).expand(nk,-1,-1)),2).reshape(nk*len(ix),-1),library_size=None)
        out.append(y.view(nk,len(ix),-1).double().mean(1).cpu().numpy()-z['ctrl'][j])
    return np.stack(out)
