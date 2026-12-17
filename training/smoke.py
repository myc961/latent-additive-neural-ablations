"""CPU checks on the full combinatorial design. No expression measurements or performance estimates."""
from itertools import combinations
import numpy as np
import torch
from branches import RoleAdapter, LegacyFMB, VectorFMB, weights, remap, PERMS

def check():
    torch.manual_seed(174)
    torch.set_num_threads(1)
    eye = np.eye(24,dtype=np.float32)
    dose = np.stack([np.sum(eye[list(s)],axis=0) for n in range(4) for s in combinations(range(24),n)])
    x = torch.from_numpy(dose)
    indices = torch.arange(len(x))
    branch = RoleAdapter(dose)
    full = branch(indices)
    assert full.shape == (len(dose),32)
    assert (full[0]==0).all()
    assert sum(p.numel() for p in branch.parameters())==1760
    slots = np.arange(len(x))
    z = dict(c=np.r_[slots,slots],dose=dose)
    tr = np.r_[slots,slots]
    for key in ("Member","Fixed","Count"):
        alpha, center = weights(z,tr,key)
        np.testing.assert_allclose(center, 1/21)
        branch.alpha = torch.from_numpy(alpha)
        np.testing.assert_allclose(alpha[:25], 1)
        torch.testing.assert_close(branch(indices)[:25],full[:25])
        torch.testing.assert_close(branch(indices)[25:], (full[25:]/21 + (x[25:]@full[1:25])*(20/21))
                                   if key!="Member" else x[25:]@full[1:25])
    for seed in PERMS.values():
        ids = remap(z,tr,seed)
        np.testing.assert_array_equal(ids[:25],slots[:25])
        np.testing.assert_array_equal(np.sort(ids),slots)
    for branch,n in ((LegacyFMB(dose),20096),(VectorFMB(dose,64),3456),(VectorFMB(dose,411),20112)):
        assert sum(p.numel() for p in branch.parameters())==n
        out=branch(indices)
        assert out.shape == (len(x),32) and torch.isfinite(out).all()
        assert torch.count_nonzero(out[:25])==0
        if isinstance(branch,VectorFMB):
            i,j=torch.triu_indices(24,24,offset=1)
            ref=branch.read((x[:,i]*x[:,j]) @ (branch.E[i]*branch.E[j]))
            torch.testing.assert_close(out,ref)
        out.square().sum().backward()
        assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in branch.parameters())
    print("Checked dimensions, trainable counts, zero interactions, count weights, permutations and gradients.")

if __name__ == "__main__":
    check()
