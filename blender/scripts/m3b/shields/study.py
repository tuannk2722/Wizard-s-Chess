"""Save isolated prop copies and reload for verification. No character assembly."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).parent))
from clearance import sculpt,probe,settings,pairs
from freeze import open_blend,mesh_data,inspect_mesh,write_json
from scene import material,save,shot

out=Path(sys.argv[-1])
(out/'views').mkdir(exist_ok=True)
stats={}
for name in pairs:
    obj,=open_blend(out.parent/'m3b/rest'/(name+'.blend'))
    data=np.load(out/(name+'.npz'))
    src=data['v']
    assert np.array_equal(src,mesh_data(obj)['v'])
    v=sculpt(name,src,data["f"])
    pos=(-5.5,-2,-6) if name=='rook_shield' else (-5,-1,-5.5)
    focus=(pos[0],-.8,settings[name][1])
    def detail(key):
        shot(out,name+'-'+key,focus,(1,.88,.21),32,neutral=True)
    detail('before')
    obj.parent=None
    obj.matrix_world=Matrix.Identity(4)
    obj.name=name
    mesh=obj.data
    mesh.vertices.foreach_set('co',(v*.001).astype('f').ravel())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
    mesh.materials.append(material('Ivory study',(.68,.54,.35)))
    mesh.update()
    obj['study']='M3B R7'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.clip_start=.00001
            view.overlay.show_overlays=False
            view.shading.color_type='MATERIAL'
            rv=view.region_3d
            rv.view_location=Vector(pos)*.001
            rv.view_distance=.097
            rv.view_rotation=Vector((-.8,-1,-.16)).to_track_quat('-Z','Y')
            rv.view_perspective='ORTHO'
    bpy.context.view_layer.update()
    save(out,name)
    obj,=open_blend(out/(name+'.blend'))
    actual=mesh_data(obj)
    assert np.max(abs(actual['v']-v))<.00001
    assert np.array_equal(actual['f'],data['f'])
    stats[name]=inspect_mesh(obj.data)
    print(name,stats[name],flush=True)
    np.save(out/(name+'-saved.npy'),actual['v'])
    p,t=probe(out,name)
    np.savez(out/(name+'-gauge.npz'),v=p,f=t)
    detail('after')
    for label,angle in [('rear',(0,1,0)),('front',(0,-1,0)),('angle',(-.9,1,.23))]:
        shot(out,name+'-'+label,pos,angle,62 if name=='rook_shield' else 55,neutral=True)
    bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_visible=True,
        export_cameras=False,export_animations=False,export_image_format='NONE',export_texcoords=False)
write_json(out/'topology.json',stats)
write_json(out/'mesh-counts.json',{k:{k:v['faces']} for k,v in stats.items()})
