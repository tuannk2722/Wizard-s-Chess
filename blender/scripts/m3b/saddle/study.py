"""Build a separate, editable horse and tack study. Do not place a rider."""
from pathlib import Path
import sys,json
import bpy,bmesh
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from fit import assets,CENTRE,RAISE
from capture import inspect_mesh,write_json,open_blend,mesh_data
from scene import material,save,shot
out=Path(sys.argv[-1])
(out/'views').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
drape='--drape' in sys.argv
stage=json.loads((out/'belly.json').read_text()).get('stage','R6c') if (out/'belly.json').exists() else ('R6b' if drape else 'R6')
scene.name=stage+' | Saddle study'
scene.display.shading.color_type='MATERIAL'
palette={'horse':(.56,.46,.33),'seat':(.31,.105,.049),'frame':(.79,.46,.12),'strap':(.16,.06,.029)}
name='knight_horse'
parts={}
for key,(v,f) in assets(out):
    mesh=bpy.data.meshes.new(key)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co',(v*.001).astype('f').ravel())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index',f.astype('i').ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    mesh.update(calc_edges=True)
    if key not in ('horse','seat'):
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
    mesh.polygons.foreach_set('use_smooth',np.full(len(f),not key.startswith('strap'),bool))
    mesh.materials.append(material(key,palette[key.rstrip('LR')]))
    obj=bpy.data.objects.new(key,mesh)
    scene.collection.objects.link(obj)
    parts[key]=obj
    if key in ('horse','seat'):
        count=int(np.load(out/(key+'-closed.npz'))['cap'])
        attr=mesh.attributes.new('R6_new_surface','BOOLEAN','FACE')
        attr.data.foreach_set('value',np.arange(len(f))>=len(f)-count)
    obj['stage']=stage+' / sample'
if drape:
    tack=bpy.data.collections.new(stage+' | Saddle and cloth')
    scene.collection.children.link(tack)
    for key,obj in parts.items():
        if key=='horse':
            continue
        tack.objects.link(obj)
        scene.collection.objects.unlink(obj)
        if key!='seat':
            obj.parent=parts['seat']
    parts['seat']['includes']='Saddle, left and right saddlecloth'
    parts['seat'].select_set(True)
    bpy.context.view_layer.objects.active=parts['seat']
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        view=area.spaces.active
        view.clip_start=.00001
        view.overlay.show_overlays=False
        view.shading.color_type='MATERIAL'
        rv=view.region_3d
        rv.view_location=Vector((0,-.004,.027))
        rv.view_distance=.102
        rv.view_rotation=Vector((-1,.38,-.36)).to_track_quat('-Z','Y')
        rv.view_perspective='ORTHO'
bpy.context.view_layer.update()
save(out,name)
objs=open_blend(out/(name+'.blend'))
assert len(objs)==6
if drape:
    assert all(obj.parent==bpy.data.objects['seat'] for obj in objs if obj.name!='horse' and obj.name!='seat')
stats={obj.name:inspect_mesh(obj.data) for obj in objs}
write_json(out/'topology.json',stats)
for key,m in stats.items():
    print(key,m,flush=True)
    assert m['boundary']==m['invalid']==m['winding']==0
write_json(out/'mesh-counts.json',{name:{k:p['faces'] for k,p in stats.items()}})
for k,(v,f) in assets(out):
    actual=mesh_data(bpy.data.objects[k])
    assert np.max(abs(actual['v']-v))<.0001
    assert np.array_equal(np.sort(actual['f'],axis=1),np.sort(f,axis=1))
def view(label,direction,center=(0,-4,27),span=64,only=None,neutral=False):
    for obj in objs:
        obj.hide_render=only is not None and obj.name not in only
    shot(out,label,center,direction,span,neutral=neutral)
if drape:
    view('belly',(0,0,-1),(0,0,24),52,['horse'])
    view('body',(1,0,0),only=['horse'])
    view('body3',(1,-.42,.19),span=71,only=['horse'])
    view('cloth',(1,.24,.15),(0,1,30),43,['seat'])
view('profile',(1,0,0))
view('angle',(1,-.58,.45),span=73)
view('back',(-1,.45,.47),span=71)
view('top',(0,0,1))
view('bottom',(0,0,-1))
view('neutral',(1,-.25,.18),span=68,neutral=True)
view('entry',(.18,1,.1),(CENTRE,-3.51,16.3+RAISE),20,['frameL','strapL'])
view('seat',(1,-.5,.76),(0,1,30) if drape else (0,3,40),46 if drape else 31,['seat'])
view('lining',(-.28,.2,-1),(0,1,30) if drape else (0,3,39),46 if drape else 29,['seat'])
view('bare',(1,-.5,.9),(0,1,29) if drape else (0,3,36),60 if drape else 40,['horse'])
for obj in objs:obj.hide_render=False
bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_visible=True,
    export_cameras=False,export_animations=False,export_image_format='NONE',export_texcoords=False)
