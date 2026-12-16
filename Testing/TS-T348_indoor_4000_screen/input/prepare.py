"""CPU-only published indoor scene filtering. Never open reserved photographs."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import struct
import sys
import numpy as np
from PIL import Image
from plyfile import PlyData, PlyElement

BASE=Path.cwd().resolve()
HERE=BASE/'Testing/TS-T348_indoor_4000_screen/input'
ROOT=BASE.parent/'splat-apple/Scenes/360_v2'
DIMS={'counter':(240,1558,1038),'kitchen':(279,1558,1039),'room':(311,1557,1038)}
OBS=np.dtype([('xy','<f8',(2,)),('id','<i8')])
U64=struct.Struct('<Q')
POSE=struct.Struct('<i7di')
POINT=struct.Struct('<QdddBBBdQ')
def require(ok,why):
    if not ok:
        raise ValueError(why)
def sha(p):
    require(p.resolve(strict=True)==p and p.is_file(),'alias')
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def put(path, data):
    with path.open('x') as stream:
        json.dump(data,stream,indent=2,allow_nan=False)
        stream.write('\n')
def parse_images(data):
    n,=U64.unpack_from(data)
    off=8
    images={}
    for i in range(n):
        start=off
        iid,*pose,camera=POSE.unpack_from(data,off)
        require(camera==1 and iid not in images and np.isfinite(pose).all() and
                abs(np.linalg.norm(pose[:4])-1)<1e-6,'Bad camera')
        off+=POSE.size
        end=data.index(b'\0',off)
        name=data[off:end].decode('ascii')
        require(Path(name).name==name and name.endswith('.JPG'),'Bad filename')
        count,=U64.unpack_from(data,end+1)
        off=end+9
        obs=np.frombuffer(data,OBS,count,off).copy()
        require(np.isfinite(obs['xy']).all(),'Nonfinite observations')
        images[iid]=(name,data[start:off],obs)
        off+=count*OBS.itemsize
    require(off==len(data) and len(images)==n,'Bad image table')
    return images
def points(data):
    total,=U64.unpack_from(data)
    off=8
    for i in range(total):
        start=off
        pid,x,y,z,r,g,b,error,n=POINT.unpack_from(data,off)
        off+=POINT.size
        track=struct.unpack_from('<'+str(2*n)+'i',data,off)
        off+=n*8
        yield pid,(x,y,z),(r,g,b),track,data[start:off]
    require(off==len(data),'Point read length')
def build(scene):
    source=ROOT/scene
    sparse=source/'sparse/0'
    n,w,h=DIMS[scene]
    original={f:sha(sparse/f) for f in ['cameras.bin','images.bin','points3D.bin']}
    nc,cid,model,cw,ch,fx,fy,cx,cy=struct.unpack('<QiiQQ4d',(sparse/'cameras.bin').read_bytes())
    require((nc,cid,model)==(1,1,1) and fx>0 and fy>0 and (cx,cy)==(cw/2,ch/2),'PINHOLE')
    images=parse_images((sparse/'images.bin').read_bytes())
    ordered=sorted(images,key=lambda i:images[i][0])
    names=[images[i][0] for i in ordered]
    require(len(set(names))==len(images)==n and set(names)=={p.name for p in (source/'images_2').iterdir()},'Image inventory')
    reserved=set(ordered[::8])
    train=set(ordered)-reserved
    rows=[]
    for k,i in enumerate(ordered):
        row=dict(capture_index=k,image_id=i,name=images[i][0],split='train' if i in train else 'final',dimensions=[w,h])
        rows.append(row)
    training=[Path(r['name']).stem for r in rows if r['split']=='train']
    views=[training[i*(len(training)-1)//11] for i in range(12)]
    require(len(set(views))==12,'Development views')
    pids=set()
    xyz=[]
    rgb=[]
    chunks=[]
    seen=set()
    repeated_camera_tracks=0
    discarded=0
    links=0
    for pid,position,color,track,raw in points((sparse/'points3D.bin').read_bytes()):
        ids=track[::2]
        require(pid not in seen and len(ids)>=2 and set(ids)<=images.keys(),'Unknown point or track')
        seen.add(pid)
        if not train.issuperset(ids):
            discarded+=1
            continue
        require(len(set(zip(ids,track[1::2])))==len(ids),'Repeated observation')
        repeated_camera_tracks+=int(len(set(ids))<len(ids))
        for iid,index in zip(ids,track[1::2],strict=True):
            obs=images[iid][2]['id']
            require(0<=index<len(obs) and obs[index]==pid,'Broken track')
        links+=len(ids)
        pids.add(pid)
        chunks.append(raw)
        xyz.append(position)
        rgb.append(color)
    require(len(pids)>=1000 and len(pids)+discarded==len(seen) and np.isfinite(xyz).all(),'Sparse cloud')
    output=HERE/scene
    temp=HERE/(scene+'-stage')
    require(not output.exists() and not output.is_symlink(),'Existing dataset')
    temp.mkdir()
    photos=temp/'images_2'
    photos.mkdir()
    model=temp/'sparse/0'
    model.mkdir(parents=True)
    shutil.copyfile(sparse/'cameras.bin',model/'cameras.bin')
    with (model/'points3D.bin').open('xb') as f:
        f.write(U64.pack(len(pids)))
        f.writelines(chunks)
    valid=np.array(sorted(pids),dtype=np.int64)
    with (model/'images.bin').open('xb') as f:
        f.write(U64.pack(len(train)))
        for iid,(name,head,obs) in images.items():
            if iid not in train:
                continue
            ids=obs['id']
            ids[~np.isin(ids,valid,kind='sort')]=-1
            f.write(head)
            f.write(obs.tobytes())
    vertex=np.zeros(len(pids),dtype=[(c,'<f4') for c in ('x','y','z','nx','ny','nz')]+[(c,'u1') for c in ('red','green','blue')])
    for key,values in zip(('x','y','z','red','green','blue'),[*np.array(xyz).T,*np.array(rgb).T],strict=True):
        vertex[key]=values
    PlyData([PlyElement.describe(vertex,'vertex')],text=False,byte_order='<').write(str(model/'points3D.ply'))
    check=parse_images((model/'images.bin').read_bytes())
    require(set(check)==train and sum(np.count_nonzero(o['id']!=-1) for _,_,o in check.values())==links,'Unexpected references')
    support=[]
    for i,(name,header,obs) in check.items():
        require((name,header)==images[i][:2],'Changed pose')
        support.append(int(np.count_nonzero(obs['id']!=-1)))
    require(min(support)>0,'Unobserved view')
    for j,(pid,pos,col,track,raw) in enumerate(points((model/'points3D.bin').read_bytes())):
        require(raw==chunks[j] and all(check[i][2]['id'][k]==pid for i,k in zip(track[::2],track[1::2],strict=True)),'Bad output link')
    require(j+1==len(pids) and np.array_equal(PlyData.read(str(model/'points3D.ply'))['vertex'].data,vertex),'Bad output cloud')
    for r in rows:
        if r['split']!='train':
            continue
        src=source/'images_2'/r['name']
        dst=photos/r['name']
        r['sha256']=sha(src)
        shutil.copyfile(src,dst)
        with Image.open(dst) as photo:
            require(photo.size==(w,h) and photo.mode=='RGB','Unexpected photo')
            photo.verify()
        require(sha(dst)==r['sha256'] and dst.stat().st_nlink==1,'Training copy')
    require(set(names)=={p.name for p in photos.iterdir()}|{images[i][0] for i in reserved}
            and len(list(photos.iterdir()))==len(train),'Train-only images')
    require(all(sha(sparse/f)==v for f,v in original.items()),'Changed sparse input')
    split=dict(schema=1,status='PASS',scene=scene,images=rows,counts=dict(train=len(train),final=len(reserved)),
               development=views,training_variant='images_2',training_resolution_factor=2,
               algorithm='Lexical filename rank modulo eight equals zero reserved. Development indices floor(i*(train_count-1)/11).')
    put(temp/'split.json',split)
    summary=dict(status='PASS',scene=scene,registered=len(check),points=len(pids),training_dimensions=[round(w/2),round(h/2)],
                 model_hashes={p.name:sha(p) for p in sorted(model.iterdir())},split_sha256=sha(temp/'split.json'),
                 prepare_sha256=sha(Path(__file__)),source='Mip-NeRF 360 published 360_v2/'+scene,
                 source_model_hashes=original,source_points=len(seen),excluded_tracks_touching_reserved=discarded,
                 retained_tracks_with_repeated_camera=repeated_camera_tracks,retained_observations=links,minimum_view_support=min(support),calibration='PINHOLE',
                 provenance='Published all-view poses, coordinates and colors. Retain only tracks observed exclusively by training cameras. Development screen only.',
                 independent_holdout=False)
    put(temp/'summary.json',summary)
    temp.rename(output)
    print(scene,summary['registered'],len(pids),discarded,min(support),sha(output/'split.json'),sha(output/'summary.json'),flush=True)
if __name__=='__main__':
    require(HERE.resolve()==HERE and Path(__file__).resolve()==HERE/'prepare.py','Unexpected path')
    for scene in sys.argv[1:]:
        build(scene)
