"""TS349 Kitchen, three independently leased workers, launched via Testing/run.py."""
import argparse,fcntl,hashlib,json,os,re,shutil,signal,sys,time
from pathlib import Path
from datetime import datetime,timezone
from unittest.mock import patch
ROOT=Path.cwd().resolve()
TOP=ROOT/'Testing/TS-T349_kitchen_continuation'
HERE=TOP/'train'
SELF=HERE/'controller.py'
PROTO=TOP/'PROTOCOL.md'
PINS={HERE/'plan.py':'a610ce485fd50d8825be85008d31420c553e85320401864cb433b35a16a1e08a',
      HERE/'runtime.py':'af547a9e3b9c98881bbded7bc7973b17f0672f7f0802538179fbf6f8f4345df2',
      PROTO:'25c70770c52c0a7e0c1f24752e7deb63f341a36d0b1595b07eed0ed75192bd25',
      TOP/'GATE-DETAILS.md':'dd5f8fcf753393fa92b00140cdcd30d33e31024be223548dc0fba32eeb7bb1e8'}
if Path(__file__).resolve()!=SELF or not all(p.resolve(strict=True)==p and hashlib.sha256(p.read_bytes()).hexdigest()==v for p,v in PINS.items()):
    raise ValueError('TS349 dependencies')
sys.path.insert(0,str(HERE))
from plan import *
import runtime as rt
require(Path(rt.__file__)==HERE/'runtime.py' and Path(sys.modules['plan'].__file__)==HERE/'plan.py','Wrong imports')
ID='TS-T349'
BRIDGE=TOP/'bridge/bridge-review.json'
ELIGIBILITY=TOP/'verify/eligibility.json'
GO=TOP/'verify/smoke-go.json'
GEN=HERE/'rebind-01'
PLAN='7761c16551fb047dea3a69e0ee2ea623f38320d9af012a70507799ad7b4c4ebb'
def usage(_=None):
    total=0
    for root,dirs,files in os.walk(physical(TOP)):
        for name in dirs+files:
            path=Path(root)/name
            try:
                total+=physical(path).stat().st_size
            except FileNotFoundError:
                require(not path.is_symlink(),'Alias')
    require(total<c.CAP,'Campaign size exceeded')
    return total

def forecast(mode,producer=None):
    previous=read(AR/'training-receipt.json')['resources']
    rate=previous['segment_seconds']/1000
    peak=previous['rss_peak_bytes']
    if producer:
        r=producer['resources']
        peak=max(peak,r['rss_peak_bytes'])
        rate=max(rate,r['wall_seconds']/149)
    start,ends,limit=rt.WINDOWS[mode]
    seconds=60+1.5*rate*(ends[-1]-start)
    free=shutil.disk_usage(TOP).free
    used=usage()
    reserve={'producer':200,'cold':100,'full':300}[mode]*1024**2
    require(free>=rt.LIMIT and used+reserve<c.CAP and 0<peak<=rt.LIMIT and seconds<limit,'Resource forecast')
    return dict(free_bytes=free,charged_bytes=used,prior_peak_rss=peak,estimated_seconds=seconds,
                step_seconds=rate,worker_limit=limit,reserve_bytes=reserve)

def checked(path,pin,status):
    require(sha(path)==pin,'Changed review '+path.name)
    obj=read(path)
    require(obj['experiment_id']==ID and obj['scene']=='kitchen' and obj['status']==status,'Review not approved')
    return obj

def approvals(bridge,eligibility):
    b=checked(BRIDGE,bridge,'PASS')
    q=checked(ELIGIBILITY,eligibility,'GO')
    require(all(v['source_sha256']==SOURCE and v['training_receipt_sha256']==TRAIN for v in (b,q))
        and b['controller_sha256']==sha(TOP/'bridge/controller.py') and b['reader_sha256']==sha(TOP/'bridge/compare.py')
        and b['identical_keep_mask'] is True and b['protocol_sha256']==sha(PROTO) and b['optimizer_calls']==[0,1] and b['all_exact'] is True and q['score_receipt_sha256']==SCORE,'Missing lineage approval')
    for role in ('replay','skip','call'):
        name=b['runs'][role]
        require(re.fullmatch(role+r'-[0-9]{2}',name),'Unexpected bridge arm')
        folder=TOP/'bridge'/name
        r=checked(folder/'training-receipt.json',b['receipts'][role],'PASS')
        ctl=read(folder/'controller-result.json')
        require(r['role']==role and r['run']==name and ctl['status']=='COMPLETED'
             and ctl['receipt_sha256']==b['receipts'][role] and r['resources']['rss_peak_bytes']<=rt.LIMIT
             and all(sha(folder/'training'/f)==v for f,v in r['files_sha256'].items()),'Bridge seal')

def inputs():
    data,names,state,refill,rows=original()
    require(ext.canonical(rows)==PLAN,'Sampler drift')
    return (data,names,rt.projected(state['binding']),refill,rows),state

