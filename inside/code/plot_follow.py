"""Visual comparison of prespecified seed groups and paired reductions in cell coverage."""
from pathlib import Path
import argparse,math
from plot_examples import style,NAVY,RULE,BG,GRAY,TRAIN,TEAL,VAL,Line2D,plt,np,load
from matplotlib.ticker import MaxNLocator,FormatStrFormatter
from matplotlib.patches import Rectangle
def label(fig,x,y,t,size=11,color=NAVY,bold=False,**kwargs):
    fig.text(x,y,t,fontsize=size,va='center',fontweight='bold'if bold else'normal',color=color,**kwargs)
def save(fig,path):
    path.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(path.with_suffix('.png'),dpi=161)
    fig.savefig(path.with_suffix('.pdf'),metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)
def number(x,d=5):return ('{:+.'+str(d)+'f}').format(x).replace('-','−')
def limits(values):
    lows=min(min(values),0);highs=max(max(values),0);padding=max((highs-lows)*.075,1.e-5)
    return lows-padding,highs+padding
def scaffold(ax,labels,xs):
    ax.set_ylim(len(labels)-.45,-.55);ax.set_xlim(*limits(xs))
    ax.set_axisbelow(True);ax.grid(axis='x',color='#dce5e9',lw=.8)
    ax.axvline(0,color='#536d7c',lw=1.05,zorder=1)
    ax.set_yticks(np.arange(len(labels)),labels)
    ax.tick_params(axis='y',colors=NAVY,labelsize=11.5,length=0,pad=14)
    ax.spines['left'].set_visible(False)
    for k in range(len(labels)):
        if not k%2:ax.axhspan(k-.5,k+.5,color=BG,zorder=-4)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
    ax.xaxis.set_major_formatter(FormatStrFormatter('%.3f'))
def linefig(fig,y):
    fig.add_artist(Line2D([.032,.969],[y,y],transform=fig.transFigure,color=RULE,lw=1.1))
def seed_groups(root,out):
    style()
    initial={v['name']:float(v['delta_base']) for v in load(root/'first/summary.csv')}
    after={v['name']:float(v['delta_base']) for v in load(root/'confirm/summary.csv')}
    keys=[v for v in load(root/'confirm/combined.csv')if v['name'] not in ('Base','EqualGate')]
    assert len(keys)==19
    ns=[r['name'] for r in keys]
    means=[float(r['delta_base'])for r in keys]
    pairs=[(initial[k],after[k])for k in ns]
    assert all(abs(.5*(a+b)-m)<1.e-12 for (a,b),m in zip(pairs,means))
    fig=plt.figure(figsize=(11.6,10.8))
    label(fig,.033,.957,'Does the gain hold across training seeds?',22,NAVY,True)
    label(fig,.034,.911,'GSE90063    /    zero-shot    /    modules trained from epoch 1    /    12 matched recovery directions',12,GRAY)
    linefig(fig,.883)
    ax=fig.add_axes([.176,.148,.554,.641])
    scaffold(ax,ns,[x for pair in pairs for x in pair])
    ax.set_xlabel('Change in ATE-Pearson vs. matched LatentAdditive',fontsize=11.5,labelpad=10)
    tx=fig.add_axes([.746,.148,.226,.641]);tx.set_xlim(0,1);tx.set_ylim(ax.get_ylim());tx.axis('off')
    for j,((a,b),m)in enumerate(zip(pairs,means)):
        ax.plot([a,b],[j-.11,j+.11],color='#9db2bd',lw=1.3,zorder=2)
        ax.scatter([a],[j-.11],s=50,edgecolor=TRAIN,facecolor='white',linewidth=1.7,zorder=5)
        ax.scatter([b],[j+.11],s=42,marker='D',color=VAL,zorder=6)
        ax.scatter([m],[j],s=22,marker='o',edgecolor='white',facecolor=NAVY,lw=.65,zorder=8)
        if not j%2:tx.axhspan(j-.5,j+.5,color=BG,zorder=0)
        tx.text(.24,j,number(m),ha='center',va='center',weight='bold',fontsize=10.9,color=TEAL if m>0 else VAL)
        tx.text(.63,j,keys[j]['seed_up']+'/6',ha='center',va='center',fontsize=10.7,color=NAVY)
        tx.text(.88,j,keys[j]['direction_up']+'/12',ha='center',va='center',fontsize=10.7,color=NAVY)
    for x,l in zip([.24,.63,.88],['Mean','Seeds','Dirs.']):label(fig,.746+.226*x,.814,l,10.7,GRAY,True,ha='center')
    handles=[Line2D([],[],marker=kind,color=color,markerfacecolor=face,markersize=7,ls='none',label=title)
        for kind,color,face,title in [('o',TRAIN,'white','Initial 3'),('D',VAL,VAL,'Additional 3'),('o',NAVY,NAVY,'Combined 6')]]
    ax.legend(handles=handles,frameon=False,ncol=3,loc='center left',bbox_to_anchor=(-.038,1.082),fontsize=10.8,handletextpad=.2,columnspacing=1.4)
    linefig(fig,.067)
    label(fig,.034,.038,'Counts show positive paired differences. All training seeds reuse the same held-out cells.',10.7,GRAY)
    save(fig,out/'seed-check')
