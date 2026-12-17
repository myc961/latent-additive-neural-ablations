"""Verify compact frozen weight-change records against the path checks, selected epochs and predictions."""
from collections import defaultdict
import re,math
from aggregate import PRIMARY,load
PARTS={'gene_encoder':294176,'pert_encoder':37664,'decoder':296144}
def update_report(data,sections):
    out=[];seeds={}
    for section in sections:
        probes={r['receipt']:r for r in load(data/(section+'-path.csv.gz'))}
        rounds={r['trace']:int(r['selected'])for r in load(data/section/'cases.csv.gz')if r['view']=='active'and r['name']!='Base'}
        src=load(data/(section+'-movement.csv.gz'))
        assert len(probes)==len(src)==len(rounds)
        groups=defaultdict(list)
        for row in src:
            tag=row['receipt'];old=probes.pop(tag)
            assert row['section']==section and all(old[k]==row[k]for k in ('section','mode','unit','arm','seed','draw','weights'))
            assert 0<int(row['selected'])==rounds[tag[:24]]
            assert re.fullmatch('[a-f0-9]{64}',row['initial'])
            assert seeds.setdefault(row['seed'],row['initial'])==row['initial']
            for mod,size in PARTS.items():
                def i(k):return int(row[mod+'_'+k])
                assert i('parameters')==size and i('tensors')==8
                assert 0<=i('changed_tensors')<=i('tensors') and 0<=i('changed_parameters')<=size
                largest=float(row[mod+'_max_absolute_change'])
                assert 0<=largest<math.inf
                assert (largest>0)==(i('changed_tensors')>0)==(i('changed_parameters')>0)
            groups[row['mode']].append(row)
        assert not probes
        for mode,items in sorted(groups.items()):
            z=dict(section=section,mode=mode,selected=len(items))
            for mod in PARTS:
                z[mod+'_all_tensors']=sum(int(k[mod+'_changed_tensors'])==8 for k in items)
                z[mod+'_min_changed']=min(int(k[mod+'_changed_parameters'])for k in items)
            out.append(z)
    assert len(set(seeds.values()))==len(seeds)
    return out
def micro_report(data):
    records=load(data/'main/cases.csv.gz')
    init={(r['unit'],r['seed']):r for r in records if r['phase']=='history'and r['name']=='Base'and r['view']=='active'}
    assert len(init)==72
    groups=defaultdict(dict)
    for r in records:
        if r['phase'] not in ('primary','legacy')or r['name']not in PRIMARY:continue
        g=groups[r['phase'],r['name'],r['view']]
        k=r['unit'],r['seed']
        assert k not in g
        g[k]=r
    out=[]
    for phase in ('primary','legacy'):
        for arm in PRIMARY:
            if (phase,arm,'active')not in groups:continue
            active=groups[phase,arm,'active'];disabled=groups[phase,arm,'disabled']
            assert set(init)==set(active)==set(disabled)
            zero=set();delta=set()
            for k,x in active.items():
                y=disabled[k]
                assert x['trace']==y['trace']and x['selected']==y['selected']and x['truth']==y['truth']==init[k]['truth']
                if int(x['selected'])==0:
                    zero.add(k)
                    assert x['prediction']==y['prediction']==init[k]['prediction']
                if x['prediction']!=y['prediction']:delta.add(k)
            out.append(dict(phase=phase,arm=arm,total=len(init),zero_step=len(zero),selected_after_updates=len(init)-len(zero),
                changed_by_branch=len(delta),selected_after_but_identical=len(init)-len(zero)-len(delta)))
    assert len(out)==38
    return out
