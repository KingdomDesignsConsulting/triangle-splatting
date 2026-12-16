from controller import *
from types import SimpleNamespace
import torch
torch.set_num_threads(1)
binding=c.preflight(ROLE)
check_sources(binding)
horizon=c.module(c.BASE/'horizon.py')
rows=schedule()
for arm in SEALS:
    _,state=horizon.checkpoint(torch,source(arm),PINS[source(arm)])
    assert [len(q) for n,q,r in expected_sampler(state,rows)]==[250]
    for name,path in HISTORY.items():
        history=read(path)[3:4]
        assert list(expected_sampler(state,history))==list(expected_sampler(state,rows))
    for bad in [[], [dict(rows[0],camera='bad')],[dict(rows[0],iteration=3064)]]:
        try:list(expected_sampler(state,bad))
        except ValueError:pass
        else:raise AssertionError('Wrong sampler accepted')
    out=source(arm).parent
    _,final=horizon.checkpoint(torch,out/'resume_3065.pt')
    assert final['cameras']==next(expected_sampler(state,rows))[1]
    assert final['parameters']==state['parameters'] and final['scalars']==state['scalars']
    assert all(int(g["step"])==3062 for g in final["optimizer"]["state"].values())
    print(arm,PINS[source(arm)],rows[0]['camera'])
    del state,final
calls=[]
def training():
    x=torch.tensor([1.],requires_grad=True)
    triangles=SimpleNamespace(optimizer=torch.optim.Adam([x]))
    for r in rows:
        iteration=r['iteration']
        viewpoint_cam=SimpleNamespace(image_name=r['camera'])
        x.square().sum().backward()
        triangles.optimizer.step()
        triangles.optimizer.zero_grad(set_to_none=True)
with patch.object(torch.optim.Adam,'step',c.observe_adam(torch,calls,rows)):
    training()
assert calls==STEPS
print('PASS',calls,sha(SELF),sha(OBSERVER))