def project():
    import torch
    bridge,elig=os.environ['TS349_BRIDGE_PIN'],os.environ['TS349_ELIGIBILITY_PIN']
    approvals(bridge,elig)
    prepared,state=inputs()
    forecast_doc=forecast('producer')
    GEN.mkdir()
    store=GEN/'generations'
    store.mkdir()
    write(GEN/'plan.json',dict(controller_sha256=sha(SELF),binding=prepared[2],source_sha256=SOURCE,
          sampler_sha256=PLAN,bridge_sha256=bridge,eligibility_sha256=elig,forecast=forecast_doc))
    plan_pin=sha(GEN/'plan.json')
    ident=dict(source_sha256=SOURCE,campaign_sha256=plan_pin)
    def writer(p):
        with p.open('xb') as stream:
            torch.save(dict(state,binding=prepared[2]),stream)
        write(p.with_suffix('.json'),dict(iteration=4000,resumable=True,bytes=p.stat().st_size,sha256=sha(p),population=79719))
    seal=rt.ATOMIC.publish(store,4000,binding=ident,writer=writer)
    seal=rt.ATOMIC.verify_exact(store,4000,binding=ident,manifest_sha256=seal.manifest_sha256)
    h=c.module(t.HORIZON)
    _,loaded=h.checkpoint(torch,seal.payload,seal.payload_sha256)
    require(h.exact(torch,loaded,dict(state,binding=prepared[2])),'Rebinding altered payload')
    write(GEN/'campaign.json',dict(status='PASS',experiment_id=ID,scene='kitchen',manifest_sha256=seal.manifest_sha256,
            payload_sha256=seal.payload_sha256,plan_sha256=plan_pin,controller_sha256=sha(SELF),source_sha256=SOURCE))
    print('Verified rebind',sha(GEN/'campaign.json'))

def receipt(mode,name,pin,campaign):
    require(re.fullmatch(mode+r'-train-[0-9]{2}',name),'Invalid preceding arm')
    run=physical(HERE/name)
    r=checked(run/'training-receipt.json',pin,'PASS')
    ctrl=read(run/'controller-result.json')
    require(ctrl['status']=='COMPLETED' and ctrl['receipt_sha256']==pin and r['controller_sha256']==sha(SELF)
        and r['campaign_sha256']==campaign and r['mode']==mode and r['run']==name
        and r['resources']['rss_peak_bytes']<=rt.LIMIT and all(sha(run/'training'/f)==v for f,v in r['files_sha256'].items()),
        'Predecessor identity')
    return run,r

