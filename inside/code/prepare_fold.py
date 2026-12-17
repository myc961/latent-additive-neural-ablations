"""Prepare one GSE90063 zero fold using the published split. Fit consumes only train/validation files."""
import csv,hashlib,json,argparse
from pathlib import Path
import numpy as np
from features import cues, derive, SUPPORT, BLOCK, CONTRAST, GATE
ARMS=SUPPORT+BLOCK+CONTRAST+GATE
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def reader(p,sep=','):
    import gzip
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter=sep))
def checkfile(p,h):
    blob=p.read_bytes()
    assert h in (hashlib.sha256(blob).hexdigest(),hashlib.sha256(blob.replace(b'\r\n',b'\n')).hexdigest()),str(p)
def prepare(release,prepared,unit,output,*,all_draws=True):
    _,panel,case=unit.split('__')
    assert unit.startswith('zero__panel') and case.startswith('GSE90063_')
    spec=release/'protocol/manifest.json'
    checkfile(spec,'7d7ad8d05f73bfc9024efd4f832b5ab668d5f344a8a9e270f675f48cd460fcd8')
    frozen=json.loads(spec.read_text(encoding='utf-8-sig'))[panel][case]
    public=release/'protocol/frozen'/panel/case
    split=public/'rows.npz'
    assert hashlib.sha256(split.read_bytes()).hexdigest()==frozen['row_hash']
    with np.load(split,allow_pickle=False) as rows:
        train,val,hidden,cols=[rows[k]for k in ('zero','val','all_hidden','panel')]
    assert not set(train)&set(val) and not set(hidden)&(set(train)|set(val))
    source=prepared/panel/'data'/case
    obs=reader(source/'obs.csv');target=frozen['target'];atoms=np.array(frozen['atoms'],dtype=str)
    assert len(atoms)==3 and target in atoms
    expr=np.load(source/'log_expression.npy',allow_pickle=False,mmap_mode='r')
    names=reader(source/'genes.csv')
    genes=np.array([names[j]['gene_symbol'] for j in cols],dtype=str)
    assert len(set(genes))==2000 and np.array_equal(genes,[r['gene_symbol']for r in reader(public/'genes.tsv.gz','\t')])
    cond=np.array([r['condition']for r in obs]);batch=np.array([r['batch']for r in obs])
    assert set(cond[hidden])=={target}
    group_names={'+'.join(sorted(atoms[j] for j in range(3)if m&(1<<j)))or 'control':m for m in range(8)}
    code=np.array([group_names[x]for x in cond],dtype=np.int8)
    batches=np.unique(batch[train]);bc=np.searchsorted(batches,batch)
    assert len(batches)==7
    thin=dict(atoms=atoms,target=np.array(target),genes=genes,batches=batches);cells={}
    for name,ix in [('train',train),('val',val)]:
        x=np.asarray(expr[np.ix_(ix,cols)],dtype=np.float32)
        assert target not in cond[ix] and np.isfinite(x).all()
        cells.update({'X_'+name:x,'code_'+name:code[ix],'batch_'+name:bc[ix]})
        n=np.zeros((7,8),dtype='i4');mu=np.full((7,8,2000),np.nan,dtype='f8');var=np.full_like(mu,np.nan)
        for i in range(7):
            for k in range(8):
                block=x[(code[ix]==k)&(bc[ix]==i)]
                n[i,k]=len(block)
                if len(block):
                    mu[i,k]=block.mean(axis=0,dtype='f8')
                    var[i,k]=block.var(axis=0,dtype='f8')
        thin.update({'n_'+name:n,'mu_'+name:mu,'var_'+name:var})
    output.mkdir(parents=True,exist_ok=False)
    np.savez(output/'cells.npz',**cells);np.savez(output/'train.npz',**thin)
    if all_draws:
        for draw in (1103,1217):
            ranks=[hashlib.sha256('|'.join(('GSE90063',str(draw),batch[i],cond[i],obs[i]['cell_id'])).encode('utf8')).digest()for i in train]
            assert len(set(ranks))==len(train)
            for mode in ('head','back'):
                ix=np.arange(len(train),dtype='i8')
                for b in range(7):
                    for k in (3,5,6,7):
                        slots=np.flatnonzero((bc[train]==b)&(code[train]==k))
                        order=np.asarray(sorted(slots,key=ranks.__getitem__,reverse=(mode=='back')),dtype='i8')
                        take=(len(order)+3)//4
                        ix[order]=np.resize(order[:take],len(order))
                assert np.array_equal(ix[ix],ix)
                np.save(output/(mode+'_'+str(draw)+'.npy'),ix,allow_pickle=False)
    return output
