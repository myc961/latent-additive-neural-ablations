"""Training-only context. No hidden target single, validation expression or test values."""
import hashlib
from dataclasses import dataclass
import numpy as np

SUPPORT=('ByBatch', 'Precision', 'Always', 'Support', 'Half')
BLOCK=('Decile', 'Flat', 'Permute', 'Random', 'Individual', 'LeaveOne')
CONTRAST=('Null0', 'NullFix', 'NullPath', 'NullFlip', 'Flip', 'Tie', 'Swap')
GATE=('PathGate','EqualGate')


def derive(unit, hid, mu, counts, variance, controls):
    """Recreate 15 December training statistics from a single fold, independently."""
    a = int(hid)
    b, c = sorted({1, 2, 4} - {a})
    nb = len(mu)
    ids = [b, c, a|b, a|c, b|c]
    assert counts[:, a].sum() == 0 and counts[:, ids].min() >= 2
    # variance has denominator n; the sampling variance of the mean uses n-1.
    noise = variance[:, ids] / (counts[:, ids, None] - 1)
    assert np.isfinite(noise).all() and noise.min() >= 0
    B, C, AB, AC, BC = mu[:, ids].transpose(1, 0, 2)
    delta = ((AB+AC)*.5-BC).mean(0)
    u = (AC-BC+(B-C)*.5).mean(0)
    v = (AB-BC-(B-C)*.5).mean(0)
    assert np.max(abs(.5*(u+v)-delta)) < 1e-11
    tr = noise.sum(axis=(0,2))/(nb*nb)
    common = tr[4]-.25*(tr[0]+tr[1])
    dot, denom = u@v, u@u + v@v
    def coefficient(adj):
        return float(np.clip(2*(dot-adj)/denom,0,1)) if denom else 0.
    X, Y = AB-AC, B-C
    alt = (X**2 + Y**2).sum()
    coef={'fix':coefficient(common), 'path':coefficient(0.),
          'swap':float(np.clip(1.-((Y-X)**2).sum()/alt,0,1)) if alt else 0.}
    # For exposure-level uncertainty use measured training cells, as in the original study.
    by_gene = np.zeros((8,2000))
    for i in range(nb):
        for j in ids:
            block = controls(i,j)
            assert len(block)==counts[i,j] and np.isfinite(block).all()
            assert np.max(abs(block.mean(0,dtype='f8')-mu[i,j]))<1e-9
            p=np.full(len(block),1/len(block))
            by_gene[j] += np.var(block.astype('f8'),axis=0,ddof=1)*(p@p)/nb**2
    sigma = by_gene.sum(1)
    y = (mu[:,[b,c]]-mu[:,0:1]).mean(0)
    signal = np.var(y,axis=0,ddof=1)-by_gene[[b,c]].mean(0)
    sig = max(float(signal.sum()),0.)
    alpha = (sig+sigma[c])/(2*sig+sigma[b]+sigma[c])
    vp = by_gene[b|c]+.25*(by_gene[a|b]+by_gene[a|c])
    def strength(t,var):
        den = var+1.5*np.maximum(t,0)
        return np.divide(var,den,out=np.zeros_like(var),where=den>0)
    ctrl = mu[:,0].mean(0)
    rank = np.argsort(ctrl,kind='stable')
    key = int.from_bytes(hashlib.sha256(('block-v1-'+unit).encode()).digest()[:8],'big')
    rng = np.random.default_rng(key)
    permutation = rng.permutation(2000)
    randgroups = rng.permutation(2000)
    def pooled(indices, leave=False):
        groups=indices.reshape(10,200)
        def agg(t):
            w=t[groups];total=w.sum(1,keepdims=True)
            return total-w if leave else total
        res=np.empty(2000)
        res[groups]=strength(agg(signal),agg(vp))
        return res
    decile=pooled(rank)
    levels=np.stack([decile,np.full(2000,decile.mean()),decile[permutation],
                     pooled(randgroups),strength(signal,vp),pooled(rank,True)])
    return dict(order=[a,b,c],eta=float(strength(signal.sum(),vp.sum())), levels=levels,
                HP=alpha*y[0]+(1-alpha)*y[1],H=y.mean(0),HB=(mu[:,[b,c]]-mu[:,0:1]).mean(1),
                weights=sigma,alpha=alpha,delta=delta,**coef)


@dataclass
class Context:
    kind: str
    features: np.ndarray
    partner: float
    own: float

    def key(self):
        h=hashlib.sha256(repr((self.kind,self.partner,self.own)).encode())
        h.update(np.ascontiguousarray(self.features+0.,dtype='f4').tobytes())
        return h.hexdigest()


def cues(mu, hid, stats, name):
    """Build contexts for all three singleton queries. Order follows [1, 2, 4], not hidden-first."""
    assert name in SUPPORT+BLOCK+CONTRAST+GATE
    a,b,c=stats['order']
    assert a==hid
    nb=len(mu)
    arr=[]
    for j in [1,2,4]:
        # Visible partners only. No lookup of the requested singleton, even when it was measured.
        partners=[k for k in (b,c) if k!=j]
        pair=7^j
        if name in GATE:
            paths=[]
            for k in partners:
                other=pair^k
                assert other in (1,2,4) and len({j,k,other})==3
                y=mu[:,k]-mu[:,0]
                paths.append(np.stack([y,mu[:,j|k]-mu[:,k],mu[:,7]-mu[:,pair],
                                       y+mu[:,j|other]-mu[:,pair]],axis=1))
            # Each visible partner contributes equally to each of four paths.
            f=np.mean(paths,axis=0)
            kind=name;partner=0.;own=1.
        elif name in SUPPORT+BLOCK:
            H=(mu[:,partners]-mu[:,0:1]).mean(1)
            if name!='ByBatch':
                value=stats['HP'] if name=='Precision' and j==a else H.mean(0)
                H=np.broadcast_to(value,(nb,2000))
            eta=stats['levels'][BLOCK.index(name)] if name in BLOCK else {'Half':.5,'Always':1.}.get(name,stats['eta'])
            f=(H*eta)[:,None,:]
            kind='reference';partner=0.;own=float(np.mean(eta))
        else:
            k,l=sorted({1,2,4}-{j})
            d=((mu[:,j|k]+mu[:,j|l])*.5-mu[:,pair]).mean(0)
            if j==a:assert np.max(abs(d-stats['delta']))<1e-12
            w={'Null0':0.,'NullPath':stats['path'],'NullFix':stats['fix'],'NullFlip':stats['fix'],
               'Flip':stats['fix'],'Swap':stats['swap'],'Tie':0.}[name]
            sign=-1. if name in ('NullFlip','Flip') else 1.
            f=np.broadcast_to((sign*w*d)[None,None,:],(nb,1,2000))
            kind='relative';partner=float(w) if name.startswith('Null') else 1.;own=1.
        arr.append(f)
    features=np.stack(arr,axis=1).astype('f4')
    assert np.isfinite(features).all()
    assert features.shape==(nb,3,4 if name in GATE else 1,2000)
    return Context(kind,features,partner,own)
