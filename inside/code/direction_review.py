"""Descriptive paired differences by run, including declines. Reuse all prespecified initial seeds."""
from aggregate import load,export,SHORT,MEASURES
from collections import defaultdict
from pathlib import Path
from statistics import fmean,median
import argparse,math
LABELS={'first':'Original count','head':'Reduced A','back':'Reduced B'}
def compare(rows,section):
    wanted={'first'}if section=='first'else {'head','back'}
    ix=defaultdict(dict)
    for x in rows:
        if x['view']!='active':continue
        k=(x['mode'],x['unit'],int(x['seed']),int(x['draw']))
        assert k[0] in wanted and k[2]in SHORT
        assert x['name']not in ix[k]
        ix[k][x['name']]=x
    pairs=[]
    for (method,unit,seed,draw),world in sorted(ix.items()):
        old=world['Base']
        for name,r in sorted(world.items()):
            if name=='Base': continue
            assert r['truth']==old['truth']and r['unit']==old['unit']
            desc=dict(setting=method,panel=r['panel'],target=r['target'],unit=unit,seed=seed,draw=draw,arm=name,truth=r['truth'],
                      original_trace=old['trace'],branch_trace=r['trace'],original_selected=int(old['selected']),branch_selected=int(r['selected']))
            for met in MEASURES:
                x=float(r[met]);z=float(old[met])
                desc[met+'_base']=z;desc[met+'_active']=x;desc[met+'_change']=x-z
            pairs.append(desc)
    return pairs
def build(src,parts):
    entries=[]
    for part in ('first',*parts):
        assert part in ('first','thinfirst','thinpath')
        entries.extend(compare(load(src/part/'cases.csv.gz'),part))
    seen=set();table=defaultdict(list)
    for a in entries:
        k=a['setting'],a['arm'],a['unit'],a['seed'],a['draw']
        assert k not in seen
        seen.add(k)
        table[k[:2]].append(a)
    reports=[]
    for (mode,name),rows in sorted(table.items()):
        assert len(rows)==(36 if mode=='first'else 72)
        for u in ['all',*sorted({r['unit']for r in rows})]:
            group=[r for r in rows if u=='all'or r['unit']==u]
            data=dict(setting=mode,arm=name,unit=u,n=len(group))
            for met in MEASURES:
                arr=[x[met+'_change']for x in group]
                data[met+'_delta']=fmean(arr)
                data[met+'_median']=median(arr)
                data[met+'_min']=min(arr);data[met+'_max']=max(arr)
                data[met+'_win']=sum((x<0 if met=='mae'else x>0)for x in arr)
                data[met+'_tie']=sum(x==0 for x in arr)
            reports.append(data)
    return entries,reports
def picture(rows,path):
    from plot_follow import style,plt,np,TEAL,VAL,GRAY,NAVY,BG,RULE,Line2D,Rectangle,label,save,linefig
    from matplotlib.ticker import FixedLocator, FormatStrFormatter
    style()
    ticks=[-.05,0,.05,.1,.15,.2];lo=-.072;hi=.215
    entries=[r for r in rows if r['arm']=='Flat']
    group=defaultdict(list)
    for q in entries:group[q['setting'],q['unit']].append(q)
    units=sorted({q['unit']for q in entries})
    assert len(units)==12 and len(entries)==180
    assert min(q['ate_pearson_change'] for q in entries)>lo and max(q['ate_pearson_change'] for q in entries)<hi
    fig=plt.figure(figsize=(13.9,8.5))
    label(fig,.029,.949,'Flat vs. LatentAdditive in each recovery direction',22,NAVY,True)
    label(fig,.030,.897,'GSE90063   /   zero-shot   /   three training seeds   /   two subsamples per seed in A and B',12,GRAY)
    linefig(fig,.863)
    labels=[]
    for u in units:
        item=group['first',u][0]
        labels.append('P'+str(item['panel'])+'   '+str(item['target']))
    for i,(side,title)in enumerate(LABELS.items()):
        l=.127+.294*i
        a=fig.add_axes([l,.196,.244,.545])
        a.set_xlim(lo,hi);a.set_ylim(11.55,-.55);a.set_yticks(range(12),labels if i==0 else ['']*12)
        a.tick_params(axis='y',length=0,pad=12,colors=NAVY,labelsize=11.6)
        a.tick_params(axis='x',colors=GRAY,labelsize=10)
        a.spines['left'].set_visible(False)
        a.xaxis.set_major_locator(FixedLocator(ticks));a.xaxis.set_major_formatter(FormatStrFormatter('%.2f'))
        for start in (0,6):a.axhspan(start-.5,start+2.5,color=BG,zorder=-5)
        for line in (2.5,5.5,8.5):a.axhline(line,color=RULE,lw=.9,zorder=0)
        for v in ticks:
            a.axvline(v,lw=1.35 if not v else .8,color=GRAY if not v else '#dce5ea',zorder=0)
        values=[]
        for j,u in enumerate(units):
            pts=sorted(group[side,u],key=lambda r:(r['draw'],r['seed']))
            z=[r['ate_pearson_change']for r in pts];values+=z
            mean=fmean(z)
            a.plot([min(z),max(z)],[j,j],color='#b8c8cf',zorder=1,lw=1.05)
            offsets=np.linspace(-.24,.24,len(z))
            for y,val in zip(offsets,z):
                a.scatter([val],[j+y],facecolor=TEAL if val>0 else VAL,edgecolor='white',s=35,lw=.55,zorder=2)
            a.scatter([mean],[j],s=55,marker='D',color=NAVY,edgecolor='white',lw=.95,zorder=4)
        label(fig,l+.122,.817,title,14,NAVY,True,ha='center')
        label(fig,l+.122,.774,str(sum(x>0 for x in values))+' / '+str(len(values))+' pairs improved',11.5,TEAL,True,ha='center')
    label(fig,.54,.131,'Change in ATE-Pearson from the matched original model',12,NAVY,ha='center')
    linefig(fig,.105)
    handles=[Line2D([],[],label=t,ls='none',marker=k,markerfacecolor=c,markeredgecolor='white',markersize=8)for t,k,c in
         [('Decrease','o',VAL),('Increase','o',TEAL),('Direction mean','D',NAVY)]]
    fig.legend(handles=handles,loc='center left',bbox_to_anchor=(.019,.055),frameon=False,ncol=3,handletextpad=.25,columnspacing=1.15,fontsize=11)
    label(fig,.974,.055,'P1–P4 mark triplets. Vertical offsets separate paired runs.',10.5,GRAY,ha='right')
    save(fig,path)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--blocks',nargs='+',choices=('thinfirst','thinpath'),default=['thinfirst','thinpath'])
    a=ap.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    raw,tab=build(a.input,a.blocks)
    export(a.out/'paired-runs.csv',raw);export(a.out/'paired-coverage.csv',tab)
    if 'thinfirst'in a.blocks:picture(raw,a.out/'directions')
    print('Pair counts',len(raw),len(tab))
if __name__=='__main__':main()
