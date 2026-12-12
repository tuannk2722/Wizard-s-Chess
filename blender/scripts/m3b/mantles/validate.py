"""Check actual R5 Blender scenes, neutral inputs and panel controls."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent))
from capture import pairs,inspect_mesh,mesh_data,open_blend,write_json,read_json
from surface import thickness


def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)


def study(out,n,body):
    objects=open_blend(out/(n+'.blend'))
    assert len(objects)==5
    counts={}
    for obj in objects:
        current=mesh_data(obj)
        counts[obj.name]=len(current['f'])
        if obj.name==n:
            continue
        src=np.load(out/(obj.name+'.npz'))
        for k in ('v','f','uv'):
            assert np.array_equal(src[k],current[k]),(obj.name,k)
    cape=bpy.data.objects[n]
    shape=mesh_data(cape)
    rest=dict(np.load(out/(n+'-rest.npz')))
    fit=dict(np.load(out/(n+'-clean.npz')))
    assert np.array_equal(rest['f'],shape['f'])
    assert np.array_equal(rest['uv'],shape['uv'])
    topo=inspect_mesh(cape.data)
    for key,value in read_json(out/'rest.json')[n].items():
        if key!='materials':
            assert topo[key]==value
    details=dict(topo=topo,states={})
    ids={side:np.load(out.parent/'m3b-r4'/(body+'-figure.npz'))[side+'hand']
         for side in ('L','R')}
    hand=mesh_data(bpy.data.objects[body+'.figure'])['v']
    paths=read_json(out.parent/'m3b-r4'/(body+'-joints.json'))
    # Use a stable sample of hand vertices and all ten fingertip centres.
    targets={side:np.vstack((hand[ids[side][::67]],np.array(paths[side]['paths'])[:,-1])) for side in ids}
    stages=['before','rest']
    if 'open' in fit:
        stages+=['left','right','half','open']
        keys=cape.data.shape_keys.key_blocks
        assert keys['Lift.L'].value==keys['Lift.R'].value==0.
    for mode in stages:
        if mode=='before':
            v=fit['baseline'].astype('f')
        else:
            required=fit['v']
            if 'open' in fit:
                l,r={'rest':(0,0),'left':(1,0),'right':(0,1),'half':(.5,.5),'open':(1,1)}[mode]
                keys['Lift.L'].value=l
                keys['Lift.R'].value=r
                required=fit['v']+np.where(fit['v'][:,0:1]>0,l,r)*(fit['open']-fit['v'])
            bpy.context.view_layer.update()
            ev=cape.evaluated_get(bpy.context.evaluated_depsgraph_get())
            v=mesh_data(ev)['v']
            assert np.max(abs(v-required))<.0001
        f=shape['f']
        cloth=tree(v,f)
        result={'bounds':[v.min(0).tolist(),v.max(0).tolist()]}
        result['back']=thickness(cloth,v)
        result['crossings']={}
        # Compute actual triangle overlaps with each of the four source surfaces.
        for part in ('figure','fabric','sleeveL','sleeveR'):
            orig=np.load(out/(body+'.'+part+'.npz'))
            other=tree(orig['v'],orig['f'])
            result['crossings'][part]=len(cloth.overlap(other))
            del other
        for side,points in targets.items():
            obstructed=[cloth.ray_cast(p,(0,-1,0),80.)[0] is not None for p in points]
            result[side]=dict(blocked=sum(obstructed),total=len(points),tips=sum(obstructed[-5:]))
        print(n,mode,result,flush=True)
        details['states'][mode]=result
        del cloth
    if 'open' in fit:
        keys['Lift.L'].value=keys['Lift.R'].value=0
        bpy.context.view_layer.update()
    write_json(out/(n+'-scene.json'),details)
    export_preview(out,n)
    return counts


def export_preview(out,n):
    # The flat-shaded cope produces 4.49M split positions per morph target.
    # Share normals on the disposable GLB only, keeping every actual triangle.
    if n=='bishop_cope':
        mesh=bpy.data.objects[n].data
        mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
        mesh.update()
    # Only a geometry QA export. No texture changes to the saved study.
    for mat in bpy.data.materials:
        if mat.use_nodes:
            mat.use_nodes=False
    bpy.ops.export_scene.gltf(filepath=str(out/(n+'.glb')),export_format='GLB',use_visible=True,
                              export_cameras=False,export_animations=False,export_image_format='NONE',
                              export_morph=True,export_morph_normal=False,export_texcoords=False)


if __name__=='__main__':
    out=Path(sys.argv[-1])
    if '--preview-cope' in sys.argv:
        open_blend(out/'bishop_cope.blend')
        export_preview(out,'bishop_cope')
    else:
        write_json(out/'mesh-counts.json',{n:study(out,n,b) for n,b in pairs.items()})