def load_fold(folder,unit,mode,draw):
    z={'unit':unit}
    for f in ('train.npz','cells.npz'):
        with np.load(folder/f,allow_pickle=False) as src:
            assert not any('test' in k.lower() for k in src.files)
            z.update({k:src[k]for k in src.files})
    atoms=z['atoms'].tolist()
    assert unit.endswith('GSE90063_'+str(z['target'])) and unit.startswith('zero__panel')
    hid=z['hid']=1<<atoms.index(str(z['target']))
    for side in ('train','val'):
        x,c,b,n=[z[k+'_'+side]for k in ('X','code','batch','n')]
        assert x.shape==(len(c),2000) and x.dtype==np.float32 and np.isfinite(x).all()
        assert np.array_equal(n,np.bincount(8*b+c,minlength=56).reshape(7,8))
        assert not (c==hid).any() and (n[:,0]>0).all()
    x=z['X_train'];ix=np.arange(len(x),dtype='i8');c=z['code_train'];b=z['batch_train']
    if mode!='main':
        assert mode in ('head','back') and draw in (1103,1217)
        ix=np.load(folder/(mode+'_'+str(draw)+'.npy'),allow_pickle=False)
        assert np.array_equal(ix[ix],ix) and np.array_equal(c,c[ix]) and np.array_equal(b,b[ix])
        assert np.array_equal(ix[np.isin(c,[0,1,2,4])],np.flatnonzero(np.isin(c,[0,1,2,4])))
        z['X_train']=x[ix].copy()
        for i,k in zip(*np.nonzero(z['n_train'])):
            ok=(b==i)&(c==k)
            z['mu_train'][i,k]=z['X_train'][ok].mean(0,dtype='f8')
    else:assert draw==0
    return z,x,ix
def training_statistics(z,original,ix,mode):
    # Duplicate training slots change the effective sample size. Estimate noise once per distinct row.
    a=z['hid'];b,c=sorted({1,2,4}-{a});nb=7
    mu=z['mu_train'];count=z['n_train'];codes=z['code_train'];batch=z['batch_train']
    def subset(i,k):return (batch==i)&(codes==k)
    def visible(i,k):return z['X_train'][subset(i,k)]
    weights=np.zeros(8);by_gene=np.zeros((8,2000))
    for k in (b,c,3,5,6):
        for i in range(nb):
            ids,freq=np.unique(ix[subset(i,k)],return_counts=True)
            if k in (3,5,6) and mode!='main':assert len(ids)==(count[i,k]+3)//4
            assert len(ids)>=2
            p=freq/freq.sum();sample=original[ids].astype('f8')
            variance=sample.var(axis=0,ddof=1)*(p@p)
            weights[k]+=variance.sum()/(nb**2)
            by_gene[k]+=variance/(nb**2)
    singles=mu[:,[b,c]]-mu[:,0:1];y=singles.mean(0)
    S=max(0.,float(((y-y.mean(0))**2).sum())-float(weights[[b,c]].mean()))
    vp=weights[b|c]+.25*(weights[a|b]+weights[a|c])
    eta=vp/(1.5*S+vp);alpha=(S+weights[c])/(2*S+weights[b]+weights[c])
    HB=singles.mean(1)
    if mode=='main':
        st=derive(z['unit'],a,mu,count,z['var_train'],visible)
        assert abs(st['eta']-eta)<1.e-9
    else:
        B,C,AB,AC,BC=mu[:,[b,c,a|b,a|c,b|c]].transpose(1,0,2)
        u=(AC-BC+.5*(B-C)).mean(0);v=(AB-BC-.5*(B-C)).mean(0)
        den=u@u+v@v
        def coeff(adj):
            return float(np.clip(2*(u@v-adj)/den,0,1)) if den>0 else 0.
        left=AB-AC;right=B-C;ss=(left**2+right**2).sum()
        st=dict(order=[a,b,c],weights=weights,delta=((AB+AC)*.5-BC).mean(0),
                fix=coeff(weights[b|c]-.25*(weights[b]+weights[c])),path=coeff(0.),
                swap=float(np.clip(1.-np.sum((left-right)**2)/ss,0.,1.))if ss>0 else 0.)
    signal=np.var(y,axis=0,ddof=1)-by_gene[[b,c]].mean(0)
    noise=by_gene[b|c]+.25*(by_gene[a|b]+by_gene[a|c])
    rank=np.argsort(mu[:,0].mean(0),kind='stable')
    rng=np.random.default_rng(int.from_bytes(hashlib.sha256(('block-v1-'+z['unit']).encode()).digest()[:8],'big'))
    perm=rng.permutation(2000);rnd=rng.permutation(2000)
    def rule(t,q):
        sq=q+1.5*np.maximum(0.,t)
        return np.divide(q,sq,out=np.zeros_like(q),where=sq>0)
    def pool(ix,leave=False):
        groups=ix.reshape(10,200)
        def agg(x):
            vals=x[groups];sm=vals.sum(1,keepdims=True)
            return sm-vals if leave else sm
        v=np.empty(2000);v[groups]=rule(agg(signal),agg(noise))
        return v
    d=pool(rank)
    st.update(eta=eta,H=HB.mean(0),HB=HB,levels=np.stack((d,np.full(2000,d.mean()),d[perm],pool(rnd),rule(signal,noise),pool(rank,True))))
    if mode!='main':st.update(HP=alpha*y[0]+(1-alpha)*y[1])
    return st
class Fold:
    def __init__(self,folder,unit,mode='main',draw=0):
        z,full,ix=load_fold(folder,unit,mode,draw)
        self.z=z;self.u=unit;self.map_sha=digest(ix)
        self.stats=training_statistics(z,full,ix,mode)
        self.order=self.stats['order']
        self.contexts={}
        m=z['mu_train'].copy();m[:,z['hid']]=np.nan
        for k in ARMS:
            self.contexts[k]=cues(m,z['hid'],self.stats,k)
        self.compressed={}
        for k in SUPPORT+BLOCK+CONTRAST:
            self.compressed.setdefault(self.contexts[k].key(),[]).append(k)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for n in ('release','prepared','output'):ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--unit',required=True);args=ap.parse_args()
    prepare(args.release,args.prepared,args.unit,args.output)
    print('Training/validation files and four fixed subsets written to',args.output)
