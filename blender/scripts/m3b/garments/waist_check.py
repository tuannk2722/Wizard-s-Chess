"""Test the saved R3 scenes against R2 and measure the actual split into two legs."""
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).parent))
from source import NAMES,read_json,open_blend,triangles,world_vertices,write_json
from check import tree,checkpart
from rings import cuts


def measure(v,f,group,settings):
    ids,idx = np.unique(f[group==1].ravel(),return_inverse=True)
    points,faces = v[ids].astype(float),idx.reshape(-1,3)
    waist,knee = settings["seam"],settings["knee"]
    low,high = knee+1,waist-1.5
    # The enclosed space splits into two loops below the saddle.
    for _ in range(21):
        mid = (low+high)*.5
        contours = cuts(points,faces,mid)
        assert len(contours) in (1,2)
        if len(contours)==2:
            low = mid
        else:
            high = mid
    assert len(cuts(points,faces,low-.04))==2 and len(cuts(points,faces,high+.04))==1
    width = []
    for z in np.linspace(high+.15,waist-1.5,60):
        contour, = cuts(points,faces,z)
        width.append([float(np.ptp(contour[:,0])),float(np.ptp(contour[:,1])),float(z)])
    hip,depth,hip_z = max(width)
    ray_tree = tree(points,faces)
    hits = [ray_tree.ray_cast((0,y,knee),(0,0,1))[0] for y in np.arange(-12.,15.,.04)]
    apex = min(h[2] for h in hits if h is not None)
    return dict(seam=waist,inseam=float(high),rise=float(waist-high),max_width=hip,
                hip_depth=depth,hip_height=hip_z,ray_apex=apex)


def verify(out,name):
    prev=out.parent/"m3b-r2"
    old=np.load(prev/(name+"-figure.npz"))
    new=np.load(out/(name+"-figure.npz"))
    cloth=np.load(prev/(name+"-fabric.npz"))
    target=read_json(out/(name+"-profile.json"))
    objects=open_blend(out/(name+".blend"))
    a,b=[bpy.data.objects[name+"."+kind] for kind in ("figure","fabric")]
    result=dict(body=checkpart(a,new),cloth=checkpart(b,cloth))
    v,f=world_vertices(a)*1000,triangles(a.data)
    w,t=world_vertices(b)*1000,triangles(b.data)
    lock=np.ones(len(old["v"]),bool)
    ids=new["edit"]
    lock[ids[ids<len(lock)]]=False
    assert lock[old["v"][:,2]<=target["lower_bound"]].all()
    assert lock[old["waist"]].all()
    assert np.array_equal(old["f"][old["group"]!=1],f[new["group"]!=1])
    if old["uv"].size:
        assert np.array_equal(old["uv"][old["group"]!=1],new["uv"][new["group"]!=1])
    result["preserved_max_mm"]=float(abs(old["v"][lock]-v[:len(lock)][lock]).max())
    result["seam_max_mm"]=float(abs(v[new["waist"]]-w[cloth["waist"]]).max())
    skirt=tree(w,t)
    core=f[v[f,2].max(1)<target["seam"]-.002]
    result["intersections"]=len(tree(v,core).overlap(skirt))
    samples=v[ids]
    samples=samples[samples[:,2]<target["seam"]-1.5]
    gap=[skirt.find_nearest(p)[3] for p in samples]
    result.update(samples=len(gap),min_gap=min(gap),min_location=samples[np.argmin(gap)].tolist())
    result["r2"]=measure(old["v"],old["f"],old["group"],target)
    result["r3"]=measure(v,f,new["group"],target)
    print(name,result,flush=True)
    write_json(out/(name+"-qa.json"),result)
    counts = {o.name:len(triangles(o.data)) for o in objects}
    for obj in objects:
        for mat in obj.data.materials:
            if mat.use_nodes:
                mat.use_nodes=False
    bpy.ops.export_scene.gltf(filepath=str(out/(name+".glb")),export_format="GLB",use_visible=True,
                              export_cameras=False,export_animations=False,
                              export_image_format="NONE",export_texcoords=False)
    return counts


if __name__=="__main__":
    folder=Path(sys.argv[-1])
    write_json(folder/"mesh-counts.json",{n:verify(folder,n) for n in NAMES})
