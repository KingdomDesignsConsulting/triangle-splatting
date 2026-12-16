from pathlib import Path
import importlib.util, hashlib, random, json
ROOT=Path.cwd().resolve()
T=ROOT/'Testing/TS-T348_indoor_4000_screen'
def load(path,pin,name):
    import sys
    if path.resolve(strict=True)!=path or hashlib.sha256(path.read_bytes()).hexdigest()!=pin: raise ValueError('Module binding')
    spec=importlib.util.spec_from_file_location(name,path)
    x=importlib.util.module_from_spec(spec)
    sys.modules[name]=x
    spec.loader.exec_module(x)
    return x
t=load(T/'train/controller.py','44235b2b86a921a68c3f21d4ff3ac2b7a4add8ef01707f32010c6e2a70b96088','ts348')
ext=load(ROOT/'Testing/TS-T310_6k-continuation-protocol/extended_horizon.py','e505da6f8effbfc558262fe58c8997a4e5cdc225558b49b8da0ea27095e4ebb0','ts310')
c=t.c
sha,read,write,require,physical=c.sha,c.read,c.write,c.require,c.physical
AR=T/'train/kitchen-train-01'
SRC=AR/'training/resume_4000.pt'
SOURCE='e118027e855825dcd1ba61ecdaf4fead8c80ad912f656da8c2ea50b3b5a1de0f'
TRAIN='a8aab225826dcfe05e50a87e90f8eca1effa1154d209b2f18b743ce6a068eceb'
SCORE='3c20f7fcea2bf4df1249b10e2f07c0a473b4cab8112817b862a6e98d0acbae5f'
def original():
    import torch
    torch.set_num_threads(1)
    data,names,old=t.inputs('kitchen')
    ctl=read(AR/'controller-result.json')
    require(ctl['status']=='COMPLETED' and ctl['receipt_sha256']==TRAIN==sha(AR/'training-receipt.json'),'Training seal')
    r=read(AR/'training-receipt.json')
    require(r['status']=='PASS' and r['controller_sha256']==sha(t.SELF) and
        all(sha(AR/'training'/f)==s for f,s in r['files_sha256'].items()),'Training artifacts')
    score=T/'score/kitchen-score-01'
    require(sha(score/'score-receipt.json')==SCORE and read(score/'controller-result.json')['status']=='COMPLETED','Missing score')
    result=read(score/'score-receipt.json')
    require(result['training_receipt_sha256']==TRAIN and result['status']=='PASS' and result['quality']['passed'] is True
            and sum(v is True for v in result['quality']['checks'].values())==8
            and sha(score/'evaluation/evaluation.json')==result['evaluation_sha256'],'Quality evidence')
    h=c.module(t.HORIZON)
    side,state=h.checkpoint(torch,SRC,SOURCE)
    _,boundary=t.schedule(names)
    require(state['binding']==old and side['iteration']==4000 and side['population']==79719 and
        (state['cameras'],state['rng']['python'])==boundary[4000] and len(state['cameras'])==148 and
        len(state['optimizer']['state'])==6 and all(int(g['step'])==3996 for g in state['optimizer']['state'].values()),'Entry mismatch')
    refill=names.copy()
    random.Random(0).shuffle(refill)
    pending=state['cameras'].copy()
    rng=random.Random()
    rng.setstate(state['rng']['python'])
    flags={k:int(state['loop'][k]) for k in ext.LOOP_FLAGS}
    rows=[]
    for i in range(4001,6001):
        new=not pending
        if new:
            pending=refill.copy()
            if not flags['new_round'] and flags['removed_them']: flags.update(new_round=1,removed_them=0)
            else: flags['new_round']=0
        camera=pending.pop(rng.randrange(len(pending)))
        if i%1000==0: flags.update(new_round=0,removed_them=1)
        rows.append(dict(iteration=i,camera=camera,refill=new,pending=len(pending),queue_sha256=ext.canonical(pending),
                         rng_sha256=ext.canonical(rng.getstate()),flags=flags.copy(),adam_counter=i-i//1000,normal_weight=.0001 if i>5000 else 0.))
    require(next(r['iteration'] for r in rows if r['refill'])==4149,'Refill mismatch')
    return data,names,state,refill,rows
if __name__=='__main__':
    _,_,state,refill,rows=original()
    print('refill',ext.canonical(refill),'plan',ext.canonical(rows))
    for n in (4001,4148,4149,4150,5000,5001,6000): print(rows[n-4001])