def amounts(root,out,parts):
    style()
    entries={}
    for mode in parts:
        for q in load(root/mode/'volume-groups.csv'):
            if q['reference']=='Base'and q['dimension']=='all':
                k=q['arm'];v=entries.setdefault(k,{})
                v['initial']=float(q['initial_ate_pearson']);v[q['side']]=float(q['reduced_ate_pearson'])
    labels=sorted(entries,key=lambda k:-entries[k]['initial'])
    assert all(set(a)=={'initial','head','back'}for a in entries.values())
    v=[entries[k]for k in labels];n=len(v)
    fig=plt.figure(figsize=(12,6.1))
    label(fig,.033,.935,'Fewer distinct training cells per combination',22,NAVY,True)
    label(fig,.034,.865,'GSE90063    /    zero-shot    /    each branch vs. its own matched baseline    /    same 3 training seeds',12,GRAY)
    linefig(fig,.822)
    ax=fig.add_axes([.155,.254,.484,.386])
    scaffold(ax,labels,[x for i in v for x in i.values()])
    ax.set_xlabel('Change in ATE-Pearson vs. matched LatentAdditive',fontsize=11.5,labelpad=9)
    columns=[('initial','Original',NAVY,'o'),('head','Reduced A',TEAL,'D'),('back','Reduced B',VAL,'s')]
    tx=fig.add_axes([.675,.254,.3,.386]);tx.set_xlim(0,1);tx.set_ylim(ax.get_ylim());tx.axis('off')
    for k,row in enumerate(v):
        if k%2==0:tx.axhspan(k-.5,k+.5,color=BG,zorder=0)
        for idx,(key,title,col,mark)in enumerate(columns):
            tx.text((idx+.5)/3,k,number(row[key]),ha='center',va='center',fontsize=10.8,color=col,weight='bold')
    for j,(key,title,col,mark)in enumerate(columns):
        ax.scatter([r[key]for r in v],np.arange(n)+(j-1)*.19,s=48,c=col,lw=.55,edgecolor='white',marker=mark,label=title,zorder=4)
        label(fig,.675+.1*(j+.5),.688,title,10.3,col,True,ha='center')
    ax.legend(frameon=False,ncol=3,loc='center left',bbox_to_anchor=(-.04,1.216),fontsize=10.7,handletextpad=.2,columnspacing=1.45)
    linefig(fig,.12)
    label(fig,.034,.075,'Only visible pair and triplet groups are subsampled. The two reductions may overlap. Test cells do not change.',10.6,GRAY)
    save(fig,out/'cell-counts')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    if (args.input/'confirm/combined.csv').is_file():seed_groups(args.input,args.out)
    parts=[m for m in ('thinfirst','thinpath')if (args.input/m/'volume-groups.csv').is_file()]
    if parts:amounts(args.input,args.out,parts)
