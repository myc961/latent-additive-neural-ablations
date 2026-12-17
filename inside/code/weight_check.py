"""Read-only audit. Compare the selected original parameters to their exact seeded initial tensors."""
from pathlib import Path
from functools import lru_cache
import hashlib,json,argparse
import torch,numpy as np
from path_check import factory,hashes
if not __debug__:raise RuntimeError('Keep assertions enabled.')
SUB=('gene_encoder','pert_encoder','decoder')
@lru_cache(None)
def initial(base,seed):
    # Rebuild the original network before the internal branch is constructed.
    # Use CPU only. The tensor order agrees with first_epoch_study.ident().
    torch.manual_seed(int(seed))
    np.random.seed(int(seed))
    net=base(7)
    digest=hashlib.sha256()
    start={}
    for name,t in net.named_parameters():
        assert name.split('.')[0]in SUB and t.requires_grad
        a=t.detach().cpu().numpy().copy()
        digest.update(a.tobytes());start[name]=a
    assert sum(x.size for x in start.values())==627984
    return start,digest.hexdigest()
def audit(base,seed,run):
    start,fp=initial(base,int(seed))
    receipt=run/'receipt.json';meta=json.loads(receipt.read_text(encoding='utf-8-sig'))
    assert fp==meta['first_weight']
    weights=run/'best.pt'
    identity=hashes(weights)
    assert identity==meta['files']['best.pt']
    direct=torch.load(weights,map_location='cpu',weights_only=True)
    record=dict(weights=identity,initial=fp,selected=int(meta['selected']))
    for mod in SUB:
        tensors=0;updated=0;size=0;count=0;maximum=0.
        for name,a in start.items():
            if name.split('.')[0]!=mod:continue
            y=direct['net.main.'+name].numpy()
            assert y.shape==a.shape and y.dtype==a.dtype and np.isfinite(y).all()
            n=int(np.count_nonzero(y!=a))
            tensors+=1;updated+=int(n>0);size+=a.size;count+=n
            maximum=max(maximum,float(np.abs(y-a).max()))
        assert tensors>0 and 0<=updated<=tensors and 0<=count<=size
        for label,k in [('tensors',tensors),('changed_tensors',updated),('parameters',size),('changed_parameters',count),('max_absolute_change',maximum)]:
            record[mod+'_'+label]=k
    return record
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--upstream',type=Path,required=True)
    ap.add_argument('--run',type=Path,required=True)
    a=ap.parse_args()
    torch.set_num_threads(1)
    rc=json.loads((a.run/'receipt.json').read_text(encoding='utf-8-sig'))
    assert rc['phase']=='joint'and rc['arm']!='Base'
    print(json.dumps(audit(factory(a.upstream),rc['seed'],a.run),indent=2))
if __name__=='__main__':main()
