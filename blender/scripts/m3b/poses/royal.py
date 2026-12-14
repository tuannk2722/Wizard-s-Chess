"""Static royal miniatures. Source and control points are in scene millimetres."""
from pathlib import Path
import bpy,numpy as np,sys,json
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).parent))
from test import pair,out
from capture import mesh_data,open_blend
from scene import material,save,shot,configure
from enthrone import pose,chair as compact,recline,REST
base=out.parent
r8=base/'m3b-r8'
r9=base/'m3b-r9e'
args=sys.argv[sys.argv.index('--')+2:]

def put(obj,v):
    obj.shape_key_clear()
    obj.matrix_world=Matrix.Identity(4)
    obj.data.vertices.foreach_set('co',(.001*v).astype('f').ravel())
    obj.data.update()

def seat(n):
    k=n=='king'
    objects=open_blend(r9/'king.blend' if k else base/'m3b-r4/queen_body.blend')
    for extra in list(bpy.context.scene.objects):
        if extra.type!='MESH':bpy.data.objects.remove(extra,do_unlink=True)
    ref=np.load(r9/'king_figure.npz' if k else base/'m3b-r4/queen_body-figure.npz')
    parts={}
    for obj in objects:
        key=obj.name.split('.')[-1]
        data=mesh_data(obj)
        v=data['v'].astype(float)
        b=pose(key,v,k,ref)
        if k:
            from sitting_arms import arms
            b=arms(base/'m3b-r4',key,b,ref)
        put(obj,b)
        parts[key]=(b,data['f'])
    if k and '--draft' not in args:
        from regalia import enamel
        shell=enamel(np.array([0,-4,-19]))
        data=mesh_data(shell)
        data['v']=recline(data['v'],True,True)
        data['v'][:,2]-=REST
        put(shell,data['v'])
        parts['case']=(data['v'],data['f'])
    chair=n+'_throne'
    with bpy.data.libraries.load(str(r8/(chair+'.blend'))) as (src,dst):
        dst.objects=[a for a in src.objects if a==chair]
    obj=dst.objects[0]
    bpy.context.scene.collection.objects.link(obj)
    v=np.load(r8/(n+'-saved.npy')).astype(float)
    v=compact(v,k)
    put(obj,v)
    obj.data.materials.clear()
    obj.data.materials.append(material('Honey ivory',(.56,.34,.17)))
    throne=(v,np.load(r8/(chair+'.npz'))['f'])
    bpy.context.view_layer.update()
    center=(0,-5,48 if k else 40)
    span=109 if k else 94
    configure(n,center,span)
    bpy.context.scene['stage']='M3B R11c'
    bpy.context.scene.name='Royal | '+n
    for label,d in [('front',(0,-1,.07)),('angle',(.69,-1,.37)),('side',(1,0,0))]:
        shot(out,n+'-'+label,center,d,(121 if k else 108) if label=='angle' else span)
    if '--save' in args:
        for ob in bpy.context.scene.objects:ob.hide_render=ob.name!=chair
        shot(out,n+'-profile',(0,-2,34 if k else 27),(1,0,0),76 if k else 61)
        shot(out,n+'-relief',(0,-2,34 if k else 27),(0,1,0),76 if k else 61)
        shot(out,n+'-bottom',(0,0,0),(.11,-.13,-1),56)
        for ob in bpy.context.scene.objects:ob.hide_render=False
        shot(out,n+'-top',center,(0,-.01,1),66)
        shot(out,n+'-back',center,(.55,1,.19),span)
        if k:
            for ob in bpy.context.scene.objects:
                ob.hide_render=ob.name!='king_cloak'
            shot(out,'drape',(0,-5,43),(.86,-1,.25),92)
            for ob in bpy.context.scene.objects:ob.hide_render=False
    report={}
    if k and '--draft' not in args:
        for key in ['king_sword','figure','sleeveR','king_cloak']:
            report['case-'+key]=pair(parts['case'],parts[key])
            print('case',key,report['case-'+key],flush=True)
        shot(out,'enamel',(-16.26,-25.0,79.9-REST),(0,-1,.02),42)
        shot(out,'crown',(-16.26,-25.46,61-REST),(0,-1,.35),15)
    for key,val in parts.items():
        report[key]=pair(val,throne)
        print(n,key,report[key],flush=True)
    report['figure-fabric']=pair(parts['figure'],parts['fabric'])
    for key in ['king_cloak','sleeveL','sleeveR']:
        if key not in parts: continue
        for other in (['fabric','figure','sleeveL','sleeveR'] if key=='king_cloak' else ['fabric']):
            hit=pair(parts[key],parts[other])
            report[key+'-'+other]=hit
            print(n,key,other,hit,flush=True)
    print(n,'cloth',report['figure-fabric'],flush=True)
    (out/(n+'-contacts.json')).write_text(json.dumps(report,indent=2))
    if '--save' in args:
        save(out,n)
        bpy.ops.export_scene.gltf(filepath=str(out/(n+'.glb')),export_format='GLB',
            export_animations=False,export_cameras=False,export_texcoords=False,export_materials='NONE',
            export_image_format='NONE',export_normals=False)

for n in args:
    if n in ('king','queen'):seat(n)
