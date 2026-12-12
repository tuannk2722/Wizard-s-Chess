"""Isolated ornamental prop studies with two unposed R4 hand samples."""
from pathlib import Path
import sys
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import write_json,open_blend,mesh_data
from scene import material,shot,save
out=Path(sys.argv[-1])
counts={}
for name,side in [('book','L'),('crozier','R')]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    scene.display.shading.color_type='MATERIAL'
    key='bishop_'+name
    scene.name='R9 | '+name
    counts[key]={}
    for label,color in [(name,(.47,.105,.056) if name=='book' else (.79,.46,.11)),
                        ('figure',(.78,.61,.40)),('sleeve'+side,(.065,.25,.32))]:
        a=np.load(out/(name+'-'+label+'.npz'))
        v,f=a['v'],a['f']
        mesh=bpy.data.meshes.new(label)
        mesh.vertices.add(len(v))
        mesh.vertices.foreach_set('co',(v*.001).astype('f').ravel())
        mesh.loops.add(f.size)
        mesh.loops.foreach_set('vertex_index',f.astype('i').ravel())
        mesh.polygons.add(len(f))
        mesh.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
        mesh.update(calc_edges=True)
        mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
        mesh.materials.append(material(label,color))
        obj=bpy.data.objects.new(label,mesh)
        scene.collection.objects.link(obj)
        counts[key][label]=len(f)
    book=name=='book'
    pos=(0,-4,8) if book else (3,-2,-12)
    angle=(.8,-1,.34) if book else (1,-.36,.28)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.overlay.show_overlays=False
            view.clip_start=.00001
            view.shading.color_type='MATERIAL'
            rv=view.region_3d
            rv.view_location=Vector(pos)*.001
            rv.view_distance=.052 if book else .148
            rv.view_rotation=(-Vector(angle)).to_track_quat('-Z','Y')
            rv.view_perspective='ORTHO'
    save(out,key)
    objs=open_blend(out/(key+'.blend'))
    assert len(objs)==3
    for obj in objs:
        src=np.load(out/(name+'-'+obj.name+'.npz'))
        actual=mesh_data(obj)
        assert np.array_equal(actual['f'],src['f'])
        assert abs(actual['v']-src['v']).max()<.00001
    shot(out,name+'-all',pos,angle,33 if book else 91)
    for tag,cam in [('side',(1,0,.08)),('detail',(-.65,-1,-.35) if book else (-.8,.5,.3))]:
        shot(out,name+'-'+tag,(0,-3,2) if book else (1,-1,0),cam,20 if book else 21)
    bpy.ops.export_scene.gltf(filepath=str(out/(key+'.glb')),export_format='GLB',
        export_animations=False,export_image_format='NONE',export_texcoords=False)
write_json(out/'mesh-counts.json',counts)
