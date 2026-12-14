"""Full figure pose copies. Load earlier clothes, materials and neutral sources."""
from pathlib import Path
import bpy,sys,json
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import mesh_data,open_blend,write_json
from scene import material,save,shot,configure
out=Path(sys.argv[sys.argv.index('--')+1])
stage='R9e' if (out/'refined.json').exists() else 'R9d' if (out/'leg.json').exists() else 'R9c'

def put(obj,v):
    co=(v*.001).astype('f')
    obj.data.vertices.foreach_set('co',co.ravel())
    obj.data.update()

def create(key,d,mats):
    mesh=bpy.data.meshes.new(key)
    v,f=d['v'],d['f']
    mesh.vertices.add(len(v))
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index',f.astype('i').ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    for m in mats:mesh.materials.append(m)
    if 'group' in d:
        mesh.polygons.foreach_set('material_index',d['group'].astype('i'))
        if d['uv'].size:
            uv=mesh.uv_layers.new(name='UVMap',do_init=False)
            uv.uv.foreach_set('vector',d['uv'].astype('f').ravel())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    obj=bpy.data.objects.new(key,mesh)
    bpy.context.scene.collection.objects.link(obj)
    put(obj,v)
    return obj

palette={'horse':(.56,.46,.33),'seat':(.31,.105,.049),'frame':(.79,.46,.12),'strap':(.16,.06,.029)}
def study(sample):
    name='bishop' if sample=='magic' else sample
    n=name+('_rider' if name=='knight' else '_body')
    cape={'bishop':'bishop_cope','king':'king_cloak'}.get(name)
    src=out.parent/'m3b-r5c'/(cape+'.blend') if cape else out.parent/'m3b-r4'/(n+'.blend')
    open_blend(src)
    for obj in list(bpy.context.scene.objects):
        if obj.type!='MESH':bpy.data.objects.remove(obj,do_unlink=True)
    def read(k):return np.load(out/(sample+'_'+k+'.npz'))
    for k in ['figure','sleeveR','sleeveL']:
        if name=='king' and k=='sleeveL':continue
        key=n+'.'+k
        old=bpy.data.objects[key]
        mats=list(old.data.materials)
        bpy.data.objects.remove(old,do_unlink=True)
        create(key,read(k),mats)
    if cape:
        obj=bpy.data.objects[cape]
        obj.shape_key_clear()
        put(obj,read('cape')['v'] if name=='king' else np.load(out.parent/'m3b-r5c/bishop_cope-clean.npz')['open'])
    if name=='knight':
        put(bpy.data.objects[n+'.fabric'],read('fabric')['v'])
        for part in ['horse','seat','frameL','frameR','strapL','strapR']:
            create(part,np.load(out/'masters'/(part+'.npz')),[material(part,palette[part.rstrip('LR')])])
    keys=dict(bishop=['book','crozier'],king=['sword'],rook=['shield','sword'],knight=['shield','spear'])
    for k in keys[name]:
        label=name+'_'+k
        col={'book':(.48,.11,.046),'crozier':(.72,.41,.1),'shield':(.38,.23,.115)}.get(k,(.55,.52,.43))
        obj=create(label,read(label),[material(k,col)])
        if k=='book':
            v=read(label)['v']
            pivot=(v.min(0)+v.max(0))*.5
            put(obj,v-pivot)
            obj.location=Vector(pivot)*.001
    centers=dict(knight=(0,-6,49),king=(0,-2,63),bishop=(0,-4,49),rook=(0,-5,49))
    center=centers[name]
    size=140 if name=='king' else 114
    if sample=='magic':
        center,size=(0,-4,55),119
    configure(stage+' | '+sample,center,size)
    bpy.context.scene['stage']=stage+' | posed study'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_rotation=Vector((.48,1,-.23)).to_track_quat('-Z','Y')
    bpy.context.view_layer.update()
    def view(label,c,angle,span,neutral=False):
        shot(out,sample+'-'+label,c,angle,span,neutral=neutral)
    view('front',center,(0,-1,.04),size)
    view('angle',center,(-.69,-1,.24),size)
    if name=='knight':
        view('side',center,(-1,0,.08),size)
        view('seat',(0,-2,38),(-1,-.25,.07),55)
        for obj in bpy.context.scene.objects:
            obj.hide_render=obj.name not in (n+'.figure','frameR','frameL','seat','strapR','strapL','horse')
        view('legs',(0,-2,38),(-1,-.25,.12),50)
        view('legs-front',(0,-3,38),(.1,-1,.46),52)
        for obj in bpy.context.scene.objects:obj.hide_render=False
        view('boot',(-15,-7,28),(-1,-.25,.13),21)

    if name=='bishop':
        view('pages',(13,-17,56),(.78,.16,.24),32)
    for side in 'LR':
        if side=='L' and name=='king':continue
        d=read('figure')
        w=d['v'][d[side+'hand']].mean(0)
        view(side,w,(-.6,-1,.37) if side=='R' else (-.7,-.5,.52),22)
        view(side+'2',w,(.43,-1,-.3) if side=='L' else (-1,.42,-.3),22)
    if '--proof' in sys.argv:return
    save(out,sample)
    objs=open_blend(out/(sample+'.blend'))
    for obj in objs:
        if obj.name==n+'.figure':
            assert abs(mesh_data(obj)['v']-read('figure')['v']).max()<.00002
        obj.data.materials.clear()
        obj.data.materials.append(material('Clay',(.75,.59,.38)))
        obj.data.polygons.foreach_set('use_smooth',np.ones(len(obj.data.polygons),bool))
    counts={q.name:len(q.data.polygons) for q in objs}
    write_json(out/(sample+'-counts.json'),counts)
    bpy.ops.export_scene.gltf(filepath=str(out/(sample+'.glb')),export_format='GLB',
        export_animations=False,export_cameras=False,export_texcoords=False,export_materials='NONE',
        export_image_format='NONE',export_normals=False)
