"""Rebuild the forward-path summary from the local, non-training probes."""
from collections import Counter
import math
from aggregate import load
def paths(data,section):
    probes=load(data/(section+'-path.csv.gz'))
    records=load(data/section/'cases.csv.gz')
    weights={};labels=set()
    for r in records:
        if r['view']!='active' or r['name']=='Base':continue
        assert weights.setdefault(r['trace'],r['checkpoint'])==r['checkpoint']
        labels.add((r['unit'],r['seed'],r['draw'],r['arm'],r['trace']))
    expected=dict(first=639,confirm=639,thinfirst=576,thinpath=288)[section]
    assert expected==len(probes)==len(weights)==len(labels)
    assert len({p['receipt']for p in probes})==len(probes)
    assert {(p['unit'],p['seed'],p['draw'],p['arm'],p['receipt'][:24])for p in probes}==labels
    replay={v['receipt']for v in load(data/(section+'-portable.csv.gz'))if v['arm']!='Base'}
    assert replay==set(p['receipt']for p in probes)
    for p in probes:
        assert p['section']==section
        assert weights[p['receipt'][:24]]==p['weights']
        assert int(p['decoder_calls'])==int(p['decoder_is_return'])==1
        assert int(p['original_parameters'])==627984
        assert int(p['added_parameters'])==(2592 if p['arm']=='PathGate'else 1024)
        assert all(float(p[k])==0 for k in ('input_max','decoder_zero_max','disabled_max','nonsingle_max'))
        assert all(0<float(p[k])<math.inf for k in ('control_latent_grad','perturbation_latent_grad','correction_grad'))
        assert 0<=float(p['singleton_max'])<math.inf
    return probes
def report(data,sections):
    out=[]
    for s in sections:
        rows=paths(data,s)
        for mode in sorted(set(x['mode']for x in rows)):
            keep=[r for r in rows if r['mode']==mode]
            def worst(k):return max(float(v[k])for v in keep)
            out.append(dict(section=s,mode=mode,checkpoints=len(keep),decoder_return=sum(int(v['decoder_is_return'])for v in keep),
                        maximum_latent_error=worst('input_max'),maximum_when_decoder_zero=worst('decoder_zero_max'),
                        maximum_off_error=worst('disabled_max'),maximum_control_or_nonsingle_error=worst('nonsingle_max'),
                        any_single_effect=sum(float(v['singleton_max'])>0 for v in keep)))
    return out
