"""Numerical audit using raw matrices. Does not construct or call the model under test."""
import numpy as np
import torch
from torch.nn import functional as F

class NumericalCheck:
    def __init__(self,z):
        self.a=int(z['hid']);self.t=self.a.bit_length()-1
        self.controls=[z['X_train'][(z['code_train']==0)&(z['batch_train']==i)] for i in range(7)]
        self.c=torch.as_tensor(z['mu_train'][:,0],dtype=torch.float32,device='cuda')
        self.hot=torch.eye(7,device='cuda')
        self.mask=torch.zeros((4,3),device='cuda')
        self.mask[1:]=torch.eye(3,device='cuda')
        self.targets=torch.as_tensor([[(i>>j)&1 for j in range(3)]for i in range(8)],dtype=torch.float32,device='cuda')
        x=torch.as_tensor(np.concatenate(self.controls),device='cuda')
        bc=torch.as_tensor(np.repeat(np.eye(7,dtype='f'),list(map(len,self.controls)),axis=0),device='cuda')
        self.mean=torch.as_tensor(z['mu_train'][:,0],device='cuda',dtype=torch.float64)
        weights=bc.T.double()
        self.mixer=(weights/weights.sum(1,keepdim=True)).contiguous()
        self.x=torch.cat((x,bc),dim=1).repeat_interleave(8,dim=0)
        self.batch=bc.repeat_interleave(8,dim=0)
        self.n=len(x)
        self.labels=self.targets.repeat(len(x),1)
        self.grouped={}

    def prepare(self,ctx):
        key=ctx.key()
        if key not in self.grouped:
            v=torch.as_tensor(ctx.features,device='cuda')
            hot=self.hot[:,None,None,:].expand(*v.shape[:3],7)
            mu=self.c[:,None,None,:].expand_as(v)
            self.grouped[key]=[torch.cat([b,hot],-1).reshape(-1,2007) for b in (mu+v,mu)]
        return self.grouped[key]

    @torch.no_grad()
    def run(self,state,ctx,cellwise=False):
        st={k[4:] if k.startswith('net.') else k:v.cuda() for k,v in state.items()}
        pre='main.' if ctx is not None else ''
        def mlp(label,x):
            prefix=pre+label+'.network.'
            def linear(x,k):
                key=prefix+str(k)+'.'
                return F.linear(x,st[key+'weight'],st[key+'bias'])
            v=linear(x,0)
            for k in (1,5):
                v=F.relu(F.layer_norm(linear(v,k),(128,),None,None,1.e-5))
            return linear(v,9)
        def encode(x):return mlp('gene_encoder',x)
        def treatment(x):return mlp('pert_encoder',x)
        def decode(z,h):return mlp('decoder.network',torch.cat((z,h),1))
        patch=torch.zeros((7,3,32),device='cuda')
        spread=0.
        if ctx is not None:
            c,d=self.prepare(ctx)
            phi=(encode(c)-encode(d)).reshape(7,3,-1,32)
            table=treatment(self.mask)
            effect=table[1:]-table[0]
            if ctx.kind=='PathGate':
                u=effect[None,:,None,:].expand_as(phi)
                inp=torch.cat((phi,u,torch.abs(phi-u)),3)
                y=F.linear(inp,st['router.0.weight'],st['router.0.bias']).tanh()
                logits=F.linear(y,st['router.2.weight'])
                alpha=torch.softmax(logits,dim=2)
                spread=float((alpha[:,self.t]-.25).abs().mean())
                q=torch.sum(alpha*phi,dim=2)
            else:q=phi.mean(dim=2)
            partner=(effect.sum(0)-effect)*.5
            den=(effect.square().mean(-1,keepdim=True)+1.e-6).sqrt()
            patch=F.linear((q+ctx.partner*partner-ctx.own*effect)/den,st['projection.weight'])
        k=self.t
        if cellwise:
            out=[];plain=[]
            for i,x in enumerate(self.controls):
                v=torch.as_tensor(x,device='cuda')
                h=self.hot[i:i+1].repeat(len(x),1)
                p=self.targets[self.a:self.a+1].repeat(len(x),1)
                z=encode(torch.cat([v,h],dim=1));u=treatment(p)
                out.append(decode(z+(u+patch[i,k]),h).cpu().numpy().mean(0,dtype='f8')-x.mean(0,dtype='f8'))
                plain.append(decode(z+u,h).cpu().numpy().mean(0,dtype='f8')-x.mean(0,dtype='f8'))
            a,b=np.stack(out),np.stack(plain)
        else:
            z=encode(self.x);u=treatment(self.labels)
            dz=torch.zeros((7,8,32),device='cuda')
            dz[:,1]=patch[:,0];dz[:,2]=patch[:,1];dz[:,4]=patch[:,2]
            group=self.batch.view(self.n,8,7)[:,0].argmax(dim=1)
            out=decode(z+(u+dz[group].view(-1,32)),self.batch)
            bare=decode(z+u,self.batch)
            def avg(y):return ((self.mixer@y.reshape(self.n,-1).double()).reshape(7,8,2000)[:,self.a]-self.mean).cpu().numpy()
            a,b=avg(out),avg(bare)
        return a,b,float(patch[:,k].norm()),spread
