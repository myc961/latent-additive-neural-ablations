"""Reproduce one GSE90063 zero run. Does not read test expression or labels for model selection."""
import os,sys,json,csv,argparse,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError("Require assertions")
os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
for k in 'OMP_NUM_THREADS MKL_NUM_THREADS NUMEXPR_NUM_THREADS OPENBLAS_NUM_THREADS'.split():os.environ[k]='1'
import torch
import numpy as np
from engine import factory,refine
from prepare_fold import Fold,ARMS,reader,digest
from cellwise import first_epoch_study,query,Path as Network
from features import GATE
def config():
    if not torch.cuda.is_available():raise RuntimeError("This runner matches the CUDA protocol.")
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.use_deterministic_algorithms(True)
def save(path,net,fold,seed,history,metadata,batches):
    path.mkdir(parents=True,exist_ok=False)
    with (path/'trace.csv').open('w',encoding='utf8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(history[0]),lineterminator='\n');w.writeheader();w.writerows(history)
    torch.save({k:v.cpu()for k,v in net.state_dict().items()},path/'best.pt')
    np.savez(path/'predictions.npz',**batches)
    meta=dict(metadata,unit=fold.u,seed=seed,train_sha=digest(fold.z['X_train']),genes_sha=digest(fold.z['genes']),
              validation_sha=digest(fold.z['X_val']),map_sha=fold.map_sha,
              torch_version=str(torch.__version__),numpy_version=np.__version__)
    meta.update(files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in path.iterdir()})
    (path/'receipt.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n',encoding='utf8')
    print('Saved',path,'selected',meta['selected'],'validation',meta['best'])
def getbase(args,base,fold):
    origin=args.start
    rc=json.loads((origin/'receipt.json').read_text(encoding='utf-8-sig'))
    assert rc['unit']==fold.u and rc['seed']==args.seed and rc['arm']=='Base' and rc['phase']=='base'
    for key in ('best.pt','predictions.npz','trace.csv'):
        assert rc['files'][key]==hashlib.sha256((origin/key).read_bytes()).hexdigest()
    assert (rc['train_sha'],rc['genes_sha'],rc['validation_sha'],rc['map_sha'])==(
        digest(fold.z['X_train']),digest(fold.z['genes']),digest(fold.z['X_val']),fold.map_sha)
    net=Network(base,fold,'Base',args.seed).cuda()
    net.load_state_dict(torch.load(origin/'best.pt',map_location='cpu',weights_only=True),strict=True)
    with np.load(origin/'predictions.npz',allow_pickle=False)as f:anchor=f['active']
    pred=query(net,fold.z)[0]
    assert np.allclose(pred,anchor,rtol=0,atol=5e-6)
    return net.original(),anchor,rc['files']['best.pt']
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('upstream','input','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--start',type=Path,help='base run folder from this program')
    p.add_argument('--unit',required=True)
    p.add_argument('--seed',type=int,choices=(42,314,2718,1905,1906,1907,51735,44345,37769),required=True)
    p.add_argument('--phase',choices=('base','joint','primary','legacy','former','control'),required=True)
    p.add_argument('--mode',choices=('main','head','back'),default='main')
    p.add_argument('--draw',type=int,choices=(0,1103,1217),default=0)
    p.add_argument('--arm',choices=('Base','Off')+ARMS,required=True)
    p.add_argument('--cap',type=int,choices=(40,80,400),default=40)
    p.add_argument('--stream',type=int,choices=(0,1),help='0 default CUDA stream, 1 dedicated. Defaults to verified archive stream.')
    a=p.parse_args()
    assert not a.out.exists() and ((a.mode=='main')==(a.draw==0))
    assert (a.arm=='Base')==(a.phase=='base')
    assert a.phase not in ('legacy','former','primary') or (a.arm not in ('Base','Off','EqualGate'))
    assert a.phase!='control' or a.arm in ('Off','EqualGate')
    more=a.seed in (51735,44345,37769)
    if more:
        assert a.mode=='main' and a.phase in ('joint','base')
        if a.stream is None:a.stream=0
    if a.phase=='joint':
        assert a.arm not in ('Base','Off') and (more or a.seed in (42,314,2718))
        if a.mode!='main':assert a.arm in ('Flat','Permute','Decile','Null0','PathGate','EqualGate')
    assert a.phase not in ('legacy','former') or a.arm not in GATE
    if a.mode!='main':assert a.seed in (42,314,2718)
    if a.stream is None:
        catalog=Path(__file__).resolve().parents[1]/'data/device-audit.csv'
        if not catalog.exists():catalog=Path(__file__).resolve().parents[1]/'checks/device-audit.csv'
        matched,=[r for r in reader(catalog) if r['mode']==a.mode and r['unit']==a.unit and int(r['draw'])==a.draw and int(r['seed'])==a.seed]
        assert matched['exact']=='True'
        a.stream=0 if matched['stream']=='cpu' else int(matched['stream'])
    use_cpu=a.seed==1905 and a.phase=='base'
    if not use_cpu:config()
    fold=Fold(a.input,a.unit,a.mode,a.draw)
    base=factory(a.upstream)
    meta=dict(phase=a.phase,arm=a.arm,mode=a.mode,draw=a.draw,stream=a.stream)
    if use_cpu:
        assert a.start is None
        from seed1905 import train_cpu
        net,h,info,arrays=train_cpu(base,fold)
        meta.update(info)
        save(a.out,net,fold,a.seed,h,meta,arrays)
    elif a.phase in ('base','joint'):
        assert a.start is None
        stream=(torch.cuda.default_stream(),torch.cuda.Stream())[a.stream]
        with torch.cuda.stream(stream):
            net,h,info=first_epoch_study(base,fold,a.seed,a.arm,lambda:None)
            pred,disabled=query(net,fold.z)
        stream.synchronize()
        meta.update(info)
        save(a.out,net,fold,a.seed,h,meta,dict(active=pred,disabled=disabled))
    else:
        meta['stream']=0
        assert a.start and (a.arm in GATE+('Off',) or a.cap==40)
        root,anchor,source=getbase(a,base,fold)
        m,h,info,arrays=refine(root,fold,a.arm,a.seed,a.cap,retain=a.phase in ('legacy','former'),loss_only=a.phase=='former')
        meta.update(info,base_sha=source,cap=a.cap)
        arrays.update(anchor=anchor)
        save(a.out,m,fold,a.seed,h,meta,arrays)
if __name__=='__main__':main()
