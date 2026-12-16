import importlib.util
from prepare import HERE,BASE,DIMS,sha,points,np,PlyData,json,put
loader=BASE/'Production/scene/colmap_loader.py'
spec=importlib.util.spec_from_file_location('colmap',loader)
co=importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)
result={}
for name in DIMS:
    scene=HERE/name
    split=json.loads((scene/'split.json').read_bytes())
    summary=json.loads((scene/'summary.json').read_bytes())
    folder=scene/'sparse/0'
    assert summary['model_hashes']=={f.name:sha(f) for f in folder.iterdir()}
    assert summary['split_sha256']==sha(scene/'split.json')
    train=[r for i,r in enumerate(split['images']) if i%8!=0]
    assert all(r['split']=='train' and r['sha256']==sha(scene/'images_2'/r['name']) for r in train)
    assert all(r['split']=='final' and 'sha256' not in r for r in split['images'][::8])
    cams=co.read_extrinsics_binary(folder/'images.bin')
    intr=co.read_intrinsics_binary(folder/'cameras.bin')
    assert list(intr)==[1] and intr[1].model=='PINHOLE'
    assert {i:c.name for i,c in cams.items()}=={r['image_id']:r['name'] for r in train}
    xyz,colors,errs=co.read_points3D_binary(folder/'points3D.bin')
    ply=PlyData.read(str(folder/'points3D.ply'))['vertex'].data
    assert len(xyz)==summary['points'] and np.isfinite(errs).all()
    for keys,arr in [('xyz',xyz.astype(np.float32)),(('red','green','blue'),colors)]:
        assert np.array_equal(arr,np.stack([ply[k] for k in keys],axis=1))
    unique_track_views=min(len(set(track[::2])) for _,_,_,track,_ in points((folder/'points3D.bin').read_bytes()))
    result[name]=dict(summary_sha256=sha(scene/'summary.json'),minimum_distinct_views_per_track=unique_track_views,
                      max_coordinate_abs=float(np.max(np.abs(xyz))),xyz_extent=np.ptp(xyz,axis=0).tolist(),
                      seed_triangles_with_dome=len(xyz)+int(.05*len(xyz)),points=len(xyz))
    print(name,result[name],flush=True)
    del cams
put(HERE/'readback.json',dict(status='PASS',scenes=result,loader_sha256=sha(loader)))
