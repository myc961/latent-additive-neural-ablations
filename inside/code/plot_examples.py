"""Real, unfiltered gene-level density and historical loss traces for fixed examples."""
import os,sys,csv,gzip,math,argparse,hashlib,json
from collections import defaultdict
from pathlib import Path
os.environ.setdefault('SOURCE_DATE_EPOCH','1797465600')
import matplotlib
matplotlib.use('Agg')
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D
from matplotlib.ticker import FormatStrFormatter,MaxNLocator
from matplotlib.patches import Rectangle
from aggregate import PRIMARY,load
UNIT='zero__panel1__GSE90063_Stat3'
TRAIN='#126787';VAL='#b04e1a';TEAL='#00776b';GRAY='#536b79';NAVY='#153548';RULE='#c8d7dc'
GRID='#e7edef';BG='#f1f6f8'
def alias(name):
    return {'PathGate80':'PathGate · 80','PathGate400':'PathGate · 400','Off40':'No branch · 40',
            'EqualGate80':'EqualGate · 80','EqualGate400':'EqualGate · 400'}.get(name,name)
def style():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.labelcolor':GRAY,'axes.edgecolor':RULE,
                   'axes.linewidth':1.05,'xtick.color':GRAY,'ytick.color':GRAY,'text.color':NAVY,
                   'axes.spines.top':False,'axes.spines.right':False,'xtick.major.size':3.5,'ytick.major.size':3.5,
                   'xtick.labelsize':10,'ytick.labelsize':10,'legend.frameon':False,'svg.fonttype':'none',
                   'pdf.fonttype':42,'axes.unicode_minus':True,'savefig.facecolor':'white','axes.formatter.useoffset':False})
def metric(y,p):
    t=np.argsort(np.abs(y),kind='stable')[-20:]
    def score(x,v):return np.corrcoef(x,v)[0,1],1.-((v-x)**2).sum()/((v-v.mean())**2).sum()
    return (*score(p,y),*score(p[t],y[t]),np.abs(y-p).mean())
MET=('ate_pearson','ate_r2','top20_pearson','top20_r2','mae')
def find_file(directory):
    p=directory/'example.npz'
    return p if p.is_file() else directory/'vectors'/(UNIT+'.npz')
def inputs(d,mode):
    data=d/mode
    rows=load(data/'cases.csv.gz')
    if mode=='main':
        seeds=[42,1905];keep=[('primary',k)for k in PRIMARY]+[('legacy',k)for k in PRIMARY[2:]] + [
            ('control',k) for k in ('Off40','EqualGate80','EqualGate400')]
    elif mode=='first':
        seeds=[42,314];keep=[('joint',a)for a in ['PathGate',*PRIMARY[2:]]]+[('control','EqualGate'),('history','Base')]
    else:raise ValueError(mode)
    picked={(r['phase'],r['name'],int(r['seed'])):r for r in rows if r['view']=='active'
            and r['unit']==UNIT and (r['phase'],r['name']) in keep and int(r['seed'])in seeds}
    traces={r['trace']:[] for r in picked.values()}
    with gzip.open(data/'traces.csv.gz','rt',encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['trace'] in traces:traces[r['trace']].append(r)
    assert len(picked)==len(keep)*len(seeds)
    with np.load(find_file(data),allow_pickle=False) as z:
        pred=dict(zip(z['key'],z['p']));y=z['y'];assert len(y)==2000
    grid=[]
    for phase,name in keep:
        pair=[]
        for s in seeds:
            run=picked[phase,name,s];p=pred[run['prediction']]
            assert hashlib.sha256(p.tobytes()).hexdigest()==run['prediction']
            assert hashlib.sha256(y.tobytes()).hexdigest()==run['truth']
            m=metric(y,p);assert max(abs(a-float(run[k]))for a,k in zip(m,MET))<2.e-10
            t=traces[run['trace']];stop=int(run.get('last')or run['cap'])
            t=[r for r in t if int(r['step'])<=stop]
            a=np.array([[float(v[k])for k in ('step','train','objective','val')]for v in t])
            assert np.isfinite(a).all() and np.array_equal(a[:,0],np.arange(int(mode=='first'),stop+1))
            assert int(a[np.argmin(a[:,3]),0])==int(run['selected'])
            pair.append((run,p,a,m))
        grid.append((phase,name,pair))
    return y,grid
def axis_loss(ax,x,y,step,col,mode,train=None):
    ax.set_axisbelow(True);ax.grid(axis='y',color=GRID,linewidth=.9)
    ax.set_xlim(x[0]-.025*(x[-1]-x[0]),x[-1]+.025*(x[-1]-x[0]))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4,min_n_ticks=3))
    extent=np.ptp(y)
    if train is not None:extent=np.ptp(np.r_[train,y])
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f' if extent>.05 else ('%.4f' if extent>.00049 else '%.5f')))
    if mode=='main':ax.set_xticks(np.linspace(0,x[-1],5,dtype=int))
    else:ax.xaxis.set_major_locator(MaxNLocator(nbins=5,integer=True))
    ax.plot(x,y,color=col,lw=2.0,zorder=2)
    if train is not None:ax.plot(x,train,color=GRAY,ls=(0,(4,2.5)),lw=1.55,zorder=2)
    ax.axvline(step,ls=(0,(2.5,2.5)),color=NAVY,lw=1.2,alpha=.62,zorder=1)
    ax.scatter([step],[y[int(step-x[0])]],s=47,edgecolors='white',linewidths=.9,facecolor=col,zorder=4)
    ax.set_xlabel('Epoch' if mode=='first' else 'Fine-tuning step',labelpad=4,fontsize=10.5)
    ax.margins(y=.105)
