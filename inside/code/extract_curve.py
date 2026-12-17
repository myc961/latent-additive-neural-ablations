"""Export a matched curve from raw per-step records. Supports comparator overlays."""
from aggregate import load,export
from collections import defaultdict
from pathlib import Path
import argparse,csv,math,json,lzma,gzip
D=Path(__file__).resolve().parents[1]/'data'
def get_old(root,tag):
    info,=[a for a in load(root/'trace-index.csv.gz') if a['trace']==tag]
    archive=root/info['file'];assert archive.resolve().is_relative_to(root.resolve())
    with lzma.open(archive,'rt',encoding='utf8') as f:row=json.load(f)[tag]
    return [dict(step=row['first']+j,train=train,val=val,objective=row['objective'][j] if row['objective'] else train)
            for j,(train,val) in enumerate(zip(row['train'],row['val']))]
def new_rows(root,tag):
    with gzip.open(root/'traces.csv.gz','rt',encoding='utf-8-sig',newline='')as f:
        return [a for a in csv.DictReader(f) if a['trace']==tag]
def find(cases,mode,unit,seed,draw,phase,arm,view):
    items=[r for r in cases if (r['mode'],r['unit'],r['seed'],r['draw'],r['phase'],r['name'],r['view'])==
           (mode,unit,str(seed),str(draw),phase,arm,view)]
    if len(items)!=1:raise ValueError('No unique run. Check mode, draw, unit, seed, phase and arm. See inside/data.')
    return items[0]
def choose(data,mode,unit,seed,draw,phase,arm):
    source='retained' if phase=='retained' else mode
    if phase=='joint' and mode in ('head','back'):
        source='thinpath'if arm in ('PathGate','EqualGate')else 'thinfirst'
    if phase=='joint' and mode=='main' and seed in (51735,44345,37769):source='confirm'
    if phase=='joint' and mode=='main' and seed in (42,314,2718):mode=source='first'
    if mode=='first' and seed in (51735,44345,37769):source='confirm';mode='main'
    d=data/source
    cases=load(d/'cases.csv.gz')
    def one(stage,name,v='active'):
        return find(cases,mode,unit,seed,draw,stage,name,v)
    if phase=='retained':pairs=[one(phase,arm,'selected'),one(phase,arm,'old')]
    elif phase=='primary':pairs=[one(phase,arm),one('control','Off'+one(phase,arm)['cap'])]
    elif phase=='legacy':pairs=[one(phase,arm),one('history',arm)]
    elif phase=='joint':pairs=[one('control' if arm=='EqualGate' else phase,arm),one('history','Base')]
    elif phase=='label' and arm!='Base':pairs=[one(phase,arm),one('label','Base')]
    else:pairs=[one(phase,arm)]
    out=[]
    for j,r in enumerate(pairs):
        tag=r['trace']
        if len(tag)==20:
            raw=get_old(data.parents[1]/'data',tag)
        else:
            raw=new_rows(d,tag)
        cap=int(r.get('last')or r['cap'])
        assert raw
        chosen=[a for a in raw if int(a['step'])<=cap]
        assert int(chosen[-1]['step'])==cap
        best=int(r['selected'])
        assert best in {int(a['step']) for a in chosen}
        for row in chosen:
            info={k:r[k]for k in ('mode','unit','seed','draw','phase','name','view','trace')}
            out.append(dict(group=('matched'if j else 'method'),**info,step=row['step'],selected=int(int(row['step'])==best),
                         train=row['train'],validation=row['val'],objective=row.get('objective') or row['train'],
                         penalty=row.get('penalty','')))
    return out
def plot(x,dest):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    groups=defaultdict(list)
    for r in x:groups[r['group']].append(r)
    n=len(groups);fig,ax=plt.subplots(1,n,figsize=(6.5*n,4.3),squeeze=False,layout='constrained')
    for axis,(key,lst)in zip(ax[0],groups.items()):
        a=lst[0];best,=[r for r in lst if r['selected']]
        for col,label,c in [('train','Reconstruction','#146e82'),('validation','Validation','#af4516')]:
            axis.plot([int(r['step'])for r in lst],[float(r[col]) for r in lst],label=label,lw=1.6,color=c)
            axis.scatter(int(best['step']),float(best[col]),s=36,zorder=3,ec='white',fc=c)
        axis.axvline(int(best['step']),ls=':',lw=1,color='#556071')
        axis.set_title(f"{a['name']}   /   {a['phase']}   /   {key}  ·  selected {best['step']}",fontsize=11,loc='left')
        axis.set_xlabel('Epoch'if int(a['step'])==1 else 'Step')
        axis.set_ylabel('Recorded loss')
        axis.grid(axis='y',alpha=.17);axis.legend(frameon=False)
        for sp in ('top','right'):axis.spines[sp].set_visible(False)
    fig.suptitle(f"{x[0]['unit']}    /    {x[0]['mode']}    /    seed {x[0]['seed']}    /    draw {x[0]['draw']}",fontsize=11)
    fig.savefig(dest,dpi=165);plt.close(fig)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mode',choices=('main','head','back','first'),default='main')
    ap.add_argument('--unit',default='zero__panel1__GSE90063_Stat3')
    ap.add_argument('--phase',choices=('primary','legacy','joint','retained','history','label','control'),default='legacy')
    ap.add_argument('--arm',default='ByBatch')
    ap.add_argument('--seed',type=int,default=42);ap.add_argument('--draw',type=int,default=0)
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--plot',action='store_true')
    a=ap.parse_args()
    xx=choose(D,a.mode,a.unit,a.seed,a.draw,a.phase,a.arm)
    a.out.mkdir(exist_ok=True,parents=True)
    base='-'.join([a.mode,a.phase,xx[0]['name'],xx[0]['unit'],str(a.seed),str(a.draw)])
    export(a.out/(base+'.csv'),xx)
    if a.plot:plot(xx,a.out/(base+'.png'))
    print(len(xx),'steps exported for',base)
if __name__=='__main__':main()
