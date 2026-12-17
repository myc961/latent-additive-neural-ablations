"""A single internal branch. All outputs pass through the original LatentAdditive decoder."""
import torch
from torch import nn


class InsideAdditive(nn.Module):
    def __init__(self, main, ctrl_means, context, seed):
        super().__init__()
        self.main = main
        self.kind = context.kind
        self.partner, self.own = context.partner, context.own
        self.enabled = True
        self.displace = False
        self.fixed_gate = False
        self.nb = len(ctrl_means)
        device = next(main.parameters()).device
        assert next(main.parameters()).dtype == torch.float32
        def fixed(name, x):
            self.register_buffer(name, torch.as_tensor(x,dtype=torch.float32,device=device),persistent=False)
        fixed("mean",ctrl_means)
        fixed("evidence",context.features)
        fixed("hot",torch.eye(self.nb))
        fixed("labels",torch.cat((torch.zeros(1,3),torch.eye(3)),0))
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(int(seed)+8951)
            self.projection=nn.Linear(32,32,bias=False)
            nn.init.zeros_(self.projection.weight)
            if self.kind=='PathGate':
                self.router=nn.Sequential(nn.Linear(96,16),nn.Tanh(),nn.Linear(16,1,bias=False))
        self.to(device)
        self.eval()

    def branch(self):
        # Shared encoder for training-only reference vectors at the matched control mean.
        ctx=self.evidence
        nb,k,n,_=ctx.shape
        ctrl=self.mean[:,None,None,:].expand_as(ctx)
        bc=self.hot[:,None,None,:].expand(nb,k,n,nb)
        def latent(value):
            return self.main.gene_encoder(torch.cat((value,bc),3).reshape(-1,2000+nb)).reshape(nb,k,n,32)
        phi=latent(ctrl+ctx)-latent(ctrl)
        terms=self.main.pert_encoder(self.labels)
        own=terms[1:]-terms[:1]
        scale=(own.square().mean(-1,keepdim=True)+1.e-6).sqrt()
        if self.kind in ('PathGate','EqualGate'):
            if self.kind=='PathGate' and not self.fixed_gate:
                key=own[None,:,None,:].expand_as(phi)
                logits=self.router(torch.cat((phi,key,(phi-key).abs()),-1))
                alpha=torch.softmax(logits,dim=2)
                evidence=(alpha*phi).sum(2)
            else:
                evidence=phi.mean(2)
        else:
            evidence=phi[:,:,0]
        partners=(own.sum(0,keepdim=True)-own)*.5
        contrast=(evidence+self.partner*partners-self.own*own)/scale
        if self.displace:
            # Post-fit mechanism check only. Switch branch identity while retaining the requested label in the base.
            contrast=contrast.roll(1,dims=1)
        return self.projection(contrast)

    def forward(self, control_input, perturbation, covariates, observed_perturbed_input=None):
        # Original encoders; branch may adjust only the three singleton queries.
        bc=covariates['batch']
        z=self.main.gene_encoder(torch.cat([control_input,bc],1))
        u=self.main.pert_encoder(perturbation)
        if self.enabled:
            single=(perturbation.sum(1,keepdim=True)==1).to(u.dtype)
            index=bc.argmax(1)*3+perturbation.argmax(1)
            change=self.branch().reshape(-1,32).index_select(0,index)
            u=u+single*change
        return self.main.decoder(torch.cat([z+u,bc],1),library_size=None)