def context(mode):
    import torch
    campaign=os.environ['TS349_CAMPAIGN_PIN']
    manifest=checked(GEN/'campaign.json',campaign,'PASS')
    require(manifest['controller_sha256']==sha(SELF) and manifest['source_sha256']==SOURCE
        and manifest['plan_sha256']==sha(GEN/'plan.json'),'Campaign identity')
    doc=read(GEN/'plan.json')
    approvals(doc['bridge_sha256'],doc['eligibility_sha256'])
    prepared,state=inputs()
    require(doc['binding']==prepared[2] and doc['sampler_sha256']==PLAN,'Binding changed')
    seal=rt.ATOMIC.verify_exact(GEN/'generations',4000,
        binding=dict(source_sha256=SOURCE,campaign_sha256=manifest['plan_sha256']),manifest_sha256=manifest['manifest_sha256'])
    h=c.module(t.HORIZON)
    path,pin=seal.payload,seal.payload_sha256
    _,loaded=h.checkpoint(torch,path,pin)
    require(pin==manifest['payload_sha256'] and h.exact(torch,loaded,dict(state,binding=prepared[2])),'Rebound state differs')
    generation=dict(source_sha256=pin,campaign_sha256=campaign)
    producer=r=None
    prior={}
    if mode!='producer':
        producer_pin=os.environ['TS349_PRODUCER_PIN']
        producer,r=receipt('producer',os.environ['TS349_PRODUCER_RUN'],producer_pin,campaign)
        prior.update(producer_receipt_sha256=producer_pin,producer_run=producer.name)
        boundary=rt.ATOMIC.verify_exact(producer/'training/generations',4148,binding=generation,
              manifest_sha256=r['atomic']['manifest_sha256'])
        require(boundary.payload_sha256==r['atomic']['payload_sha256'],'Changed live generation')
        path,pin=boundary.payload,boundary.payload_sha256
        rt.snapshot(torch,path,pin,prepared[2],prepared[-1][147])
        if mode=='full':
            approval=os.environ['TS349_SMOKE_PIN']
            go=checked(GO,approval,'GO')
            require(go['campaign_sha256']==campaign and go['controller_sha256']==sha(SELF)
                and all(go[k]==v for k,v in prior.items()),'Wrong smoke approval')
            cold,s=receipt('cold',go['cold_run'],go['cold_receipt_sha256'],campaign)
            require(s['producer_receipt_sha256']==producer_pin and s['source_sha256']==pin,'Cold predecessor')
            prior.update(cold_receipt_sha256=go['cold_receipt_sha256'],cold_run=cold.name,smoke_sha256=approval)
            path=producer/'training/resume_4149.pt'
            pin=r['files_sha256'][path.name]
            rt.snapshot(torch,path,pin,prepared[2],prepared[-1][148])
    return prepared,path,pin,generation,producer,prior,forecast(mode,r)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=['project','train','_train','rehearse'])
    p.add_argument('--run')
    p.add_argument('--role')
    p.add_argument('--lock-fd',type=int)
    p.add_argument('--calm',type=Path)
    a=p.parse_args()
    require(sha(SELF)==os.environ.get('TS349_TRAIN_PIN') and not any(k.startswith('TRIANGLE_') for k in os.environ),'Launch identity')
    if a.phase=='project':
        project()
        return
    dry=a.phase=='rehearse'
    mode=a.run.split('-')[0]
    require(mode in rt.WINDOWS and re.fullmatch(mode+('-dry-' if dry else '-train-')+r'[0-9]{2}',a.run),'Attempt name')
    run=physical(HERE)/a.run
    t.monitor_setup()
    if a.phase=='_train':
        require(a.role==mode and a.lock_fd is not None and os.path.samestat(os.fstat(a.lock_fd),physical(c.LOCK).stat())
                and physical(a.calm).parent==physical(run)/'calm','Worker lease')
        fcntl.flock(a.lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        c.calm_check(read(a.calm),datetime.now(timezone.utc))
        prepared,path,pin,generation,_,_,_=context(mode)
        rt.run_job(run,mode,a.calm,prepared,path,pin,generation)
        return
    run.mkdir()
    (run/'cache').mkdir()
    (run/'calm').mkdir()
    os.environ.update({k:str(run/'cache') for k in t.CACHE})
    readiness=c.module(c.READINESS)
    if dry:
        try:
            readiness.observe(run,0,mode,0)
        except TimeoutError as err:
            require('No usable GPU window' in str(err),'Wrong readiness check')
        else:
            raise AssertionError('Expired readiness accepted')
        prepared,state=inputs()
        del state
        try:
            rt.run_job(run,mode,PROTO,prepared,None,None,None,dry=True)
        except t.Stop:
            write(run/'dry.json',dict(status='PASS',mode=mode,controller_sha256=sha(SELF),sampler_sha256=PLAN,
                runtime_sha256=sha(run/'training/protocol.json'),forecast=forecast(mode),stop='Before GPU, no projected payload'))
            print('CPU rehearsal PASS',mode,sha(run/'dry.json'))
            return
        raise AssertionError('No gate')
    started=time.monotonic()
    a.role=mode
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGALRM):
        signal.signal(sig,c.interrupted)
    result=dict(experiment_id=ID,scene='kitchen',mode=mode,run=a.run,status='INCOMPLETE')
    try:
        prepared,path,pin,generation,producer,prior,budget=context(mode)
        write(run/'forecast.json',budget)
        with physical(c.LOCK).open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            signal.alarm(500)
            try:
                calm=readiness.observe(run,time.time()+500,mode,0)
            finally:
                signal.alarm(0)
            before=time.monotonic()
            with patch.object(c,'HERE',HERE),patch.object(c,'usage',usage),patch.dict(c.BUDGET,train=rt.WINDOWS[mode][2]):
                c.run_worker(a,run,calm,lock)
            result['worker_seconds']=time.monotonic()-before
        evidence=rt.verify(run,mode,calm,prepared,pin,generation,producer)
        record=dict(experiment_id=ID,scene='kitchen',mode=mode,run=a.run,status='PASS',source_sha256=pin,
             controller_sha256=sha(SELF),protocol_sha256=sha(PROTO),readiness_sha256=sha(c.READINESS),
             campaign_sha256=generation['campaign_sha256'],summary_sha256=t.SCENES['kitchen'],
             split_sha256=prepared[2]['split_sha256'],forecast_sha256=sha(run/'forecast.json'),**prior,**evidence)
        write(run/'training-receipt.json',record)
        result.update(status='COMPLETED',receipt_sha256=sha(run/'training-receipt.json'),charged_bytes=usage())
    except (TimeoutError,BlockingIOError) as err:
        result.update(reason=str(err),status='INCOMPLETE' if (run/'training/gpu_gate.json').exists()
                and read(run/'training/gpu_gate.json')['passed'] else 'DEFERRED')
        raise
    finally:
        result.update(elapsed_seconds=time.monotonic()-started)
        write(run/'controller-result.json',result)
        print(json.dumps(result),flush=True)

if __name__=='__main__':
    main()

