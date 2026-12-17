"""No fitting. Check that the only returned tensor is the original decoder output.

Evaluate all eight control/label codes, without any observed test labels, on a
fixed training control per capture batch. This structural probe is not a score.
"""
from pathlib import Path
import argparse, hashlib, json
import torch
import numpy as np
from portable import Fold, Network, factory
from cellwise import aligned
if not __debug__:raise RuntimeError('Assertions required')
def hashes(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()
def run(base,fold,arm,seed,weights):
    torch.manual_seed(int(seed))
    net=Network(base,fold,arm,seed).eval()
    net.load_state_dict(torch.load(weights,map_location='cpu',weights_only=True),strict=True)
    main=net.original(); branch=net.net
    assert main is branch.main and arm!='Base'
    raw,ids=aligned(fold.z)
    # One actual training control cell per batch. The perturbation codes are query arguments only.
    bx=np.array([p[0]for p in ids],dtype=int)
    assert np.array_equal(raw[0][2][bx],np.arange(7)) and not raw[0][1][bx].any()
    x=torch.from_numpy(raw[0][0][bx]).repeat_interleave(8,0)
    labels=torch.tensor((np.arange(8)[:,None]&[1,2,4])!=0,dtype=x.dtype).repeat(7,1)
    batches=torch.eye(7,dtype=x.dtype).repeat_interleave(8,0)
    singleton=labels.sum(1)==1
    assert singleton.sum().item()==21 and len(x)==56
    events={k:[]for k in ('g','p','proj','dec')}
    def watch(n):
        def hook(m,args,y):events[n].append((args[0],y))
        return hook
    handles=[op.register_forward_hook(watch(n))for n,op in (
        ('g',main.gene_encoder),('p',main.pert_encoder),('proj',branch.projection),('dec',main.decoder))]
    try:
        output=net(x,labels,batches)
    finally:
        for hook in handles:hook.remove()
    assert len(events['dec'])==len(events['proj'])==1
    gx,g=events['g'][0];px,p=events['p'][0]
    entry,final=events['dec'][0];addition=events['proj'][0][1]
    assert output is final and output.shape==(56,2000)
    assert torch.equal(gx,torch.cat([x,batches],1)) and torch.equal(px,labels)
    assert p.shape==g.shape==(56,32) and addition.shape==(7,3,32)
    b=batches.argmax(1);j=labels.argmax(1)
    expected=torch.cat([g+(p+singleton[:,None]*addition[b,j]),batches],1)
    assert torch.equal(entry,expected)
    # Reverse-mode derivatives of a diagnostic scalar, without an optimizer, in evaluation mode.
    av=output[singleton].square().mean()
    grads=torch.autograd.grad(av,(g,p,addition))
    gn,pn,an=[float(q.norm())for q in grads]
    assert min(gn,pn,an)>0 and all(torch.isfinite(q).all()for q in grads)
    with torch.no_grad():
        branch.enabled=False
        disabled=net(x,labels,batches)
        original=main(x,labels,{'batch':batches})
        branch.enabled=True
        assert torch.equal(disabled,original)
        assert torch.equal(output[~singleton],original[~singleton])
        def intercept(m,args,y):return torch.zeros_like(y)
        guard=main.decoder.register_forward_hook(intercept)
        try:blank=net(x,labels,batches)
        finally:guard.remove()
        assert torch.count_nonzero(blank)==0 and torch.equal(output,net(x,labels,batches))
        return dict(weights=hashes(weights),decoder_calls=len(events['dec']),decoder_is_return=1,
              original_parameters=sum(q.numel()for q in main.parameters()),
              added_parameters=sum(q.numel()for q in net.parameters())-sum(q.numel()for q in main.parameters()),
              input_max=float((expected-entry).abs().max()),decoder_zero_max=float(blank.abs().max()),
              disabled_max=float((disabled-original).abs().max()),
              nonsingle_max=float((output[~singleton]-original[~singleton]).abs().max()),
              singleton_max=float((output[singleton]-original[singleton]).abs().max()),
              control_latent_grad=gn,perturbation_latent_grad=pn,correction_grad=an)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('upstream','input','run'):parser.add_argument('--'+k,type=Path,required=True)
    a=parser.parse_args();torch.set_num_threads(1)
    rc=json.loads((a.run/'receipt.json').read_text(encoding='utf-8-sig'))
    assert rc['phase']=='joint'and rc['arm']!='Base'
    fp=a.run/'best.pt';assert hashes(fp)==rc['files']['best.pt']
    ff=Fold(a.input,rc['unit'],rc['mode'],int(rc['draw']))
    print(json.dumps(run(factory(a.upstream),ff,rc['arm'],rc['seed'],fp),indent=2))
if __name__=='__main__':main()