for name in sys.argv[sys.argv.index('--')+2:]:
    if name.startswith('--'):continue
    if '--ratio' in sys.argv:
        for label,base in [('old',out.parent/'m3b-r9d'),('new',out)]:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            for k in ['figure','knight_spear','sleeveR']:
                d=np.load(base/('knight_'+k+'.npz'))
                obj=create(k,dict(v=d['v'],f=d['f']),[material(k,(.66,.49,.28) if k=='knight_spear' else (.6,.56,.51))])
            bpy.context.view_layer.update()
            shot(out,label+'-staff',(-11,-11.85,53),(0,-1,.03),44)
            shot(out,label+'-hand',(-11,-11.85,53),(-.58,-1,.13),20)
        continue
    if '--tack' in sys.argv:
        for label,base in [('old',out.parent/'m3b-r9d'),('new',out)]:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            for part in ('horse','seat','frameL','frameR','strapL','strapR'):
                create(part,np.load(base/'masters'/(part+'.npz')),[material(part,palette[part.rstrip('LR')])])
            bpy.context.view_layer.update()
            shot(out,label+'-tack',(-12,-7,31),(-.8,-1,.15),28)
            shot(out,label+'-leather',(-12,-7,31),(-1,-.3,.08),30)
        continue
    if '--rest' in sys.argv:
        sys.path.insert(0,str(Path(__file__).parent))
        from riding import SCALE
        factor=SCALE if name=='knight' else 1
        n=name+('_rider' if name=='knight' else '_body')
        open_blend(out.parent/'m3b-r4'/(n+'.blend'))
        for obj in list(bpy.context.scene.objects):
            if obj.type!='MESH':
                bpy.data.objects.remove(obj,do_unlink=True)
            elif obj.name==n+'.figure' and name in ['knight','bishop']:
                mats=list(obj.data.materials)
                bpy.data.objects.remove(obj,do_unlink=True)
                data=dict(np.load(out/(name+'-rest-raw.npz')))
                data['v']*=factor
                create(n+'.figure',data,mats)
            elif factor!=1:
                put(obj,mesh_data(obj)['v']*factor)
        configure(stage+' | '+name+' rest',(0,0,43),106)
        save(out/'masters',n)
        if name in ('rook','knight'):
            data=np.load(out/'masters'/(name+'_shield.npz'))
            v=data['v'].copy()
            v[:,:2]=v[:,[1,0]]*[-1,1]
            v[:,0]+=40*factor-v[:,0].mean()
            v[:,2]+=(51.085 if name=='rook' else 44.167)*factor
            create('height',dict(v=v,f=data['f']),[material('height',(.56,.3,.125))])
            bpy.context.view_layer.update()
            shot(out,name+'-standing',(14*factor,0,47*factor),(0,-1,0),103*factor)
        continue
    if '--masters' in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for p in sorted((out/'masters').glob('*.npz')):
            if (name=='horse') != (p.stem.rstrip('LR') in palette):continue
            if name!='horse' and name!=p.stem:continue
            obj=create(p.stem,np.load(p),[material(p.stem,palette.get(p.stem.rstrip('LR'),(.65,.48,.31)))])
        configure(stage+' | '+name,(0,0,29) if name=='horse' else (0,0,0),112)
        save(out/'masters',name)
        continue
    if '--relief' in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        panel=np.load(out/'masters'/(name+'_shield.npz'))
        create('panel',panel,[material('panel',(.43,.23,.105))])
        bpy.context.view_layer.update()
        shot(out,name+'-face',(3,0,-9),(1,.08,.05),56 if name=='rook' else 42)
        shot(out,name+'-rivets',(3,0,0),(-1,0,0),25 if name=='rook' else 19)
        continue
    if '--detail' not in sys.argv:
        study(name)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    def part(k):return np.load(out/(name+'_'+k+'.npz'))
    body=part('figure')
    v,f=body['v'],body['f']
    selected=np.zeros(len(v),bool)
    selected[body['Larm']]=True
    idx,inv=np.unique(f[selected[f].all(1)],return_inverse=True)
    create('arm',dict(v=v[idx],f=inv.reshape(-1,3)),[material('hand',(.72,.53,.36))])
    create('sleeve',part('sleeveL'),[material('cloth',(.34,.49,.58))])
    create('shield',part(name+'_shield'),[material('panel',(.45,.21,.085))])
    mid=v[body['Lhand']].mean(0)+[0,7,0]
    bpy.context.view_layer.update()
    shot(out,name+'-loops',mid,(-1,-.19,.32),32)
    if stage=='R9e':
        shot(out,name+'-rear',mid,(-1,0,.07),33)
        shot(out,name+'-oblique',mid,(-.42,.92,.13),33)
    shot(out,name+'-end',mid,(-.47,-1,.15),29)
    shot(out,name+'-inner',mid,(-.72,-.54,-.62),32)
