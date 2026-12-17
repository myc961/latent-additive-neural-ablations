"""Forest of paired differences. Axis limits differ and are printed on both panels."""
from pathlib import Path
import argparse,os
os.environ.setdefault('SOURCE_DATE_EPOCH','1797465600')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator,FuncFormatter
from aggregate import load,PRIMARY

INK='#153548';LIGHT='#4f6977';SEA='#007568';OLIVE='#21638b';NEG='#ad4514';RULE='#cfdee3'
def exportfig(fig,stem,preview):
    stem.parent.mkdir(exist_ok=True,parents=True)
    for ext in ('png','svg','pdf'):
        fig.savefig(stem.with_suffix('.'+ext),dpi=185,facecolor='white')
    if preview:
        pp=stem.parent/'check';pp.mkdir(exist_ok=True)
        fig.savefig(pp/(stem.stem+'.png'),dpi=72,facecolor='white')
    plt.close(fig)

def chart(root,out,preview):
    data={(x['phase'],x['name']):x for x in load(root/'main'/'clock.csv') if x['metric']=='ate_pearson'}
    scores={(x['phase'],x['name']):float(x['ate_pearson']) for x in load(root/'main/summary.csv')}
    rows=sorted(PRIMARY,key=lambda name:-scores['primary',name])
    assert len(data)==38 and len(rows)==20
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,'axes.labelcolor':LIGHT,
      'xtick.color':LIGHT,'ytick.color':INK,'svg.fonttype':'none','svg.hashsalt':'paired','pdf.fonttype':42})
    fig=plt.figure(figsize=(15.2,11.9))
    def t(x,y,s,size=12,weight='normal',color=INK,**kw):
        fig.text(x,y,s,fontsize=size,weight=weight,color=color,**kw)
    fig.add_artist(Rectangle((.024,.915),.004,.065,fc=SEA,ec='none',transform=fig.transFigure))
    t(.04,.959,'Does the internal branch improve recovery?',23,'bold')
    t(.04,.925,'GSE90063   /   Zero measurements   /   Mean change in ATE-Pearson over 12 directions and 6 seeds',13,color=LIGHT)
    for x,color,label in [(.041,SEA,'Own validation step'),(.267,OLIVE,'Reference validation step')]:
        fig.add_artist(Line2D([x],[.89],marker='o' if color==SEA else 'D',markersize=8 if color==SEA else 6,
             markerfacecolor=SEA if color==SEA else 'white',markeredgecolor=color,markeredgewidth=1.6,ls='',transform=fig.transFigure))
        t(x+.013,.885,label,12)
    t(.557,.885,'Positive values favor the branch. Scales differ.',12,'bold')
    t(.034,.83,'Variant',13,'bold')
    start=.138
    axes=[(.158,.305,'a    Reconstruction only','Matched budget without a branch',
           [-.000100,-.000075,-.000050,-.000025,0.],(-.000116,.000013)),
          (.603,.282,'b    Original auxiliary loss retained','Matched loss without a branch',
           [0.,.0003,.0006,.0009,.0012],(-.00016,.00126))]
    for j,(x,w,head,desc,xt,lim)in enumerate(axes):
        ax=fig.add_axes([x,start,w,.665])
        ax.set_xlim(*lim);ax.set_ylim(19.5,-.5);ax.set_yticks([])
        ax.xaxis.set_major_locator(FixedLocator(xt))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda z,pos,j=j:('0'if z==0 else ('%.6f' if j==0 else '%.4f')%z).replace('-','−')))
        ax.tick_params(axis='x',labelsize=10.7,pad=7,length=0)
        for sp in ax.spines.values():sp.set_visible(False)
        t(x,.85,head,14.4,'bold')
        t(x,.82,desc,10.9,color=LIGHT)
        t(x+w+.014,.82,'Δ own',10.9,'bold',LIGHT)
        for k in xt:ax.axvline(k,color='#89a3af' if k==0 else '#dde7eb',lw=1.5 if k==0 else 1.,zorder=1)
        for i,name in enumerate(rows):
            y=start+.665*(1-(i+.5)/20)
            if j==0 and i%2==0:
                fig.add_artist(Rectangle((.02,y-.665/40),.952,.665/20,fc='#f2f6f7',ec='none',zorder=-2,transform=fig.transFigure))
            ax.set_facecolor('none')
            if not j:
                t(.034,y, name.replace('PathGate','PathGate '),11.5,'bold',va='center')
            key=('legacy' if j else 'primary',name)
            if key not in data:
                assert name.startswith('PathGate')
                ax.text(.5,i,'No matched historical loss',transform=ax.get_yaxis_transform(),ha='center',va='center',
                        fontsize=10.5,color=LIGHT,bbox=dict(fc='white',ec='none',pad=1))
                continue
            d=data[key];left=float(d['matched_step_delta']);right=float(d['measured_delta'])
            assert lim[0]<min(left,right)<=max(left,right)<lim[1]
            ax.plot([left,right],[i,i],lw=1.9,color='#96abb3',zorder=2)
            ax.plot([left],[i],marker='D',markersize=5.8,markeredgewidth=1.7,mfc='white',mec=OLIVE,zorder=4)
            ax.plot([right],[i],marker='o',markersize=7.7,mfc=SEA,mec='white',mew=.85,zorder=3)
            t(x+w+.009,y,('%+.6f'%right).replace('-','−'),10.7,'bold' if abs(right)>.00075 else 'normal',
              NEG if right<0. else SEA,va='center',fontfamily='DejaVu Sans Mono')
    fig.add_artist(Line2D([.029,.972],[.09,.09],color=RULE,transform=fig.transFigure))
    t(.035,.061,'Each line joins two checkpoint choices for the same training run. PathGate 80 and 400 share one trajectory.',11.3,color=LIGHT)
    t(.035,.031,'Reversed and shuffled controls are included. Repeated seeds quantify training variability.',11.3,color=LIGHT)
    exportfig(fig,out/'steps',preview)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--preview',action='store_true')
    a=ap.parse_args();chart(a.input,a.out,a.preview)
