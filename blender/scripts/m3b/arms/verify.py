"""Independent local intersections, clearances and range probes in mm."""
from pathlib import Path
import sys
import numpy as np
import bpy
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'garments'))
from source import NAMES,open_blend,triangles,read_json,write_json
from check import checkpart,tree
from rings import cuts


sys.path.insert(0,str(Path(__file__).parent))
from sections import lift,settings,landmarks


def proxy(s,side,v,w,arm,outer,skirt,sleeve):
    # Sample rigid rotations of measured mesh points about each joint.
    # Tests outside the bend zone do not model cloth or skin deformation.
    m=np.array(s['frame'])
    W=np.array(s['W'])
    E=np.array(s['elbow'])
    C=np.array(s['center'])
    z=m[:,2]
    x=m[:,0]
    S=np.array(s['shoulder'])
    results={}
    for key,pivot,axis,angles,cloth,offset in [
        ('raise',S,np.cross(z,[0,0,1]),[5,15,30],True,2.),
        ('bend',E,np.cross(z,x),[10,30,60],True,1.5),
        ('wrist',C,z,[-45,-20,20,45],False,0.)]:
        if key=='raise' and abs(z[2])<.2:
            axis=[0,-1 if side=='L' else 1,0]
        pts=v[arm]
        if cloth:
            pts=np.vstack((pts,w))
        limit=s['start']+offset if key=='raise' else (pivot-W)@z+offset
        active=(pts-W)@z>limit
        origin=(np.arange(len(pts))>=len(arm))[active]
        pts=pts[active]
        # Cast swept segments, not just final pose samples.
        stride=max(len(pts)//1300,1)
        pts=pts[::stride]
        origin=origin[::stride]
        counts=[]
        contacts=[]
        objects=[outer,skirt] if cloth else [outer,skirt,sleeve]
        last=0
        for angle in angles:
            if key=='wrist':
                last=0
            def pose(degrees):
                rot=np.array(Matrix.Rotation(np.deg2rad(degrees),3,Vector(axis)))
                return (pts-pivot)@rot.T+pivot
            before=pose(last)
            hits=set()
            for degrees in np.linspace(last,angle,int(abs(angle-last)/5)+1)[1:]:
                after=pose(degrees)
                for i,(p,d) in enumerate(zip(before,after-before)):
                    vec=Vector(d)
                    if vec.length<=1.e-6:
                        continue
                    for label,obj in zip(('body','skirt','sleeve'),objects):
                        hit=obj.ray_cast(p,vec.normalized(),vec.length)[0]
                        if hit is not None:
                            hits.add(i)
                            if len(contacts)<5:
                                contacts.append([float(degrees),'sleeve' if origin[i] else 'arm',label,list(hit),float((pts[i]-pivot)@z)])
                before=after
            counts.append([angle,len(hits)])
            last=angle
        results[key]=dict(samples=len(pts),hits=counts,contact=contacts)
    return results


def separation(bvh,side,pit):
    x,y,z=pit
    sign=1 if side=='L' else -1
    # Find the highest gap visible on the frontal projection within the local band.
    for h in np.arange(z+9,z-5,-.10):
        clear=[]
        for a in np.arange(x-1.2,x+1.2,.08):
            if bvh.ray_cast((a*sign,-30,h),(0,1,0),65)[0] is None:
                clear.append(a)
        if len(clear)>=3:
            return round(float(h),2)
    return None


def extra_checks(out,n,data,v,f,info):
    raw=dict(np.load(out.parent/'m3b-r3'/(n+'-figure.npz')))
    old=raw['v'].astype(float)
    modified=old.copy()
    lift(modified,n,raw["f"])
    fixed=tree(old,raw['f'])
    cloth=dict(np.load(out.parent/'m3b-r2'/(n+'-fabric.npz')))
    skirt=tree(cloth['v'],cloth['f'])
    scores={}
    for side in 'LR':
        d=dict(np.load(out/(n+'-sleeve'+side+'.npz')))
        w,t=d['v'],d['f']
        s=info[side]
        s['shoulder']=landmarks(out,n,side)[0]*[1 if side=='L' else -1,1,1]
        prior=d['prior']
        mask=prior<len(old)
        assert np.max(abs(w[mask]-modified[prior[mask]]))<.0001
        pit=settings[n][:3]
        joined=tree(np.vstack((v,w)),np.vstack((f,t+len(v))))
        region=dict(before=separation(fixed,side,pit),after=separation(joined,side,pit))
        scores[side]=region
        del joined
    ids=data['prior']
    mask=ids<len(old)
    assert np.max(abs(v[mask]-modified[ids[mask]]))<.0001
    assert np.array_equal(v[data['waist']],raw['v'][raw['waist']])
    # Hands can extend below the waist; compare kept vertices in the locked zone.
    lowmask=mask.copy()
    lowmask[mask]=old[ids[mask],2]<=old[raw['waist'],2].max()
    assert np.array_equal(v[lowmask],raw['v'][ids[lowmask]])
    assert np.array_equal(v[data["edit"]],raw["v"][raw["edit"]])
    return scores,skirt


def inspect(out,n):
    data=dict(np.load(out/(n+'-figure.npz')))
    info=read_json(out/(n+'-joints.json'))
    v,f=data['v'],data['f']
    scores,skirt=extra_checks(out,n,data,v,f,info)
    for side in 'LR':
        d=dict(np.load(out/(n+'-sleeve'+side+'.npz')))
        w,t=d['v'],d['f']
        s=info[side]; W=np.array(s['W']); m=np.array(s['frame'])
        pv=(v-W)@m
        pw=(w-W)@m
        root=data[side+'root']
        arm=data[side+'arm']
        part=np.zeros(len(v),bool)
        part[arm]=1
        related=part[f].all(1)
        fa=f[related]
        A=tree(v,fa)
        B=tree(w,t)
        def loc(p):
            return np.round(p,2).tolist()
        def self_hits(bvh,tris,points):
            pairs=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(tris[i]) & set(tris[j])]
            return [len(pairs),[loc(points[tris[i]].mean(0)) for i,j in pairs[:1]]]
        aa=self_hits(A,fa,pv)
        bb=self_hits(B,t,pw)
        near=f[~related & (v[f,0].mean(1)*(1 if side=='L' else -1)>3)]
        outer=tree(v,near)
        across=[(i,j) for i,j in A.overlap(outer) if not set(fa[i]) & set(near[j])]
        u=d[side+'root']
        common=dict(zip(u,root))
        def crossing(bvh,tris):
            return [(i,j) for i,j in bvh.overlap(B)
                    if not set(tris[i]) & {common.get(x,-1) for x in t[j]}]
        both=crossing(A,fa)
        base=crossing(outer,near)
        gap_verts=arm[(pv[arm,2]>s['start']+1)&(pv[arm,2]<1)]
        distances=[B.find_nearest(x)[3] for x in v[gap_verts]]
        hand=(v-np.array(s['center']))@np.array(s['basis'])/s['scales']
        loops=cuts(hand,fa,6.90)
        gaps=[np.linalg.norm(a[:,None]-b[None,:],axis=2).min() for j,a in enumerate(loops) for b in loops[:j]]
        probes=proxy(s,side,v,w,arm,outer,skirt,B)
        score=scores[side]
        score.update(self_arm=aa[0],self_sleeve=bb[0],arm_body=len(across),sleeve_body=len(base),
                     arm_sleeve=len(both),arm_fabric=len(A.overlap(skirt)),sleeve_fabric=len(B.overlap(skirt)),
                     seam=float(np.max(abs(w[u]-v[root]))),seam_count=len(u),lip_count=len(d[side+'lip']),
                     minimum=float(min(distances)),samples=len(distances),digits=len(loops),
                     digit_gap=float(min(gaps)*min(s['scales'][:2])),probe=probes)
        print(n,side,score,flush=True)
    return scores


def saved(out,n):
    objects=open_blend(out/(n+'.blend'))
    report={}
    counts={}
    for obj in objects:
        kind=obj.name.split('.')[-1]
        src=out.parent/'m3b-r2' if kind=='fabric' else out
        data=dict(np.load(src/(n+'-'+kind+'.npz')))
        results=checkpart(obj,data)
        counts[obj.name]=results['faces']
        edges=len(obj.data.edges)
        results['euler']=len(obj.data.vertices)-edges+len(obj.data.polygons)
        report[kind]=results
    report['joints']=inspect(out,n)
    write_json(out/(n+'-qa.json'),report)
    for mat in bpy.data.materials:
        if mat.use_nodes:
            mat.use_nodes=False
    bpy.ops.export_scene.gltf(filepath=str(out/(n+'.glb')),export_format='GLB',use_visible=True,
                              export_cameras=False,export_animations=False,export_image_format='NONE',
                              export_texcoords=False)
    return counts


if __name__=='__main__':
    out=Path(sys.argv[-1])
    write_json(out/'mesh-counts.json',{n:saved(out,n) for n in NAMES})
