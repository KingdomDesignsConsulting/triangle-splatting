"""Read both sealed scores after independent completion. No GPU calls."""
from evaluate import *

def receipt(mode,name,pin):
    run=c.physical(folder(mode,name))
    result=read(run/'controller-result.json')
    r=read(run/'score-receipt.json')
    require(sha(run/'score-receipt.json')==pin==result['receipt_sha256']
            and result['status']=='COMPLETED' and r['status']=='PASS'
            and r['mode']==mode and r['run']==name and r['experiment_id']==t.ID
            and r['scorer_sha256']==sha(SELF) and r['trainer_sha256']==sha(TRAIN)
            and r['protocol_sha256']==sha(TOP/'PROTOCOL.md') and r['quality']==validate(run)
            and r['evaluation_sha256']==sha(run/'evaluation/evaluation.json')
            and r['plan_sha256']==sha(run/'plan.json') and r['lineage_sha256']==sha(run/'lineage.json'),
            'Score receipt mismatch')
    t.receipt(t.directory(mode,r['training_run']),mode,r['training_receipt_sha256'])
    require(read(run/'lineage.json')['training_receipt_sha256']==r['training_receipt_sha256'],'Wrong endpoint lineage')
    return r,read(run/'evaluation/evaluation.json')['checkpoints']['4000']['per_camera']

def compare():
    p=argparse.ArgumentParser()
    for role in t.COEF:
        p.add_argument('--'+role,required=True)
        p.add_argument('--'+role+'-sha256',required=True)
    a=p.parse_args()
    stock,x=receipt('stock',a.stock,a.stock_sha256)
    edge,y=receipt('edge',a.edge,a.edge_sha256)
    require(read(t.directory('edge',edge['training_run'])/'training-receipt.json')['stock_receipt_sha256']
            ==stock['training_receipt_sha256'],'Unmatched control')
    delta=e.compare_quality(x,y)
    delta['delta_direction']='edge 4000 minus contemporary stock 4000'
    out=HERE/(a.stock+'-vs-'+a.edge+'.json')
    write(out,dict(experiment_id=t.ID,stock_sha256=a.stock_sha256,edge_sha256=a.edge_sha256,
                   stock=stock['quality'],edge=edge['quality'],comparison=delta))
    print(out.name,sha(out))
if __name__=='__main__':compare()