def render(y,phase,name,pair,out,mode,lim,preview=False,comparison=None):
    style()
    fig=plt.figure(figsize=(13.8,9.6),facecolor='white')
    def text(x,y,s,sz=11,col=NAVY,bold=False,**kw):
        return fig.text(x,y,s,fontsize=sz,color=col,weight='bold' if bold else 'normal',va='center',**kw)
    def line(y):
        fig.add_artist(Line2D([.027,.973],[y,y],transform=fig.transFigure,lw=1.1,color=RULE))
    first=mode=='first'
    sub={'primary':'Added branch only','control':'Matched control','legacy':'Added branch + previous objective',
         'joint':'Branch trained from epoch 1','history':'Original backbone'}[phase]
    if comparison:sub=comparison
    text(.027,.963,'LatentAdditive   /   '+alias(name),23,NAVY,True)
    text(.973,.962,sub,15,TEAL,True,ha='right')
    text(.028,.922,'GSE90063    ·    panel 1    ·    Stat3    ·    zero-shot    ·    355 held-out cells    ·    2,000 genes per plot',12.2,GRAY)
    line(.895)
    axes=[]
    for j,(run,p,t,m) in enumerate(pair):
        top=.853-.412*j;h=top-.290;idx=int(run['selected'])
        x,train,obj,val=t.T
        fig.add_artist(Rectangle((.027,top-.025),.946,.068,transform=fig.transFigure,color=BG,ec='none',zorder=-3))
        text(.042,top+.008,run['name'] if comparison else 'Seed '+run['seed'],14.5,NAVY,True)
        for k,(lab,v) in enumerate(zip(['ATE-Pearson','ATE-R²','Top20 Pearson','Top20 R²','MAE'],m)):
            tx=[.202,.337,.480,.623,.744][k]
            text(tx,top+.023,lab,10.6,GRAY,ha='center')
            text(tx,top-.004,(f'{v:.6f}' if k==4 else f'{v:.6f}').replace('-','−'),13.8,NAVY,True,ha='center')
        text(.898,top+.023,'Selected / last',10.6,GRAY,ha='center')
        text(.898,top-.004,f'{idx} / {int(x[-1])}',13.8,TEAL,True,ha='center')
        ax=fig.add_axes([.045,h,.204,.207]);ax.set_aspect('equal',adjustable='box')
        ax.set_xlim(-lim,lim);ax.set_ylim(-lim,lim)
        ax.axvline(0,c=GRID,lw=1,zorder=0);ax.axhline(0,c=GRID,lw=1,zorder=0)
        ax.plot([-lim,lim],[-lim,lim],linestyle=(0,(3,3)),linewidth=1.2,color='#778e97',zorder=1)
        mesh=ax.hexbin(y,p,gridsize=49,extent=(-lim,lim,-lim,lim),cmap='viridis',mincnt=1,
                    norm=LogNorm(vmin=1,vmax=256),linewidths=.1,zorder=2)
        assert int(np.sum(mesh.get_array()))==len(y) and np.max(mesh.get_array())<=256
        ax.set_xticks([-lim*.8,0,lim*.8]);ax.set_yticks([-lim*.8,0,lim*.8])
        ax.set_xlabel('Observed effect',labelpad=4,fontsize=10.5);ax.set_ylabel('Predicted effect',labelpad=3,fontsize=10.5)
        ax.set_title('Effect by gene',pad=8,color=NAVY,fontsize=12,fontweight='bold',loc='left')
        for k,left in enumerate([.348,.702]):
            a=fig.add_axes([left,h,.254,.207])
            extra=phase=='legacy' and k==0
            title='Training objective' if extra else ('Training MSE' if not k else 'Validation MSE')
            a.set_title(title,loc='left',pad=8,fontsize=12,fontweight='bold',color=(VAL if k else TRAIN))
            axis_loss(a,x,val if k else (obj if extra else train),idx,VAL if k else TRAIN,mode,train if extra else None)
            if k:
                a.set_title('min '+format(float(val.min()),'.6f'),loc='right',pad=8,fontsize=10.2,color=GRAY)
            if extra:
                a.set_title('dashed = MSE',loc='right',pad=8,fontsize=10.2,color=GRAY)
            axes.append(a)
    line(.074)
    text(.028,.039,'Genes per hexagon',10.4,GRAY)
    cax=fig.add_axes([.14,.036,.114,.012])
    c=fig.colorbar(mesh,cax=cax,orientation='horizontal',ticks=[1,4,16,64,256])
    c.set_ticklabels(['1','4','16','64','256']);c.ax.minorticks_off();c.ax.tick_params(labelsize=9,pad=1,length=2);c.outline.set_visible(False)
    text(.305,.041,'Diagonal = exact prediction.  Dots on curves mark the validation-selected checkpoint.',10.7,GRAY)
    text(.970,.041,'Raw curves',10.5,TEAL,True,ha='right')
    fn=out/((name if comparison else phase+'-'+name)+'.png')
    fig.savefig(fn,dpi=148)
    if preview:fig.savefig(out/(phase+'-'+name+'-preview.png'),dpi=85)
    plt.close(fig)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--mode',choices=['main','first'],default='main')
    ap.add_argument('--select',nargs='*')
    args=ap.parse_args();d=args.out;d.mkdir(parents=True,exist_ok=True)
    y,grid=inputs(args.input,args.mode)
    extreme=max([np.max(abs(y))]+[np.max(abs(p))for _,_,pair in grid for _,p,_,_ in pair])
    lim=math.ceil(extreme*1.04*4)/4
    count=0
    for phase,k,pair in grid:
        if not args.select or (phase+'-'+k)in args.select:
            render(y,phase,k,pair,d,args.mode,lim,preview=bool(args.select));count+=1
    print('plots',args.mode,count,'fixed limits',lim,flush=True)
if __name__=='__main__':main()
