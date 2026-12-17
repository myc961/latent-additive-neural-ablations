"""Original auxiliary objectives, unchanged. Projected features are defined separately."""
import torch
import numpy as np
from features import SUPPORT,BLOCK,CONTRAST
ARMS=('G80-NoTeacher','G400-NoTeacher')+SUPPORT+BLOCK+CONTRAST

class Legacy:
    """Original objectives only, for the secondary matched contrast with a module."""
    def __init__(self, fold, initial):
        self.fold=fold
        self.index=fold.idx
        def tensor(x):return torch.tensor(x,dtype=torch.float64,device='cuda')
        self.settings={}
        old=initial.index_select(1,self.index)
        neutral=-(.5*(old[:,1]+old[:,2])).mean(0)
        stats=fold.stats
        delta=tensor(stats['delta'])
        for arm in ARMS[2:]:
            if arm in SUPPORT+BLOCK:
                dest={'ByBatch':stats['HB'],'Precision':stats['HP']}.get(arm,stats['H'])
                w=stats['levels'][BLOCK.index(arm)] if arm in BLOCK else {'Half':.5,'Always':1.}.get(arm,stats['eta'])
                slot=('batch' if arm=='ByBatch' else 'single',tensor(dest),tensor(w))
            else:
                assert arm in CONTRAST
                w={'Null0':0.,'NullFix':stats['fix'],'NullFlip':stats['fix'],'NullPath':stats['path'],
                   'Tie':0.,'Flip':stats['fix'],'Swap':stats['swap']}[arm]
                sign=-1 if arm in ('NullFlip','Flip') else 1
                q=(1.-w)*neutral+w*(sign*delta) if arm.startswith('Null') else (sign*w)*delta
                slot=('contrast',q.detach(),None)
            self.settings[arm]=slot
        for group in fold.compressed.values():
            v=self.settings[group[0]]
            for arm in group[1:]:
                k,d,w=self.settings[arm]
                assert k==v[0] and torch.equal(d,v[1]) and ((w is None and v[2] is None) or torch.equal(w,v[2]))
    def __call__(self, eff, arm):
        sc=eff.index_select(1,self.index)
        key,ref,w=self.settings[arm]
        if key=='contrast':
            pred=(sc[:,0]-.5*(sc[:,1]+sc[:,2])).mean(0)
            return (pred-ref).square().mean()*(1/1.5)
        pred=sc[:,0] if key=='batch' else sc[:,0].mean(0)
        if arm in BLOCK:return (w*(pred-ref).square()).mean()
        return (pred-ref).square().mean()*w
