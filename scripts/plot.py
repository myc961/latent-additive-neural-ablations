"""Re-render paired test-effect and loss plots from the checked-in records."""
from check import *
import os
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache'/'matplotlib'))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.ticker import MaxNLocator,ScalarFormatter
from matplotlib.lines import Line2D
from PIL import Image
INK='#163749';GREY='#466174';TEAL='#086956';OCEAN='#126294';RUST='#B4461C';RULE='#DFE9EC'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,'axes.labelcolor':INK,'axes.spines.top':False,
    'axes.spines.right':False,'axes.edgecolor':'#99AEB7','xtick.color':GREY,'ytick.color':GREY,
    'axes.linewidth':.75,'font.size':9.5,'axes.formatter.useoffset':False,'axes.axisbelow':True,
    'savefig.facecolor':'white','path.simplify':False})
def ident(r):
    sc=r['scope']
    prefix={'local-main':'t','local-label':'label','local-val':'sel','x-main':'x'}[sc]
    return prefix+'-'+r['model']
def tick(ax,which=4):
    ax.tick_params(length=2.8,labelsize=8.6,pad=4)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5,integer=True))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=which,min_n_ticks=3))
    ax.yaxis.set_major_formatter(ScalarFormatter(useOffset=False))
    ax.grid(axis='y',color=RULE,linewidth=.55)
def trace_plot(ax,idx,values,color,style='-'):
    if np.isfinite(values).sum():ax.plot(idx,values,color=color,linewidth=1.45,ls=style)
def plot_case(row,y,p,log,test_count,filename,width=None,vmax=None):
    a,b,c,d,e=metric(y,p)
    for k,val in zip(MET,[a,b,c,d,e]):compare(row[k],val,k,1e-8)
    stage=log['kind'];label={'fit':'Model training','fine':'Fine-tuning','aux':'Auxiliary model','gate':'Gate training','selection':'Checkpoint selection'}[stage]
    name=row['model'];group={'local-main':'Within triplet','local-label':'Covariates','local-val':'Selection rule','x-main':'Expanded panel'}[row['scope']]
    step='Epoch' if stage in ('fit','aux') else 'Update'
    z=np.array(log['val'],float);x=np.arange(len(z))+log['first']
    tr=np.array(log['train'],float);mark=log['best'];v=z[mark-log['first']]
    n=len(y)
    fig=plt.figure(figsize=(11.9,5.88),dpi=140)
    def put(x0,y0,txt,size=10,color=INK,weight='normal',ha='left'):
        return fig.text(x0,y0,txt,fontsize=size,color=color,fontweight=weight,ha=ha,va='center')
    def line(x0,x1,y0):
        fig.add_artist(Line2D([x0,x1],[y0,y0],transform=fig.transFigure,color=RULE,lw=.9))
    put(.046,.937,name,18,INK,'bold')
    put(.955,.94,group+'   /   '+('Zero-shot'if row['budget']=='zero'else 'Full measurements'),11,TEAL,'bold','right')
    put(.046,.875,f"{row['dataset']}    /    Triplet {row['panel']}    /    {row['target']}    /    Seed {row['seed']}    /    {test_count} test cells    /    {n:,} genes",10,GREY)
    line(.046,.955,.831)
    put(.046,.784,'a   Observed and predicted effects',11.8,INK,'bold')
    put(.515,.784,'b   '+label,11.8,INK,'bold')
    scat=fig.add_axes([.078,.212,.259,.504])
    bar=fig.add_axes([.368,.267,.012,.325])
    maxabs=max(abs(y).max(),abs(p).max())*1.044
    extent=width if width else np.ceil(maxabs*10)/10
    if extent<=0 or extent<max(abs(y).max(),abs(p).max()):raise ValueError('effect outside axis range')
    scat.set_aspect('equal',adjustable='box')
    scat.axhline(0,color=RULE,lw=.7,zorder=0);scat.axvline(0,color=RULE,lw=.7,zorder=0)
    hb=scat.hexbin(y,p,gridsize=38,mincnt=1,norm=LogNorm(vmin=1,vmax=vmax),cmap='viridis',edgecolors='face',linewidths=.21,extent=(-extent,extent,-extent,extent))
    assert sum(hb.get_array())==n
    scat.plot([-extent,extent],[-extent,extent],color='#687F89',ls=(0,(4,3)),lw=1.0)
    scat.set(xlim=(-extent,extent),ylim=(-extent,extent),xlabel='Observed effect',ylabel='Predicted effect')
    for axis in (scat.xaxis,scat.yaxis):axis.set_major_locator(MaxNLocator(nbins=5,symmetric=True))
    scat.tick_params(length=2,labelsize=8.7,pad=3)
    cb=fig.colorbar(hb,cax=bar)
    top=int(vmax or hb.get_array().max());tickset=sorted(t for t in [1,3,10,30,100,300,1000] if t<=top*.78)
    cb.set_ticks(tickset+[top]);cb.set_ticklabels([str(t)for t in tickset+[top]])
    cb.ax.tick_params(labelsize=8,length=2);cb.ax.minorticks_off()
    cb.set_label('Genes per bin',fontsize=9,labelpad=6)
    ax=fig.add_axes([.567,.525,.383,.18]);va=fig.add_axes([.567,.219,.383,.177])
    for a1 in [ax,va]:tick(a1,3)
    trace_plot(ax,x,tr,OCEAN);trace_plot(ax,x,z,RUST,'--')
    trace_plot(va,x,z,RUST)
    va.axvline(mark,color=TEAL,ls=':',lw=1)
    va.plot([mark],[v],marker='o',color=TEAL,mfc='white',ms=5,mew=1.5)
    ax.set_ylabel('MSE');va.set_ylabel('Val. MSE')
    va.set_xlabel(step,labelpad=3)
    fig.legend([Line2D([],[],color=OCEAN,lw=1.6),Line2D([],[],color=RUST,ls='--',lw=1.6)],
        ['Train','Validation'],loc='center right',bbox_to_anchor=(.963,.78),frameon=False,ncol=2,columnspacing=1.25,handlelength=2.1,fontsize=9)
    put(.567,.443,f"Selected {step.lower()}  {mark} / {int(x[-1])}     ·     Validation MSE   {v:.6g}",9.2,TEAL,'bold')
    line(.046,.955,.115)
    for pos,title,value in zip([.047,.235,.409,.605,.809],['ATE-Pearson','ATE-R²','Top20 Pearson','Top20 R²','MAE'],[a,b,c,d,e]):
        put(pos,.063,title,9.3,GREY)
        put(pos+.173 if 'Pearson'in title else pos+.149,.063,format(value,'.5f'if title=='MAE'else '.4f').replace('-','−'),10.8,INK,'bold','right')
    # Export the entire canvas. The reference is y=x. Axes include every gene.
    buf=io.BytesIO();fig.savefig(buf,format='png',dpi=146);plt.close(fig)
    im=Image.open(io.BytesIO(buf.getvalue())).convert('RGB')
    filename.parent.mkdir(parents=True,exist_ok=True)
    im.save(filename,format='PNG',compress_level=6)
