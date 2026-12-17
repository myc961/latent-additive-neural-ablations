"""Load the three pinned PerturBench classes and apply the benchmark-specific training schedule."""
from abc import abstractmethod
import logging, ast, __future__, hashlib, math
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
import numpy as np

SOURCE={
 'nn/mlp.py': ('ebe847f575cb10483b959465291cae776e774ac327d61df80bffaf0319e45680', ('MLP',)),
 'nn/decoders.py': ('e78931f2c07d6473e17c07246fc2b20d5e7425de61ae612314938e789d45067b', ('Decoder','DeepIsotropicGaussian')),
 'models/latent_additive.py': ('3c12651369b226d4a74bcbd09614af9ceecce18c7a1ab1e7b990b3ddd6d2084b', ('LatentAdditive',))}
class Base(nn.Module):
    """Benchmark shim for the Lightning environment, mirroring the published adapter."""
    COUNT_DISTRIBUTIONS=()
    def __init__(self,n_genes,n_perts,context,**kwargs):
        super().__init__()
        self.n_input_features=self.n_output_features=n_genes
        self.n_input_perturbation_features=n_perts
        self.n_total_covariates=context['batch_count']
        self.embedding_decoder=None
    def save_hyperparameters(self):pass
    def log(self,*args,**kwargs):pass
def factory(upstream):
    scope=dict(torch=torch,nn=nn,F=F,abstractmethod=abstractmethod,PerturbationModel=Base,log=logging.getLogger(__name__))
    for key,(sha,names) in SOURCE.items():
        file=Path(upstream)/'src/perturbench/modelcore'/key
        source=file.read_bytes().replace(b'\r\n',b'\n')
        if hashlib.sha256(source).hexdigest()!=sha:
            raise ValueError('Use the pinned unmodified PerturBench checkout. SHA256 mismatch in '+key)
        nodes=[x for x in ast.parse(source.decode('utf-8-sig')).body if isinstance(x,ast.ClassDef)and x.name in names]
        assert {n.name for n in nodes}==set(names)
        code=compile(ast.Module(body=nodes,type_ignores=[]),str(file),'exec',flags=__future__.annotations.compiler_flag)
        exec(code,scope)
    def base(nb):
        return scope['LatentAdditive'](n_genes=2000,n_perts=3,transform=None,context={'batch_count':nb},
             evaluation=None,n_layers=2,encoder_width=128,decoder_width=128,latent_dim=32,softplus_output=False,
             inject_covariates_encoder=True,inject_covariates_decoder=True,dropout=.1)
    return base

def gpu(x):return torch.as_tensor(x,dtype=torch.float32,device='cuda')
def forward_fn(z):
    hid=z['hid'];nb=len(z['batches'])
    nt=z['n_train'];nv=z['n_val'];tr=nt>0;va=nv>0
    tr[:,0]=False;va[:,0]=False
    assert (tr | ~va).all() and va.any() and tr.any()
    lim=7 if z['unit'].startswith('full') else 6
    assert tr.sum()==lim*nb
    yt=gpu(z['mu_train'][tr]);yv=gpu(z['mu_val'][va])
    assert torch.isfinite(yt).all() and torch.isfinite(yv).all()
    w=gpu(nt[tr]/nt[tr].sum())
    controls=[z['X_train'][(z['code_train']==0)&(z['batch_train']==i)] for i in range(nb)]
    means=np.stack([x.mean(0,dtype=np.float64) for x in controls])
    assert np.max(abs(means-z['mu_train'][:,0]))<=1.e-10
    tags=gpu([[(j>>k)&1 for k in range(3)] for j in range(8)])
    ctrl=gpu(np.concatenate(controls))
    hot=gpu(np.repeat(np.eye(nb),[len(v) for v in controls],axis=0))
    dose=tags.repeat(len(ctrl),1);bc=hot.repeat_interleave(8,dim=0)
    xx=ctrl.repeat_interleave(8,dim=0)
    A=hot.T.double();A=(A/A.sum(1,keepdim=True)).contiguous()
    it=torch.as_tensor(np.flatnonzero(tr),device='cuda')
    iv=torch.as_tensor(np.flatnonzero(va),device='cuda')
    ref=torch.tensor(means,dtype=torch.float64,device='cuda')
    def forward(net):
        assert not net.training
        v=net(xx,dose,{'batch':bc}).view(len(ctrl),-1)
        a=(A@v.double()).reshape(nb,8,2000)
        r=a.float().view(-1,2000)
        mse=(r.index_select(0,it)-yt).square().mean(1)
        val=(r.index_select(0,iv)-yv).square().mean()
        return a-ref[:,None,:],mse.mean(),(mse*w).sum(),val
    return forward

def refine(main,fold,arm,seed,steps,*,retain=False,loss_only=False):
    """Tune all parameters, keeping dropout off and including validation step 0."""
    from inside import InsideAdditive
    from legacy import Legacy
    from features import GATE
    z=fold.z
    assert not retain or arm not in GATE and arm!='Off'
    main.eval().requires_grad_(True)
    fn=forward_fn(z)
    with torch.no_grad():initial=fn(main)[0]
    assert not loss_only or retain
    active=(arm!='Off' and not loss_only)
    model=main if not active else InsideAdditive(main,z['mu_train'][:,0],fold.contexts[arm],seed)
    model.eval().requires_grad_(True)
    fold.idx=torch.tensor(fold.order,dtype=torch.long,device='cuda')
    penalty=Legacy(fold,initial) if retain else None
    params=list(model.parameters())
    assert sum(p.numel()for p in params)==627984+(0 if not active else 2592 if arm=='PathGate' else 1024)
    opt=torch.optim.Adam(params,lr=3.e-5,foreach=True)
    best=math.inf;history=[]
    for i in range(steps+1):
        opt.zero_grad(set_to_none=True)
        with torch.set_grad_enabled(i<steps):
            eff,_,tr,val=fn(model)
            if i==0:assert torch.equal(eff,initial)
            extra=penalty(eff,arm) if retain else tr.new_zeros(())
            loss=tr+extra
            train,reg,obj,v=torch.stack([tr,extra,loss,val]).detach().cpu().tolist()
            assert all(math.isfinite(t) for t in (train,reg,obj,v))
            history.append(dict(step=i,train=train,penalty=reg,objective=obj,val=v,grad_norm=''))
            if v<best:
                best=v;chosen=i;weights={k:t.detach().clone() for k,t in model.state_dict().items()}
            if i<steps:
                loss.backward()
                history[-1]['grad_norm']=float(torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True))
                opt.step()
    model.load_state_dict(weights,strict=True)
    with torch.no_grad():
        f,_,_,v=fn(model)
        assert float(v)==best and chosen==int(np.argmin([r['val'] for r in history]))
        if active:
            model.enabled=False
            without=fn(model)[0]
            assert torch.equal(without,fn(main)[0])
            assert torch.equal(f[:,[0,3,5,6,7]],without[:,[0,3,5,6,7]])
            model.enabled=True
        else:without=f
    a=z['hid']
    outputs=dict(active=f[:,a].cpu().numpy(),disabled=without[:,a].cpu().numpy(),initial=initial[:,a].cpu().numpy())
    return model,history,dict(selected=chosen,best=best,parameters=sum(p.numel()for p in params)),outputs
