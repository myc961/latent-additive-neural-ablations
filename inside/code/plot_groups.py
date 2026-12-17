"""Plot the two training protocols using the same three seeds. No data pooling across protocols."""
from pathlib import Path
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from aggregate import load,PRIMARY,SHORT,export

navy="#143748";teal="#006f64";red="#a74a24";gray="#455f70";fog="#eff5f6"
def rows(data):
    branch=[x for x in load(data/'first/summary.csv') if x['name']not in ('EqualGate','Base')]
    assert set(x['name']for x in branch)=={'PathGate',*PRIMARY[2:]}
    def sample(m,field,where):
        g={}
        for x in load(data/m/field):
            if x['block']=='seed' and where(x):g[x['name'],int(x['group'])]=float(x['delta'])
        return g
    js=sample('first','blocks.csv',lambda r:r['comparison']=='base')
    ms=sample('main3','blocks.csv.gz',lambda r:r['phase']=='primary'and r['comparison']=='off')
    a={x['name']:x for x in load(data/'main3/summary.csv') if x['phase']=='primary'}
    out=[]
    for b in branch:
        n=b['name'];name='PathGate80'if n=='PathGate'else n
        x=[js[n,s] for s in SHORT];y=[ms[name,s]for s in SHORT]
        assert abs(np.mean(x)-float(b['delta_base']))<1.e-12
        assert abs(np.mean(y)-float(a[name]['delta_off']))<1.e-12
        if n=='PathGate':assert all(ms['PathGate400',s]==ms['PathGate80',s] for s in SHORT)
        out.append(dict(name=n,macro_start=b['delta_base'],macro_finetune=a[name]['delta_off'],directions=b['direction_up'],
                 **{'start_'+str(s):v for s,v in zip(SHORT,x)},**{'finetune_'+str(s):v for s,v in zip(SHORT,y)}))
    return out

def draw(data,target,preview=False):
    table=rows(data)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.25,'text.color':navy,'svg.fonttype':'none',
                         'pdf.fonttype':42,'svg.hashsalt':'paired-additive'})
    fig=plt.figure(figsize=(11,8.7),facecolor='white')
    fig.text(.025,.951,'Adding a branch to LatentAdditive',size=20,weight='bold')
    fig.text(.025,.913,'GSE90063   /   zero-shot   /   12 directions   /   paired ATE-Pearson changes for seeds 42, 314 and 2718',size=10.7,color=gray)
    fig.add_artist(Line2D([.025,.975],[.894,.894],transform=fig.transFigure,color='#c2d6db'))
    y0=.854
    for x,title,al in [(.025,'Branch','left'),(.18,'From epoch 1  ·  variation across seeds','left'),
                     (.72,'Joint Δr','right'),(.818,'Wins','right'),(.972,'Fine-tune Δr','right')]:
        fig.text(x,y0,title,size=11,weight='bold',ha=al)
    n=len(table);ax=fig.add_axes([.18,.178,.423,.653])
    ax.set_ylim(-.5,n-.5);ax.set_yticks([]);ax.invert_yaxis()
    ax.set_xlim(-.0225,.0245); ticks=[-.02,-.01,0,.01,.02]
    ax.set_xticks(ticks,['−0.02','−0.01','0','+0.01','+0.02'])
    ax.tick_params(axis='x',length=0,pad=5,labelcolor=gray)
    for s in ax.spines.values():s.set_visible(False)
    for x in ticks:ax.axvline(x,color=('#687e8a'if x==0 else '#dce6e9'),lw=1.1 if x==0 else .65,zorder=1)
    def txt(y,x,word,**kwargs):
        ax.text(x,y,word,transform=ax.get_yaxis_transform(),va='center',clip_on=False,**kwargs)
    for i,r in enumerate(table):
        m=float(r['macro_start']);c=teal if m>0 else red
        if i%2==0:ax.axhspan(i-.49,i+.49,xmin=-.381,xmax=1.893,clip_on=False,facecolor=fog,edgecolor='none',zorder=0)
        txt(i,-.366,r['name'],weight='bold')
        x=[float(r['start_'+str(s)])for s in SHORT]
        assert min(x)>ax.get_xlim()[0]and max(x)<ax.get_xlim()[1]
        ax.plot([min(x),max(x)],[i,i],lw=2.2,color=c,zorder=2)
        ax.scatter(x,[i]*3,s=35,facecolors='white',edgecolors=c,zorder=3,linewidths=1.15)
        ax.scatter([m],[i],s=44,color=c,edgecolors='white',linewidths=.6,zorder=4,marker='D')
        txt(i,1.276,f'{m:+.6f}'.replace('-','−'),ha='right',color=c,weight='bold')
        txt(i,1.507,r['directions']+' / 12',ha='right')
        txt(i,1.872,format(float(r['macro_finetune']),'+.6f').replace('-','−'),ha='right',color=gray)
    fig.add_artist(Line2D([.025,.975],[.128,.128],transform=fig.transFigure,color='#c2d6db'))
    fig.text(.025,.094,'Open circles show individual seeds. Diamonds show means. Wins count directions with higher mean scores with joint training.',size=9.4,color=gray)
    fig.text(.025,.060,'Epoch 1 compares joint training against the original model. Fine-tuning compares against equal-budget fine-tuning.',size=9.4,color=gray)
    fig.text(.025,.026,'Both protocols use the same three seeds. The loss, learning rate and training schedule differ between protocols.',size=9.4,color=gray)
    for extension in ('png','svg','pdf'):
        ext=target.with_suffix('.'+extension)
        meta={'Date':None} if extension=='svg'else {'CreationDate':None,'ModDate':None}if extension=='pdf'else {}
        fig.savefig(ext,dpi=190,metadata=meta)
    if preview:fig.savefig(target.with_name('compare-review.png'),dpi=93)
    plt.close(fig)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--preview',action='store_true')
    args=ap.parse_args()
    draw(args.input,args.out,args.preview)
    print('Plotted',len(rows(args.input)),'paired changes.')