def main():
    from argparse import ArgumentParser
    parser=ArgumentParser()
    parser.add_argument('--dataset',choices=['GSE90063','GSE211862'],default='GSE90063')
    parser.add_argument('--budget',choices=['zero','full'],default='zero')
    parser.add_argument('--select',nargs='*',help='Examples: x-Wukong x-MLoRE t-Fix')
    parser.add_argument('--out',type=Path,default=ROOT/'reproduced')
    parser.add_argument('--skip-existing',action='store_true')
    args=parser.parse_args()
    unit=f"{args.budget}__panel1__{args.dataset}_" + ('Stat3' if args.dataset=='GSE90063' else 'Ascl1')
    keys=('local-main','local-label','local-val','x-main')
    a=[r for r in items('runs.csv.gz')if r['unit']==unit and r['seed']=='42'and r['scope']in keys]
    test_count=next(x['target_test']for x in items('triplets.csv')if x['unit']==unit)
    with np.load(D/'examples'/(unit+'.npz'),allow_pickle=False) as v:
        y=v['y'];pred=dict(zip(v['key'].tolist(),v['p']))
    width=np.ceil(max(np.max(abs(y)),max(np.max(abs(p))for p in pred.values()))*1.04*20)/20
    probe,axes=plt.subplots();vmax=1
    for p in pred.values():
        m=axes.hexbin(y,p,gridsize=38,mincnt=1,extent=(-width,width,-width,width))
        vmax=max(vmax,int(m.get_array().max()));m.remove()
    plt.close(probe)
    a=[z for z in a if not args.select or ident(z)in args.select]
    if args.select:assert set(args.select)==set(ident(r)for r in a),'Requested model has no such example'
    files={r['trace']:r['file'] for r in items('trace-index.csv.gz')}
    order=defaultdict(list)
    for r in a:
        fp=args.out/(ident(r)+'.png')
        if args.skip_existing and fp.is_file():continue
        order[files[r['trace']]].append((r,fp))
    total=0
    for q,g in sorted(order.items()):
        with lzma.open(D/q,'rt',encoding='utf-8')as f:curves=json.load(f)
        for r,fp in g:
            plot_case(r,y,pred[r['phash']],curves[r['trace']],int(test_count),fp,width,vmax)
            total+=1
    print(unit,'rendered',total,'plots')
if __name__=='__main__':main()
