"""Exact static geometry plus separate, disposable display LOD."""
from pathlib import Path
import sys,json,bpy,numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'garments'))
from scene import configure,material,save,shot
out=Path(sys.argv[sys.argv.index('--')+1])
full='--full' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
palette=[material('Stone',(.78,.71,.59)),material('Relief',(.56,.34,.16)),material('Cloth',(.33,.46,.5))]
counts={}
for j,n in enumerate('king queen bishop rook knight pawn'.split()):
    data=json.loads((out/(n+'.json')).read_text())
    parts=data['parts']
    mid=(np.min([p['lo'] for p in parts.values()],0)+np.max([p['hi'] for p in parts.values()],0))/2
    col=bpy.data.collections.new(n)
    scene.collection.children.link(col)
    for k in parts:
        a=np.load(out/'logs'/f'{n}-{k}.npz')
        v,f=a['v'],a['f']
        if not full and len(f)>12000:
            cell=np.rint(v/.32).astype('int64')@np.array([1000000,1000,1])
            _,i,c=np.unique(cell,return_inverse=True,return_counts=True)
            i=i.ravel()
            v=np.stack([np.bincount(i,b)/c for b in v.T],1)
            f=i[f]
            f=f[(f[:,0]!=f[:,1])&(f[:,0]!=f[:,2])&(f[:,1]!=f[:,2])]
            # Voxel collapse can map several faces to the same triangle.
            a,b,c=np.sort(f,axis=1).T
            _,ids=np.unique((a*len(v)+b)*len(v)+c,return_index=True)
            f=f[np.sort(ids)]
        key=n+'.'+k
        counts[key]=len(f)
        mesh=bpy.data.meshes.new(key)
        mesh.vertices.add(len(v))
        mesh.vertices.foreach_set('co',(v*.001).astype('f').ravel())
        mesh.loops.add(f.size)
        mesh.loops.foreach_set('vertex_index',f.astype('i').ravel())
        mesh.polygons.add(len(f))
        mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
        mesh.update(calc_edges=True)
        mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
        mesh.materials.append(palette[2 if k in ('fabric','king_cloak','bishop_cope','sleeveL','sleeveR') else int(k!='figure' and n!='pawn')])
        ob=bpy.data.objects.new(key,mesh)
        col.objects.link(ob)
        ob.location=((j-2.5)*.066-mid[0]*.001,-mid[1]*.001,0)
        ob['source']=data['file']
    print(n,sum(counts.values()),flush=True)
configure('lineup',(0,0,47),320)
scene.name='R12 | Static'
scene['stage']='R12 / internal reference only'
if full:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'lineup.blend'),compress=False)
else:
    save(out,'preview')
    for j,n in enumerate('king queen bishop rook knight pawn'.split()):
        for col in scene.collection.children:col.hide_render=col.name!=n
        for key,d in [('front',(0,-1,0)),('angle',(.65,-1,.34)),('bottom',(0,0,-1)),('top',(0,0,1))]:
            shot(out,n+'-'+key,((j-2.5)*66,0,49),d,111 if key in ('front','angle') else 80)
    for col in scene.collection.children:col.hide_render=False
    (out/'mesh-counts.json').write_text(json.dumps({'preview':counts},indent=2))
    bpy.ops.export_scene.gltf(filepath=str(out/'preview.glb'),export_format='GLB',export_animations=False,export_materials='NONE',export_normals=False)
