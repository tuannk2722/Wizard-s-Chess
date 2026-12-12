"""Separate throne studies retaining the original Basis, UVs and packed maps."""
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from capture_seats import names,mesh_data,open_blend,write_json,read_json,inspect_mesh
from patches import unfold
from scene import material,shot,save
from surface import intersect

out=Path(sys.argv[-1])
(out/'views').mkdir(exist_ok=True)

def guide(collection,label,v,f,rgb):
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata((v*.001).tolist(),[],f.tolist())
    mesh.update()
    mesh.materials.append(material(label,rgb))
    obj=bpy.data.objects.new(label,mesh)
    collection.objects.link(obj)
    obj.display_type='WIRE'
    obj.hide_render=True
    obj.hide_set(True)
    return obj

def build(name):
    chair=name+'_throne'
    src=np.load(out/(chair+'.npz'))
    original=read_json(out/'surface.json')[name]
    obj,=open_blend(out.parent/'m3b/rest'/(chair+'.blend'))
    assert np.array_equal(mesh_data(obj)['v'],src['v'])
    delta=unfold(src,original['pairs'])
    basis=obj.shape_key_add(name='Basis')
    key=obj.shape_key_add(name='R8 Surface')
    co=np.empty_like(src['v'])
    basis.data.foreach_get('co',co.ravel())
    inv=np.linalg.inv(np.asarray(obj.matrix_world)[:3,:3])
    key.data.foreach_set('co',(co+delta@inv.T/1000).astype('f').ravel())
    key.value=1.
    if not obj.data.materials:
        obj.data.materials.append(material('Ivory study',(.68,.54,.35)))
    scene=bpy.context.scene
    scene.name='R8 | '+chair
    col=bpy.data.collections.new('R8 | Gauges (toggle eyes)')
    scene.collection.children.link(col)
    gauges=np.load(out/(name+'-gauge.npz'))
    guide(col,'R8 Hip',gauges['v'],gauges['f'],(.05,.55,.45))
    for side in 'LR':
        guide(col,'R8 Leg '+side,gauges[side],gauges[side+'f'],(.2,.43,.71))
        if name=='queen':
            hand=np.load(out/('palm'+side+'.npz'))
            guide(col,'R8 Hand '+side,hand['v'],hand['f'],(.95,.5,.12))
    h=float(src['v'][:,2].max())
    center=(0,1,h*.5)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_start=.00001
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            rv=space.region_3d
            rv.view_location=Vector(center)*.001
            rv.view_distance=h*.00192
            rv.view_rotation=Vector((-.68,1,-.47)).to_track_quat('-Z','Y')
            rv.view_perspective='ORTHO'
    bpy.context.view_layer.update()
    save(out,chair)
    open_blend(out/(chair+'.blend'))
    obj=bpy.data.objects[chair]
    base=mesh_data(obj)
    for k in ['v','f','uv']:
        assert np.array_equal(base[k],src[k]),k
    evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    current=mesh_data(evaluated)
    assert np.array_equal(current['uv'],src['uv'])
    assert np.array_equal(current['f'],src['f'])
    assert abs(current['v']-src['v']-delta).max()<.00002
    v,ids=np.unique(current['v'],axis=0,return_inverse=True)
    assert len(v)==original['unique']
    faces=ids.reshape(-1)[src['f']]
    hits=intersect(v,faces)
    stats=inspect_mesh(obj.data)
    stats.update(self_pairs=hits,points=int(np.sum((delta!=0).any(1))),
        patch_mm=float(np.linalg.norm(current['v']-src['v'],axis=1).max()),
        images=[i.name for i in bpy.data.images if i.packed_file])
    print(name,stats,flush=True)
    np.save(out/(name+'-saved.npy'),current['v'])
    for tag,angle,span in [('front',(0,-1,0),1.12),('back',(0,1,0),1.12),
                           ('angle',(.67,-1,.54),1.35),('top',(0,0,1),.85),('base',(0,0,-1),.88)]:
        shot(out,name+'-'+tag,center,angle,h*span,neutral=True)
    checks=list(bpy.data.collections['R8 | Gauges (toggle eyes)'].objects)
    for q in checks:
        q.display_type='SOLID'
        q.hide_set(False)
        q.hide_render=False
    shot(out,name+'-fit',(0,-6,h*.47),(.65,-1,.68),h*1.42)
    shot(out,name+'-seat',(0,-6,h*.37),(0,-1,.81),h*.89)
    if name=='queen':
        shot(out,'queen-hands',(0,13,61),(.33,-.78,.58),40)
    for q in checks:
        q.hide_set(True)
        q.hide_render=True
    return stats

def preview(name):
    chair=name+'_throne'
    open_blend(out/(chair+'.blend'))
    obj=bpy.data.objects[chair]
    for material_slot in obj.data.materials:
        if material_slot.node_tree:
            print([(n.image.name,n.interpolation,n.extension) for n in material_slot.node_tree.nodes
                   if n.type=='TEX_IMAGE' and n.image],flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    # Bake only the evaluated preview in memory. The saved .blend retains the keys.
    bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    assert np.array_equal(mesh_data(obj)['v'],np.load(out/(name+'-saved.npy')))
    bpy.ops.export_scene.gltf(filepath=str(out/(chair+'.glb')),export_format='GLB',
        use_selection=True,export_animations=False,export_cameras=False,
        export_tangents=name=='king',export_image_format='AUTO')

if '--preview-only' not in sys.argv:
    report={}
    for name in names:
        report[name+'_throne']=build(name)
        write_json(out/'topology.json',report)
    write_json(out/'mesh-counts.json',{k:{k:v['faces']} for k,v in report.items()})
for name in names:
    preview(name)
