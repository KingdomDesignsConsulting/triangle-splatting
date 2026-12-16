"""Kitchen live pair readback. CPU only. Never issue GO on a mismatch."""
import argparse, hashlib, importlib.util, json, os, re, struct
from pathlib import Path
HERE=Path.cwd().resolve()/'Testing/TS-T349_kitchen_continuation/bridge'
SOURCE=HERE/'controller.py'
PIN='321e3d9ddcf7fd20906a8ea0d670b6a9fbf2a5763758d65a8e5115db28712842'
if Path(__file__).resolve()!=HERE/'compare.py' or SOURCE.resolve()!=SOURCE or hashlib.sha256(SOURCE.read_bytes()).hexdigest()!=PIN:
    raise RuntimeError('Unbound CPU bridge reader')
spec=importlib.util.spec_from_file_location('ts349bridge',SOURCE)
b=importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
require,sha,physical,read=b.require,b.sha,b.physical,b.read
for key in b.t.CACHE:
    os.environ[key]=str(physical(HERE/'cache'))
import torch
torch.set_num_threads(1)

def differences(left,right):
    failed=[]
    def compare(a,d,path):
        if type(a) is not type(d):
            failed.append(dict(field=path,reason='type'))
        elif isinstance(a,dict):
            if a.keys()!=d.keys():
                failed.append(dict(field=path,reason='keys'))
            for k in sorted(a.keys()&d.keys()):
                compare(a[k],d[k],path+'.'+str(k))
        elif isinstance(a,(list,tuple)):
            if len(a)!=len(d):
                failed.append(dict(field=path,reason='length'))
            for i,(x,y) in enumerate(zip(a,d)):
                compare(x,y,path+'.'+str(i))
        elif isinstance(a,torch.Tensor):
            if a.shape!=d.shape or a.dtype!=d.dtype:
                failed.append(dict(field=path,reason='shape or dtype'))
                return
            if a.stride()!=d.stride():
                failed.append(dict(field=path,reason='stride'))
            delta=a.flatten().contiguous().view(torch.uint8)!=d.flatten().contiguous().view(torch.uint8)
            if delta.any():
                failed.append(dict(field=path,reason='tensor bits',unequal_bytes=int(delta.sum()),
                                   max_abs=float((a.double()-d.double()).abs().max())))
        elif isinstance(a,float):
            if struct.pack('!d',a)!=struct.pack('!d',d):
                failed.append(dict(field=path,reason='float bits'))
        elif a!=d:
            failed.append(dict(field=path,reason='value'))
    compare(left,right,'state')
    return failed

def main():
    p=argparse.ArgumentParser()
    for name in b.BUDGET:
        p.add_argument('--'+name,nargs=2,metavar=('RUN','RECEIPT_SHA256'),required=True)
    a=p.parse_args()
    runs={k:v[0] for k,v in vars(a).items()}
    pins={k:v[1] for k,v in vars(a).items()}
    require(all(re.fullmatch(k+'-[0-9]{2}',name) for k,name in runs.items()),'Invalid run')
    os.environ.update(TS349_REPLAY_RUN=runs['replay'],TS349_REPLAY_PIN=pins['replay'])
    receipts={}
    for role,name in runs.items():
        run=physical(HERE/name)
        report=b.sealed(run,pins[role])
        calm,=[p for p in (run/'calm').glob('*.json') if read(p)['status']=='CALM']
        verified=b.verify(run,role,calm)
        require(report==json.loads(json.dumps(verified,allow_nan=False)),'Different readback')
        receipts[role]=report
    h=b.c.module(b.t.HORIZON)
    def endpoint(role):
        return h.checkpoint(torch,HERE/runs[role]/'training/resume_4000.pt')[1]
    skip,call=map(endpoint,('skip','call'))
    require(receipts['skip']['source_sha256']==receipts['call']['source_sha256']==
            receipts['replay']['files_sha256']['resume_3999.pt'],'Different pre-step source')
    require(call['binding']==b.projected(skip['binding']),'Unexpected binding difference')
    calls=[receipts[k]['optimizer_calls'] for k in ('skip','call')]
    require(calls==[0,1] and receipts['replay']['optimizer_calls']==999,'Adam schedule')
    changed=differences(skip,call|dict(binding=skip['binding']))
    exact_mask=receipts['skip']['prune']['keep_sha256']==receipts['call']['prune']['keep_sha256']
    exact=not changed and exact_mask
    baseline=read(b.BASE/'training-receipt.json')
    output=dict(experiment_id=b.ID,scene='kitchen',status='PASS' if exact else 'MISS',
        all_exact=exact,optimizer_calls=calls,runs=runs,receipts=pins,
        source_sha256=baseline['files_sha256']['resume_4000.pt'],
        training_receipt_sha256=sha(b.BASE/'training-receipt.json'),
        controller_sha256=PIN,reader_sha256=sha(Path(__file__).resolve()),protocol_sha256=sha(b.PROTOCOL),
        expected_binding_changes=['recipe.--iterations','resolved_options.iterations'],
        differing_fields=changed,identical_keep_mask=exact_mask,
        baseline_comparison={k:receipts[k]['baseline'] for k in ('skip','call')})
    out=HERE/'bridge-review.json'
    b.write(out,output)
    print(output['status'],sha(out),len(changed))
    return 0 if exact else 1

if __name__=='__main__':
    raise SystemExit(main())
